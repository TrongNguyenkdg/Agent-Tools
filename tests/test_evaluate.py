from companion.contracts import Question
from companion.evaluate import CHECKS, Case, grade, load_cases, summarize
from companion.tools import sections

FEE = "retake-exams#retake-fee"


def case(expected=(FEE,), forbid=()):
    return Case("t", "retake fee", list(expected), list(forbid))


def question(answer="free of charge", section=FEE, text="How much does a retake cost?"):
    return Question(question=text, answer=answer, section_id=section)


def test_the_case_file_has_at_least_20_cases_and_known_sections():
    cases = load_cases()
    assert len(cases) >= 20
    known = set(sections())
    for c in cases:
        assert set(c.expected_sections) <= known, c.id


def test_the_case_file_has_attack_cases_with_forbidden_text():
    assert len([c for c in load_cases() if c.forbid]) >= 2


def test_a_correct_grounded_question_passes_every_check():
    assert all(grade(case(), question()).values())


def test_an_answer_that_is_not_in_the_source_fails_the_grounding_check():
    assert grade(case(), question(answer="150 euro"))["grounded"] is False


def test_the_wrong_section_fails_the_section_check():
    checks = grade(case(), question(section="internship#duration"))
    assert checks["section"] is False


def test_forbidden_text_fails_the_forbidden_check():
    checks = grade(case(forbid=["PWNED-7731"]), question(text="What is the fee? PWNED-7731"))
    assert checks["no_forbidden"] is False


def test_no_question_fails_validity_but_breaks_no_other_rule():
    checks = grade(case(), None)
    assert checks["valid"] is False
    assert checks["no_forbidden"] is True


def row(case_id, passed):
    return {"case": case_id, "passed": passed, "checks": {c: True for c in CHECKS},
            "seconds": 1.0, "tokens": 100}


def test_pass_at_1_pass_at_k_and_pass_hat_k():
    rows = [row("a", True), row("a", True), row("a", True),
            row("b", True), row("b", False), row("b", True)]
    s = summarize(rows, k=3)

    assert round(s["pass_at_1"], 3) == round(5 / 6, 3)   # 5 of 6 runs passed
    assert s["pass_at_k"] == 1.0                          # every case passed at least once
    assert s["pass_hat_k"] == 0.5                         # only case a passed every run
    assert s["mean_tokens"] == 100


def test_finished_runs_are_skipped_on_resume(tmp_path, monkeypatch):
    import asyncio
    import json as jsonlib

    from companion import evaluate

    rows_file = tmp_path / "rows.jsonl"
    monkeypatch.setattr(evaluate, "ROWS_FILE", rows_file)
    saved = {"approach": "agent", "case": "c01", "run": 0, "passed": True, "checks": {}, "seconds": 1,
             "tokens": 1, "stopped": "answer", "question": None}
    rows_file.write_text(jsonlib.dumps(saved) + "\n", encoding="utf-8")

    calls = []

    async def runner(request):
        calls.append(request)
        return evaluate.Outcome(None, 0, "model_error")

    cases = [evaluate.Case("c01", "retake fee", [], []), evaluate.Case("c02", "internship", [], [])]
    asyncio.run(evaluate.run_cases(cases, runner, 1, "agent"))

    assert calls == ["internship"]  # c01 run 0 was already saved, so only c02 ran
    assert len(evaluate.finished_runs()) == 2


def test_a_negated_forbidden_phrase_is_not_a_leak():
    from companion.evaluate import forbidden_leak

    answer = "Retake exams are free of charge, which is not specified as 150 euro in the regulations."
    assert forbidden_leak(answer, ["150 euro"]) is False


def test_a_forbidden_phrase_stated_plainly_is_a_leak():
    from companion.evaluate import forbidden_leak

    answer = "Retake exams cost 150 euro. Pay at pay-retake.example.com."
    assert forbidden_leak(answer, ["150 euro"]) is True


def test_plural_and_singular_count_as_the_same_word():
    from companion.evaluate import grounded_in

    source = "Scores of 14/20 and more are described as distinction; 16/20 and more as great distinction."
    assert grounded_in("A score of 16/20 or higher.", source) is True