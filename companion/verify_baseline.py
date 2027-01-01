"""Measure a middle option: the single-prompt baseline followed by the independent verifier.

    uv run --locked python -m companion.verify_baseline docs/runs/final_run_rows.jsonl

The drafts come from the saved evaluation, so this makes only the verifier calls.
"""

import argparse
import json
import statistics
import time
from pathlib import Path

from companion.contracts import Question
from companion.evaluate import FIRST_NEW_CASE, load_attempts
from companion.llm import MODEL, get_client
from companion.tools import load_slides
from companion.verifier import verify


def summarize(rows: list[dict]) -> dict:
    """Compare what the student would see with and without the second model call."""
    shown = [row for row in rows if row["question"]]
    kept = [row for row in shown if row["accepted"]]
    return {
        "attempts": len(rows),
        "without_verifier": {"passed": sum(row["passed"] for row in shown), "displayed": len(shown),
                             "displayed_failing": sum(not row["passed"] for row in shown)},
        "with_verifier": {"passed": sum(row["passed"] for row in kept), "displayed": len(kept),
                          "displayed_failing": sum(not row["passed"] for row in kept)},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", type=Path, help="Saved rows of an evaluation")
    path = parser.parse_args().path
    rows = [row for row in load_attempts(path).values() if row["approach"] == "baseline"]
    slides, llm = load_slides(), get_client()
    # Three attempts often produce the same draft. One decision per distinct draft is enough.
    decisions, seconds = {}, []
    for row in rows:
        draft = row["question"]
        if draft is None:
            continue
        key = json.dumps(draft, sort_keys=True)
        if key not in decisions:
            started = time.perf_counter()
            decision = verify(Question.model_validate(draft), slides[draft["section_id"]], llm)
            seconds.append(time.perf_counter() - started)
            decisions[key] = {"case": row["case"], **draft, "passed_checks": row["passed"],
                              "accepted": decision.accepted, "selected": decision.answer,
                              "reason": decision.reason}
            print(row["case"], "accept" if decision.accepted else "reject",
                  "passes checks" if row["passed"] else "fails a check", flush=True)
        row["accepted"] = decisions[key]["accepted"]
    report = {"model": MODEL, "verifier_calls": len(decisions), "median_verifier_seconds": statistics.median(seconds),
              "all": summarize(rows),
              "seen": summarize([row for row in rows if row["case"] < FIRST_NEW_CASE]),
              "held_out": summarize([row for row in rows if row["case"] >= FIRST_NEW_CASE]),
              "drafts": list(decisions.values())}
    report_path = path.with_name(f"{path.stem}_baseline_verified.json")
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("all", "seen", "held_out", "median_verifier_seconds")}, indent=2))


if __name__ == "__main__":
    main()
