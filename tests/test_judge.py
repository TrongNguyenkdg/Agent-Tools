"""The judge must fail closed, and its calibration must depend on human labels."""

import csv
import json

import pytest

from companion import judge
from companion.tools import load_bank, load_slides
from tests.fakes import ScriptedLLM

GOOD = '{"reason": "Stated on the slide.", "answerable": true, "correct": true}'


def test_judge_returns_a_typed_verdict_and_rejects_unusable_replies():
    question = load_bank()[0]
    slide = load_slides()[question.section_id]
    llm = ScriptedLLM([GOOD, "Looks fine to me", '{"answerable": true}'])
    assert judge.judge(question, slide, llm).correct
    # A missing field must not turn into an approval.
    assert judge.judge(question, slide, llm) is None
    assert judge.judge(question, slide, llm) is None
    prompt = llm.completions.calls[0]["messages"][0]["content"]
    assert slide.text in prompt and question.answer in prompt


def test_sample_is_repeatable_balanced_and_spread_over_the_lectures():
    bank = load_bank()
    pairs = judge.build_sample(bank)
    assert pairs == judge.build_sample(bank)
    kinds = [pair.kind for pair in pairs]
    assert len(pairs) == 24 and {kinds.count(kind) for kind in kinds} == {8}
    assert len({pair.item.section_id for pair in pairs}) == 24
    assert len({pair.item.section_id.split("#")[0] for pair in pairs}) >= 8
    # The planted mistakes must differ from every saved pair.
    saved = {(question.question, question.answer) for question in bank}
    assert all(((pair.item.question, pair.item.answer) in saved) == (pair.kind == "saved") for pair in pairs)


def test_sheet_hides_the_planted_mistakes_and_keeps_existing_labels(tmp_path):
    path = tmp_path / "labels.csv"
    pairs = judge.build_sample(load_bank())
    judge.write_sheet(pairs, path)
    text = path.read_text(encoding="utf-8-sig")
    assert "swapped_answer" not in text and "other_slide" not in text
    assert len(judge.load_labels(path)) == 24
    with pytest.raises(FileExistsError):
        judge.write_sheet(pairs, path)


def test_score_uses_only_labels_the_students_agree_on(tmp_path):
    path = tmp_path / "labels.csv"
    # Excel can save the file with Windows encoding. The labels must still load.
    with path.open("w", encoding="cp1252", newline="") as file:
        sheet = csv.writer(file, delimiter=";")
        sheet.writerow(["id", "notes", "student1_answerable", "student1_correct",
                        "student2_answerable", "student2_correct"])
        sheet.writerows([["j01", "é", "y", "n", "y", "N"], ["j02", "", "y", "y", "yes", "n"],
                         ["j03", "", "y", "y", "", ""], ["j04", "", "", "", "", ""]])
    verdict = json.loads(GOOD)
    report = judge.score(judge.load_labels(path), {"j01": verdict, "j02": verdict, "j03": None, "j04": verdict})
    assert report["correct"] == {"labelled": 2, "judged": 1, "agreement": 0.0, "wrongly_approved": 1,
                                 "wrongly_rejected": 0, "labelled_by_both": 2, "students_disagreed": 1}
    assert report["answerable"]["agreement"] == 1.0
    path.write_text(path.read_text(encoding="cp1252").replace("yes", "maybe"), encoding="utf-8")
    with pytest.raises(ValueError, match="j02"):
        judge.load_labels(path)


def test_check_asks_the_judge_and_the_verifier_about_every_pair(tmp_path):
    question = load_bank()[0]
    pairs = [judge.Pair(id=name, kind="saved", item=question) for name in ("j01", "j02")]
    # Both models confirm the first pair. For the second pair neither reply counts as approval.
    llm = ScriptedLLM([GOOD, f"PASSAGE: {question.answer}", "Looks fine to me", "NOT_IN_SOURCE"])
    path = tmp_path / "check.jsonl"
    rows = judge.check(pairs, llm, path)
    assert [row["verifier_accepted"] for row in rows] == [True, False]
    assert [row["verdict"] for row in rows] == [json.loads(GOOD), None]
    assert [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] == rows


def test_rows_are_judged_once_per_distinct_draft(tmp_path):
    question = load_bank()[0].model_dump()
    path = tmp_path / "rows.jsonl"
    base = {"approach": "agent", "case": "l01", "question": question, "rejected": None, "stopped": "answer"}
    rows = [{**base, "run": 0}, {**base, "run": 1},
            {**base, "run": 2, "question": None, "rejected": question, "stopped": "unsafe_output"}]
    path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
    # Two identical displayed drafts share one call. A guard rejection is not judged.
    summary = judge.judge_rows(path, ScriptedLLM([GOOD]))
    assert summary == {"agent displayed": {"attempts": 2, "unusable": 0, "answerable": 2, "correct": 2}}
    assert (tmp_path / "rows_judge.json").is_file()
