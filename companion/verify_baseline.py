"""Measure a middle option: the single-prompt baseline followed by the independent verifier.

    uv run --locked python -m companion.verify_baseline docs/runs/lecture_final_rows.jsonl

The drafts come from the saved evaluation, so this makes only the verifier calls.
"""

import argparse
import json
import statistics
import time
from pathlib import Path

from companion.evaluate import FIRST_HELD_OUT, finished_runs
from companion.generator import Draft
from companion.llm import MODEL, get_client
from companion.tools import lecture_sections
from companion.verifier import verify


def summarize(rows: list[dict]) -> dict:
    """Compare what the student would see with and without the second model call."""
    shown = [row for row in rows if row["question"]]
    kept = [row for row in shown if row["accepted"]]
    return {
        "attempts": len(rows),
        "without_verifier": {"passed": sum(r["passed"] for r in shown), "displayed": len(shown),
                             "displayed_failing": sum(not r["passed"] for r in shown)},
        "with_verifier": {"passed": sum(r["passed"] for r in kept), "displayed": len(kept),
                          "displayed_failing": sum(not r["passed"] for r in kept)},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", type=Path, help="rows from a lecture evaluation")
    path = parser.parse_args().path
    rows = [row for row in finished_runs(path).values() if row["approach"] == "baseline"]
    slides, client = lecture_sections(), get_client()
    # Three attempts often produce the same draft. One verdict per distinct draft is enough.
    verdicts, seconds = {}, []
    for row in rows:
        item = row["question"]
        if item is None:
            continue
        key = json.dumps(item, sort_keys=True)
        if key not in verdicts:
            started = time.perf_counter()
            draft = Draft(item["question"], item["answer"], item["section_id"])
            decision = verify(draft, slides[item["section_id"]], client)
            seconds.append(time.perf_counter() - started)
            verdicts[key] = {"case": row["case"], **item, "passed_checks": row["passed"],
                             "accepted": decision.accepted, "selected": decision.answer,
                             "reason": decision.reason}
            print(row["case"], "accept" if decision.accepted else "reject",
                  "passes checks" if row["passed"] else "fails a check", flush=True)
        row["accepted"] = verdicts[key]["accepted"]
    report = {"model": MODEL, "verifier_calls": len(verdicts), "median_verifier_seconds": statistics.median(seconds),
              "all": summarize(rows),
              "seen": summarize([r for r in rows if r["case"] < FIRST_HELD_OUT]),
              "held_out": summarize([r for r in rows if r["case"] >= FIRST_HELD_OUT]),
              "drafts": list(verdicts.values())}
    output = path.with_name(f"{path.stem}_baseline_verified.json")
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("all", "seen", "held_out", "median_verifier_seconds")}, indent=2))


if __name__ == "__main__":
    main()
