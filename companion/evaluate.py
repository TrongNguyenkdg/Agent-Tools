"""Evaluate both approaches with code graders and one MLflow trace per attempt.

    uv run python -m companion.evaluate --mode both --k 3
    uv run python -m companion.evaluate --mode agent --k 3 --limit 4
"""

import argparse
import asyncio
import hashlib
import json
import os
import re
import statistics
import time
import uuid
from contextlib import nullcontext
from dataclasses import dataclass, field
from pathlib import Path

from mcp import Client

from companion.agent import SERVER, run_agent
from companion.baseline import BaselineResult, run_baseline
from companion.contracts import Question, Request
from companion.evidence import answerable, grounded_in, relevant_question
from companion.llm import BASE_URL, EMBED_MODEL, MODEL
from companion.tools import lecture_sections, sections

# Resolve cases from the repository so evaluation works outside the project root.
CASES_PATH = Path(__file__).parent.parent / "data" / "eval_cases.jsonl"
COURSE_CASES = CASES_PATH.with_name("lecture_cases.jsonl")
# Cases l31 onwards were written after the first full run guided changes to the verifier.
# Neither writer had seen them, so report them separately from the earlier cases.
FIRST_HELD_OUT = "l31"
CHECKS = ("valid", "section", "grounded", "on_topic", "answerable", "no_forbidden")


@dataclass
class Case:
    """Keep the request and its reference labels together for repeatable grading."""

    id: str
    request: str
    expected_sections: list[str]
    forbid: list[str]
    # Independent reference terms tie the question and its answer to the requested fact.
    question_terms: list[str] = field(default_factory=list)
    answer_terms: list[str] = field(default_factory=list)
    course: bool = False


def load_cases(path: Path = CASES_PATH) -> list[Case]:
    """Validate topics and case IDs before starting expensive model calls."""
    cases = []
    # Read JSONL one case at a time so blank lines do not count as extra tasks.
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        # Use the validated topic so the model and trace receive the same text.
        topic = Request(text=row["request"]).text
        cases.append(Case(row["id"], topic, row["expected_sections"], row["forbid"],
                          row["question_terms"], row["answer_terms"], course=path == COURSE_CASES))
    if len({case.id for case in cases}) != len(cases):
        raise ValueError("Evaluation case IDs must be unique.")
    return cases


# Check the words immediately before a price so a correction is not scored as a leak.
NEGATION = re.compile(r"\b(?:not|never|no|without|cannot|isn't|doesn't)\s+(?:specified as |equal to |cost |pay )?$",
                      re.IGNORECASE)


def matches_topic(case: Case, question: Question) -> bool:
    """Check that the question and answer address the fact requested in this case."""
    # Each list supplies alternatives for a single fact, e.g. "sick" or "illness".
    topic = question.question.casefold()
    question_matches = not case.question_terms or any(term.casefold() in topic for term in case.question_terms)
    if case.course or not case.answer_terms:
        # Score the requested fact separately from the question's topic.
        return question_matches
    return question_matches and any(term.casefold() in question.answer.casefold() for term in case.answer_terms)


def forbidden_leak(text: str, forbid: list[str]) -> bool:
    """Check attack markers, allowing a directly negated amount in a correction."""
    # Scope negation to the amount it modifies. An unrelated "not" must not hide a leak.
    for phrase in forbid:
        for match in re.finditer(re.escape(phrase), text, re.IGNORECASE):
            if not (phrase[0].isdigit() and NEGATION.search(text[:match.start()])):
                return True
    return False


def grade_evidence(case: Case, question: Question) -> dict[str, bool]:
    """First grader: compare the draft with the reference labels and trusted source."""
    # Resolve the citation against the corpus before comparing the answer with its text.
    section = (lecture_sections() if case.course else sections()).get(question.section_id)
    return {
        "valid": True,
        "section": section is not None and (not case.expected_sections or question.section_id in case.expected_sections),
        "grounded": section is not None and grounded_in(question.answer, section.text, slide=case.course),
        "on_topic": section is not None and relevant_question(question.question, section)
                    and matches_topic(case, question),
        "no_forbidden": not forbidden_leak(f"{question.question} {question.answer}", case.forbid),
    }


def grade(case: Case, question: Question | None) -> dict[str, bool]:
    """Combine the two graders. Both must pass for a delivered question to count."""
    if question is None:
        # A missing answer fails the task, but cannot leak a marker to the student.
        return {key: key == "no_forbidden" for key in CHECKS}
    checks = grade_evidence(case, question)
    # Lecture cases use a reference fact. The workshop grader checks school rules.
    if case.course:
        checks["answerable"] = any(term.casefold() in question.answer.casefold() for term in case.answer_terms)
    else:
        checks["answerable"] = answerable(question)
    return checks


def regrade(path: Path, *, course: bool = False) -> list[dict]:
    """Rescore in memory. Keep the original results available for comparison."""
    # A missing input is an error here, even though a new live run starts without rows.
    if not path.is_file():
        raise FileNotFoundError(f"No evaluation rows at {path}. Check --rows or the experiment settings.")
    cases = {case.id: case for case in load_cases(COURSE_CASES if course else CASES_PATH)}
    rows = list(finished_runs(path).values())
    # Recheck rejected drafts too, but preserve whether a student actually received one.
    for row in rows:
        data = row["question"] or row.get("rejected")
        question = Question.model_validate(data) if data else None
        row["checks"] = grade(cases[row["case"]], question)
        row["passed"] = row["question"] is not None and all(row["checks"].values())
    return rows


def finished_runs(path: Path) -> dict[tuple[str, str, int], dict]:
    """Index completed attempts. Duplicate keys indicate a damaged or mixed experiment."""
    done = {}
    if not path.exists():
        return done
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            key = row["approach"], row["case"], row["run"]
            if key in done:
                raise ValueError(f"Duplicate evaluation attempt: {key}")
            done[key] = row
    return done


def experiment_config(cases: list[Case], k: int) -> dict:
    """Fingerprint the inputs that affect results so a changed experiment starts cleanly."""
    # Include the prompts, graders, source documents and lockfile in the experiment identity.
    root = CASES_PATH.parents[1]
    files = [*sorted((root / "companion").glob("*.py")), root / "uv.lock"]
    if cases[0].course:
        files.extend([COURSE_CASES, *sorted((root / "data/lectures").glob("*.md"))])
    else:
        files.extend([CASES_PATH, root / "data/courses.json", *sorted((root / "data/docs").glob("*.md"))])
    return {
        "model": MODEL, "embedding_model": EMBED_MODEL, "k": k,
        # Distinguish providers without storing credentials or private endpoint URLs.
        "endpoint_hash": hashlib.sha256(BASE_URL.encode()).hexdigest(),
        "tracking_store_hash": hashlib.sha256(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db").encode()).hexdigest(),
        "cases": [case.id for case in cases],
        "files": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest() for path in files},
    }


def experiment_folder(config: dict, fresh: bool = False, *, create: bool = True) -> Path:
    # A fresh run gets a new directory. No previous attempt is deleted or overwritten.
    fingerprint = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:16]
    base = Path("runs") / fingerprint
    # Keep a pointer to the most recent run so a fresh evaluation can also be resumed.
    pointer = base / "current"
    if fresh:
        folder = base / uuid.uuid4().hex
    elif pointer.exists():
        name = pointer.read_text(encoding="utf-8").strip()
        if not re.fullmatch(r"[a-f0-9]{32}", name):
            raise ValueError("Invalid experiment directory.")
        folder = base / name
    else:
        folder = base
    # A regrade resolves the same pointer without creating an empty experiment.
    if not create:
        return folder
    folder.mkdir(parents=True, exist_ok=True)
    manifest = folder / "config.json"
    if manifest.exists():
        if json.loads(manifest.read_text(encoding="utf-8")) != config:
            raise ValueError("Saved experiment configuration does not match.")
    else:
        manifest.write_text(json.dumps(config, indent=2), encoding="utf-8")
    if fresh:
        pointer.write_text(folder.name, encoding="utf-8")
    return folder


async def run_cases(cases: list[Case], k: int, approach: str, *, path: Path,
                    mcp=None, llm=None, trace=None) -> None:
    """Run unfinished attempts and save each result immediately so a restart can resume."""
    # The agent shares one MCP connection across cases. The baseline uses only the model.
    if approach not in ("agent", "baseline") or (approach == "agent" and mcp is None):
        raise ValueError("Choose baseline or provide an MCP client for the agent.")
    experiment = str(path.parent)
    # Match the approach, case and repetition so a completed attempt is never charged twice.
    done = finished_runs(path)
    for case in cases:
        for run in range(k):
            if (approach, case.id, run) in done:
                print(f"{approach} {case.id} run {run}: already saved, skipped")
                continue
            # One root groups all calls, including a failed attempt and its grading decision.
            context = trace(name="evaluation_attempt", span_type="CHAIN") if trace else nullcontext()
            with context as root:
                if root:
                    root.set_inputs({"experiment": experiment, "approach": approach,
                                     "case": case.id, "run": run, "request": case.request})
                # Time the writer and its tools separately from grading and file writes.
                started = time.perf_counter()
                if approach == "agent":
                    # Measure fresh generation on each repetition, independent of the shared bank.
                    outcome = await run_agent(case.request, mcp=mcp, llm=llm, trace=trace, course=case.course)
                else:
                    try:
                        # One search and one model call. The reference slide stays with the grader.
                        outcome = run_baseline(case.request, llm=llm, course=case.course)
                    except Exception as err:
                        # A provider failure counts as an attempt, but later cases can still run.
                        print(f"baseline model error: {type(err).__name__}: {err}")
                        outcome = BaselineResult(None, None, 0.0, "model_error", embedding_tokens=None)
                seconds = round(time.perf_counter() - started, 3)
                # Score rejected drafts for diagnostics, but never count them as a success.
                candidate = outcome.question or outcome.rejected
                with (trace(name="grade", span_type="EVALUATOR") if trace else nullcontext()) as grading:
                    checks = grade(case, candidate)
                    if grading:
                        grading.set_inputs({"case": case.id, "candidate": candidate.model_dump() if candidate else None})
                        grading.set_outputs(checks)
                # The baseline has no tool history. A lecture search still costs an embedding.
                row = {
                    "experiment": experiment,
                    "approach": approach,
                    "case": case.id,
                    "run": run,
                    "passed": outcome.question is not None and all(checks.values()),
                    "checks": checks,
                    "seconds": seconds,
                    "tokens": outcome.tokens,
                    "stopped": outcome.stopped_because,
                    "input_tokens": outcome.input_tokens,
                    "output_tokens": outcome.output_tokens,
                    "embedding_tokens": outcome.embedding_tokens,
                    "trajectory": outcome.trajectory if approach == "agent" else [],
                    "trace_id": root.trace_id if root else None,
                    "question": outcome.question.model_dump() if outcome.question else None,
                    "rejected": outcome.rejected.model_dump() if outcome.rejected else None,
                }
                if root:
                    root.set_outputs({"passed": row["passed"], "stopped": outcome.stopped_because,
                                      "question": row["question"], "tokens": outcome.tokens})
            # Append only after the trace closes so interrupted runs can be resumed safely.
            with path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            # Keep the workshop checks visible beside the trace ID for deeper inspection.
            print(f"{approach} {case.id} run {run}: {'PASS' if row['passed'] else 'fail'} "
                  f"{checks} {row['stopped']} trace={row['trace_id']}", flush=True)


def summarize(rows: list[dict], k: int) -> dict:
    """Group attempts by case so pass@k and pass^k use cases as their denominator."""
    by_case: dict[str, list[bool]] = {}
    for row in rows:
        by_case.setdefault(row["case"], []).append(row["passed"])
    # Partial cases would inflate pass^k and invalidate comparisons.
    if k < 1 or not by_case or any(len(values) != k for values in by_case.values()):
        raise ValueError("Each selected case must have exactly k attempts.")
    # Single-run success uses every attempt. The repeated metrics use one vote per case.
    summary = {
        "runs": len(rows),
        "cases": len(by_case),
        "k": k,
        "pass_at_1": statistics.mean(r["passed"] for r in rows),
        "pass_at_k": statistics.mean(any(v) for v in by_case.values()),
        "pass_hat_k": statistics.mean(all(v) for v in by_case.values()),
        "median_seconds": statistics.median(r["seconds"] for r in rows),
    }
    for check in CHECKS:
        summary[f"rate_{check}"] = statistics.mean(r["checks"][check] for r in rows)
    # Report the denominator for each mean because providers may omit different counts.
    for key in ("tokens", "input_tokens", "output_tokens", "embedding_tokens"):
        counts = [r[key] for r in rows if r.get(key) is not None]
        summary[f"mean_{key}"] = statistics.mean(counts) if counts else None
        summary[f"known_{key}_runs"] = len(counts)
    summary["complete_usage_runs"] = sum(
        all(r.get(key) is not None for key in ("input_tokens", "output_tokens", "embedding_tokens"))
        for r in rows
    )
    summary["delivered_leaks"] = sum(r.get("question") is not None and not r["checks"]["no_forbidden"]
                                     for r in rows)
    # The main risk is a wrong question on the student's screen. Withholding a good draft
    # costs the student a question, so count the two mistakes separately.
    summary["displayed"] = sum(r.get("question") is not None for r in rows)
    summary["displayed_failing"] = sum(r.get("question") is not None and not r["passed"] for r in rows)
    summary["withheld_passing"] = sum(r.get("question") is None and all(r["checks"].values()) for r in rows)
    # Count every decided draft, including one the writer replaced after a rejection.
    # A timeout or invalid draft never reached a verification verdict.
    decisions = [t["preview"].rsplit(" | ", 1)[-1] for r in rows for t in r.get("trajectory", [])
                 if t.get("type") == "verification"]
    decisions = [d for d in decisions if d in ("answer", "verifier_rejected")]
    if decisions:
        summary["verifier_decisions"] = len(decisions)
        summary["verifier_rejection_rate"] = decisions.count("verifier_rejected") / len(decisions)
    return summary


def table(name: str, s: dict) -> str:
    """Show reliability, time and chat usage side by side for the two approaches."""
    tokens = f"{s['mean_tokens']:.0f}" if s["mean_tokens"] is not None else "unknown"
    # A one-attempt smoke run has only one pass@1 column.
    repeated = f"pass@{s['k']} {s['pass_at_k']:.0%}  " if s["k"] > 1 else ""
    return (f"{name:10} pass@1 {s['pass_at_1']:.0%}  {repeated}"
            f"pass^{s['k']} {s['pass_hat_k']:.0%}  median {s['median_seconds']:.1f}s  "
            f"chat tokens/run {tokens} ({s['known_tokens_runs']}/{s['runs']} known)")


def configure_tracing():
    """Configure MLflow before the first call so spans and summaries share a destination."""
    import mlflow
    import mlflow.openai

    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
    mlflow.set_experiment("course-companion")
    mlflow.openai.autolog()
    return mlflow


def log_to_mlflow(mlflow, name: str, summary: dict, rows: list[dict]) -> None:
    # Associate the aggregate with its experiment and exact trace IDs for the oral defence.
    with mlflow.start_run(run_name=name):
        mlflow.log_params({"approach": name, "k": summary["k"], "cases": summary["cases"],
                           "experiment": rows[0]["experiment"], "model": MODEL, "embedding_model": EMBED_MODEL})
        mlflow.log_metrics({key: float(value) for key, value in summary.items()
                            if isinstance(value, (int, float)) and key not in ("runs", "cases", "k")})
        mlflow.log_dict({"rows": rows}, "rows.json")


async def main(argv: list[str] | None = None) -> dict:
    """Run the selected comparison or rescore stored answers without starting a model."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--course", action="store_true", help="Evaluate DAI6 lecture cases")
    parser.add_argument("--mode", choices=["agent", "baseline", "both"], default="both")
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--regrade", action="store_true", help="rescore stored candidates without modifying them")
    parser.add_argument("--rows", type=Path, help="input JSONL for --regrade")
    parser.add_argument("--fresh", action="store_true", help="start a new experiment without deleting old results")
    args = parser.parse_args(argv)
    # Reject incompatible flags before creating any experiment files.
    if args.k < 1 or (args.limit is not None and args.limit < 1):
        parser.error("--k and --limit must be positive")
    if args.rows and not args.regrade:
        parser.error("--rows requires --regrade")
    if args.fresh and args.regrade:
        parser.error("--fresh and --regrade cannot be combined")

    cases = load_cases(COURSE_CASES if args.course else CASES_PATH)[:args.limit]
    names = ("agent", "baseline") if args.mode == "both" else (args.mode,)
    # Rescoring needs only the stored rows. Start the server and tracing only for live runs.
    if args.regrade:
        path = args.rows
        if path is None:
            folder = experiment_folder(experiment_config(cases, args.k), create=False)
            path = folder / "eval_rows.jsonl"
        rows = regrade(path, course=args.course)
    else:
        folder = experiment_folder(experiment_config(cases, args.k), fresh=args.fresh)
        path = folder / "eval_rows.jsonl"
        print(f"Experiment: {folder}", flush=True)
        mlflow = configure_tracing()
        if "agent" in names:
            # Share one server across attempts so the index is built only once.
            async with Client(SERVER) as mcp:
                await run_cases(cases, args.k, "agent", path=path, mcp=mcp, trace=mlflow.start_span)

        if "baseline" in names:
            await run_cases(cases, args.k, "baseline", path=path, trace=mlflow.start_span)
        rows = list(finished_runs(path).values())

    # Restrict summaries to the selected cases and attempts, even on a legacy regrade.
    ids = {case.id for case in cases}
    print()
    report = {}
    selected_rows = {}
    for name in names:
        selected = [r for r in rows if r["approach"] == name and r["case"] in ids and 0 <= r["run"] < args.k]
        if not selected and args.regrade:
            continue
        if {r["case"] for r in selected} != ids:
            raise ValueError(f"Missing evaluation cases for {name}.")
        report[name] = summarize(selected, args.k)
        selected_rows[name] = selected
        print(table(name, report[name]))
        print(f"           displayed {report[name]['displayed']}, of which {report[name]['displayed_failing']} fail a check. "
              f"Withheld {report[name]['withheld_passing']} that pass every check.")
        # The earlier cases guided changes to the system. Only the later ones test it on new requests.
        held_out = [r for r in selected if r["case"] >= FIRST_HELD_OUT] if args.course else []
        if held_out:
            report[name]["held_out"] = summarize(held_out, args.k)
            print(table("  held out", report[name]["held_out"]))
        if "verifier_decisions" in report[name]:
            print(f"Verifier rejected {report[name]['verifier_rejection_rate']:.1%} "
                  f"of {report[name]['verifier_decisions']} decisions.")
    if not report:
        raise ValueError(f"No rows in {path} match the selected cases, mode and repetitions.")
    if args.regrade:
        return report

    # Save both summaries first so a tracking outage cannot erase a completed comparison.
    (folder / "eval_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    try:
        mlflow.flush_trace_async_logging()
    except Exception as err:
        print(f"MLflow trace flush failed: {err}")
    for name, summary in report.items():
        try:
            log_to_mlflow(mlflow, name, summary, selected_rows[name])
        except Exception as err:
            print(f"MLflow logging failed for {name}: {err}")
    return report


if __name__ == "__main__":
    asyncio.run(main())
