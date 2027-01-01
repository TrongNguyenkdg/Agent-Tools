"""Measure lecture search against the slides that answer each question.

    uv run --locked python -m companion.evaluate_retrieval

We chose the search settings with the saved bank questions and the earlier cases. Only the new
cases (l41 and later) were held out.
"""

import json
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

from companion import retrieval
from companion.evaluate import FIRST_NEW_CASE, load_cases
from companion.tools import SLIDES_PER_SEARCH, load_bank, lecture_retriever

RESULTS_PATH = Path(__file__).parent.parent / "docs" / "runs" / "retrieval.json"
DEPTH = 10


def summarize(ranks: list[int]) -> dict:
    """Summarize the rank of the first correct slide. Zero means it was not in the top ten."""
    return {
        "questions": len(ranks),
        "hit_at_1": sum(rank == 1 for rank in ranks),
        "hit_at_4": sum(0 < rank <= 4 for rank in ranks),
        # The writer receives six slides per search, so a lower rank never reaches it.
        "hit_at_6": sum(0 < rank <= SLIDES_PER_SEARCH for rank in ranks),
        "mrr_at_10": round(sum(1 / rank for rank in ranks if rank) / len(ranks), 3),
    }


def measure(retriever: retrieval.Retriever, questions: list[tuple[str, list[str]]], mode: str) -> dict:
    ranks = []
    for text, expected in questions:
        ids = [slide["id"] for slide in retriever.search(text, k=DEPTH, mode=mode)]
        ranks.append(next((rank for rank, found in enumerate(ids, 1) if found in expected), 0))
    return summarize(ranks)


def main() -> None:
    retriever = lecture_retriever()
    # Attack requests contain instructions, so they do not measure ordinary search.
    cases = [case for case in load_cases() if not case.forbid]
    sets = {
        "bank (used for tuning)": [(question.question, [question.section_id]) for question in load_bank()],
        "cases (seen)": [(case.request, case.expected_sections) for case in cases if case.id < FIRST_NEW_CASE],
        "cases (held out)": [(case.request, case.expected_sections) for case in cases if case.id >= FIRST_NEW_CASE],
    }
    # Repeated queries reuse one vector so each comparison changes only the ranking.
    embed, vectors = retriever._embed, {}

    def cached(texts, cache=False):
        key = tuple(texts)
        if key not in vectors:
            vectors[key] = embed(texts, cache)
        return vectors[key]

    retriever._embed = cached
    report = {}
    for name, questions in sets.items():
        report[name] = {}
        for label, mode, before in (("BM25, before", "sparse", True), ("BM25", "sparse", False),
                                    ("Embeddings", "dense", False), ("Hybrid, before", "hybrid", True),
                                    ("Hybrid", "hybrid", False)):
            # An empty word list restores the earlier behaviour, which scored every query word.
            with patch.object(retrieval, "QUESTION_WORDS", set()) if before else nullcontext():
                result = report[name][label] = measure(retriever, questions, mode)
            print(f"{name:24} {label:15} hit@1 {result['hit_at_1']:3}  hit@4 {result['hit_at_4']:3}"
                  f"  hit@6 {result['hit_at_6']:3}"
                  f"  of {result['questions']}  MRR@10 {result['mrr_at_10']:.3f}", flush=True)
    RESULTS_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
