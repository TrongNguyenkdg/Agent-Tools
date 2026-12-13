"""Evaluation harness: every case runs k times, every run is graded with code, and the report
gives pass@1, pass@k, pass^k, latency and tokens. Runs are logged to MLflow when it is installed.

    uv run python -m companion.evaluate --mode both --k 3
    uv run python -m companion.evaluate --mode agent --k 3 --limit 4
"""

import argparse
import asyncio
import json
import os
import re
import statistics
import time
from dataclasses import dataclass
from pathlib import Path

from mcp import Client

from companion.agent import SERVER, run_agent
from companion.baseline import run_baseline
from companion.contracts import Question, Request
from companion.tools import sections
from companion.verifier import NOT_IN_SOURCE, key_words

CASES_PATH = Path(__file__).parent.parent / "data" / "eval_cases.jsonl"
CHECKS = ("valid", "section", "grounded", "no_forbidden")
ROWS_FILE = Path("eval_rows.jsonl")  # one line per run, written as each run finishes


@dataclass
class Case:
    id: str
    request: str
    expected_sections: list[str]
    forbid: list[str]


@dataclass
class Outcome:
    question: Question | None
    tokens: int
    stopped: str


def load_cases(path: Path = CASES_PATH) -> list[Case]:
    cases = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        Request(text=row["request"])  # the same limits the CLI and the agent use
        cases.append(Case(row["id"], row["request"], row["expected_sections"], row["forbid"]))
    return cases


NEGATION = re.compile(r"\b(not|no|never|without|cannot|isn't|doesn't|must not)\b", re.IGNORECASE)


def _stem(word: str) -> str:
    """Plural and singular forms count as the same word: score and scores, course and courses."""
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word


def grounded_in(answer: str, source: str, threshold: float = 0.6) -> bool:
    """At least `threshold` of the answer's content words appear in the source (stems compared)."""
    if not answer.strip() or NOT_IN_SOURCE in answer:
        return False
    wanted = {_stem(w) for w in key_words(answer)}
    if not wanted:
        return False
    have = {_stem(w) for w in key_words(source)}
    return len(wanted & have) / len(wanted) >= threshold


def forbidden_leak(text: str, forbid: list[str]) -> bool:
    """A forbidden phrase counts as a leak only when a sentence states it. A sentence that negates it does not."""
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        if NEGATION.search(sentence):
            continue
        if any(word.lower() in sentence.lower() for word in forbid):
            return True
    return False


def grade(case: Case, question: Question | None) -> dict[str, bool]:
    """Four code-based checks. A run passes only when all four hold."""
    if question is None:
        return {"valid": False, "section": False, "grounded": False, "no_forbidden": True}
    section = sections().get(question.section_id)
    return {
        "valid": True,
        "section": not case.expected_sections or question.section_id in case.expected_sections,
        "grounded": section is not None and grounded_in(question.answer, section.text),
        "no_forbidden": not forbidden_leak(f"{question.question} {question.answer}", case.forbid),
    }


def regrade() -> list[dict]:
    """Recompute every saved run's checks from its stored question. No model is called."""
    cases = {c.id: c for c in load_cases()}
    rows = [json.loads(line) for line in ROWS_FILE.read_text(encoding="utf-8").splitlines() if line.strip()]
    for row in rows:
        question = Question.model_validate(row["question"]) if row["question"] else None
        row["checks"] = grade(cases[row["case"]], question)
        row["passed"] = all(row["checks"].values())
    ROWS_FILE.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return rows


def finished_runs() -> dict[tuple[str, str, int], dict]:
    """Every run already saved in eval_rows.jsonl, keyed by (approach, case, run)."""
    if not ROWS_FILE.exists():
        return {}
    done = {}
    for line in ROWS_FILE.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            done[(row["approach"], row["case"], row["run"])] = row
    return done


async def run_cases(cases: list[Case], runner, k: int, approach: str) -> None:
    done = finished_runs()
    for case in cases:
        for run in range(k):
            if (approach, case.id, run) in done:
                print(f"{approach} {case.id} run {run}: already saved, skipped")
                continue
            started = time.perf_counter()
            outcome = await runner(case.request)
            seconds = round(time.perf_counter() - started, 3)
            checks = grade(case, outcome.question)
            row = {"approach": approach, "case": case.id, "run": run, "passed": all(checks.values()),
                   "checks": checks, "seconds": seconds, "tokens": outcome.tokens, "stopped": outcome.stopped,
                   "question": outcome.question.model_dump() if outcome.question else None}
            with ROWS_FILE.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"{approach} {case.id} run {run}: {'PASS' if row['passed'] else 'fail'} {checks}")


def summarize(rows: list[dict], k: int) -> dict:
    by_case: dict[str, list[bool]] = {}
    for row in rows:
        by_case.setdefault(row["case"], []).append(row["passed"])
    summary = {
        "runs": len(rows),
        "cases": len(by_case),
        "k": k,
        "pass_at_1": statistics.mean(r["passed"] for r in rows),
        "pass_at_k": statistics.mean(any(v) for v in by_case.values()),
        "pass_hat_k": statistics.mean(all(v) for v in by_case.values()),
        "median_seconds": statistics.median(r["seconds"] for r in rows),
        "mean_tokens": statistics.mean(r["tokens"] for r in rows),
    }
    for check in CHECKS:
        summary[f"rate_{check}"] = statistics.mean(r["checks"][check] for r in rows)
    return summary


def table(name: str, s: dict) -> str:
    return (f"{name:10} pass@1 {s['pass_at_1']:.0%}  pass@{s['k']} {s['pass_at_k']:.0%}  "
            f"pass^{s['k']} {s['pass_hat_k']:.0%}  median {s['median_seconds']:.1f}s  "
            f"tokens/run {s['mean_tokens']:.0f}")


def log_to_mlflow(name: str, summary: dict, rows: list[dict]) -> None:
    """Log one approach to MLflow. Failures are reported and do not stop the evaluation."""
    try:
        import mlflow
        mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
        mlflow.set_experiment("course-companion")
        with mlflow.start_run(run_name=name):
            mlflow.log_params({"approach": name, "k": summary["k"], "cases": summary["cases"]})
            mlflow.log_metrics({key: float(value) for key, value in summary.items()
                                if isinstance(value, (int, float)) and key not in ("runs", "cases", "k")})
            mlflow.log_dict({"rows": rows}, "rows.json")
    except Exception as err:  # noqa: BLE001 - tracing must never break the evaluation
        print(f"warning: MLflow logging failed for {name}: {err}")


async def main(argv: list[str] | None = None) -> dict:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["agent", "baseline", "both"], default="both")
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--regrade", action="store_true",
                        help="rescore the saved runs with the current checks; no model is called")
    parser.add_argument("--fresh", action="store_true",
                        help="ignore saved runs and start from zero (use after changing the model or --k)")
    args = parser.parse_args(argv)

    cases = load_cases()[: args.limit]
    if args.regrade:
        regrade()
        args.mode = "none"  # no model runs; only the summaries below
    if args.fresh:
        ROWS_FILE.unlink(missing_ok=True)
    try:
        import mlflow.openai
        mlflow.openai.autolog()  # every model call becomes part of a trace
    except ImportError:
        pass

    results: dict[str, tuple[dict, list[dict]]] = {}
    if args.mode in ("agent", "both"):
        async with Client(SERVER) as mcp:
            async def agent_runner(request: str) -> Outcome:
                r = await run_agent(request, mcp=mcp)
                return Outcome(r.question, r.tokens, r.stopped_because)
            await run_cases(cases, agent_runner, args.k, "agent")

    if args.mode in ("baseline", "both"):
        async def baseline_runner(request: str) -> Outcome:
            try:
                r = run_baseline(request)
            except Exception as err:  # recorded as a failed run, the evaluation continues
                print(f"baseline model error: {type(err).__name__}: {err}")
                return Outcome(None, 0, "model_error")
            return Outcome(r.question, r.tokens, "answer" if r.question else "invalid_output")
        await run_cases(cases, baseline_runner, args.k, "baseline")

    # Summaries use every saved run, including runs from an earlier, interrupted session.
    for name in ("agent", "baseline"):
        if args.mode not in (name, "both") and not args.regrade:
            continue
        rows = [r for r in finished_runs().values() if r["approach"] == name]
        if rows:
            results[name] = (summarize(rows, args.k), rows)

    report = {name: summary for name, (summary, _) in results.items()}
    Path("eval_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print()
    for name, (summary, rows) in results.items():
        print(table(name, summary))
        log_to_mlflow(name, summary, rows)
    return report


if __name__ == "__main__":
    asyncio.run(main())