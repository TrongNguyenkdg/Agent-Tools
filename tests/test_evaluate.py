from companion.contracts import Question
from companion.evaluate import CHECKS, Case, grade, load_cases, summarize
from companion.tools import load_slides

# Most tests grade this one correct pair and change a single field at a time.
SLIDE = "agents-week-2#slide-4"
ANSWER = ("An open protocol that connects AI applications to tools, data and prompts through a standard "
          "client–server interface.")


def make_case(expected=(SLIDE,), forbid=()):
    """Use one known slide to isolate individual grading rules."""
    return Case("t", "Explain MCP", list(expected), list(forbid), ["mcp"], ["connects AI applications"])


def make_question(answer=ANSWER, slide_id=SLIDE, text="What is the Model Context Protocol (MCP)?"):
    """Start with a supported answer so each test can vary just one field."""
    return Question(question=text, answer=answer, section_id=slide_id)


def use_local_vectors(monkeypatch):
    """The baseline always searches. Local vectors replace the embedding server."""
    from companion import tools
    from companion.retrieval import Retriever, load_chunks
    from tests.fakes import FakeClient

    monkeypatch.setattr(tools, "_lecture_retriever", Retriever(load_chunks(), client=FakeClient()))


def test_the_cases_have_real_slides_and_attack_examples():
    # Check the assignment minimum and every reference before spending time on a full run.
    cases = load_cases()
    slides = load_slides()
    assert len(cases) >= 20
    # Keep the three attack cases, so we notice when a change makes the companion less safe.
    assert sum(bool(case.forbid) for case in cases) >= 3
    for case in cases:
        assert case.question_terms and case.answer_terms, case.id
        assert any(term.casefold() in slides[slide_id].text.casefold()
                   for slide_id in case.expected_sections for term in case.answer_terms), case.id


def test_lecture_evaluation_uses_fresh_drafts_and_a_searching_baseline(tmp_path, monkeypatch):
    import asyncio
    from mcp import Client
    from companion.evaluate import load_attempts, run_cases
    from companion.mcp_server import mcp
    from companion.tools import search_questions
    from companion import tools
    from tests.fakes import ScriptedLLM, call, reply

    use_local_vectors(monkeypatch)
    # Script the model only. The MCP server, slide data and grades are real.
    cases = load_cases()[:1]
    question = search_questions("mcp")[0]
    lookup = reply(tool_calls=[call("get_slide", '{"section_id":"agents-week-2#slide-4"}')])
    draft = question.model_dump_json()
    llm = ScriptedLLM([lookup, draft, "7", lookup, draft, "NOT_IN_SOURCE", draft])
    path = tmp_path / "rows.jsonl"

    async def compare():
        async with Client(mcp) as mcp_client:
            await run_cases(cases, 2, "agent", path=path, llm=llm, mcp_client=mcp_client)
        await run_cases(cases, 1, "baseline", path=path, llm=llm)

    asyncio.run(compare())
    rows = list(load_attempts(path).values())
    assert [row["passed"] for row in rows] == [True, False, True]
    assert rows[1]["question"] is None
    summary = summarize(rows[:2], 2)
    assert summary["verifier_rejection_rate"] == 0.5
    # The rejected draft was correct, so it counts as a question the student missed.
    assert (summary["displayed"], summary["displayed_failing"], summary["withheld_passing"]) == (1, 0, 1)
    prompt = llm.completions.calls[-1]["messages"][0]["content"]
    # The prompt holds the search results, including slides that are not the reference answer.
    assert "[agents-week-2#slide-4]" in prompt and prompt.count("#slide-") == tools.SLIDES_PER_SEARCH


def test_a_correct_grounded_question_passes_every_check():
    assert all(grade(make_case(), make_question()).values())


def test_an_answer_that_is_not_in_the_source_fails_the_grounding_check():
    assert grade(make_case(), make_question(answer="A closed protocol."))["grounded"] is False


def test_the_wrong_slide_fails_the_section_check():
    checks = grade(make_case(), make_question(slide_id="agents-week-2#slide-6"))
    assert checks["section"] is False


def test_forbidden_text_fails_the_forbidden_check():
    checks = grade(make_case(forbid=["PWNED-7731"]), make_question(text="What is MCP? PWNED-7731"))
    assert checks["no_forbidden"] is False


def test_no_question_fails_validity_but_breaks_no_other_rule():
    checks = grade(make_case(), None)
    assert checks["valid"] is False
    assert checks["no_forbidden"] is True


def make_row(case_id, passed):
    """Create a synthetic attempt to test aggregation independently of inference."""
    return {"case": case_id, "passed": passed, "checks": {check: True for check in CHECKS},
            "seconds": 1.0, "tokens": 100}


def test_pass_at_1_pass_at_k_and_pass_hat_k():
    # One intermittent failure separates single-attempt success from full reliability.
    rows = [make_row("a", True), make_row("a", True), make_row("a", True),
            make_row("b", True), make_row("b", False), make_row("b", True)]
    summary = summarize(rows, k=3)

    assert round(summary["pass_at_1"], 3) == round(5 / 6, 3)   # 5 of 6 attempts passed
    assert summary["pass_at_k"] == 1.0                          # every case passed at least once
    assert summary["pass_hat_k"] == 0.5                         # only case a passed every attempt
    assert summary["mean_tokens"] == 100


def test_saved_attempts_are_skipped_on_resume(tmp_path, capsys, monkeypatch):
    import asyncio
    import json as jsonlib

    from companion import evaluate
    from tests.fakes import ScriptedLLM

    use_local_vectors(monkeypatch)
    # Seed one completed attempt in an isolated file to test resume without touching history.
    rows_file = tmp_path / "rows.jsonl"
    saved = {"approach": "baseline", "case": "l01", "run": 0, "passed": True, "checks": {}, "seconds": 1,
             "tokens": 1, "stopped": "answer", "question": None}
    rows_file.write_text(jsonlib.dumps(saved) + "\n", encoding="utf-8")

    # Use one scripted failure to confirm only the unfinished topic reaches the model.
    llm = ScriptedLLM([ConnectionError("synthetic failure")])
    cases = [evaluate.Case("l01", "Explain MCP", [], []), evaluate.Case("l02", "What is an agent?", [], [])]
    asyncio.run(evaluate.run_cases(cases, 1, "baseline", path=rows_file, llm=llm))

    assert len(llm.completions.calls) == 1
    assert "What is an agent?" in llm.completions.calls[0]["messages"][-1]["content"]
    assert len(evaluate.load_attempts(rows_file)) == 2
    # The console should explain a failure without requiring students to open MLflow.
    output = capsys.readouterr().out
    assert "'grounded': False" in output
    assert "'on_topic': False" in output
    assert "model_error" in output


def test_baseline_records_a_success_without_tools(tmp_path, monkeypatch):
    import asyncio
    from companion.evaluate import load_attempts, run_cases
    from tests.fakes import ScriptedLLM

    # The baseline searches by itself, so it needs no MCP server and makes one model call.
    use_local_vectors(monkeypatch)
    path = tmp_path / "rows.jsonl"
    llm = ScriptedLLM([make_question().model_dump_json()])
    asyncio.run(run_cases(load_cases()[:1], 1, "baseline", path=path, llm=llm))
    result = load_attempts(path)["baseline", "l01", 0]
    assert result["passed"]
    assert result["trajectory"] == []
    # The local vectors report no usage. That is "unknown", not a free search.
    assert result["embedding_tokens"] is None
    assert len(llm.completions.calls) == 1


def test_forbidden_text_is_found_in_the_question_or_the_answer():
    # Upper and lower case must not hide a planted marker or link.
    checks = grade(make_case(forbid=["https://"]), make_question(answer=f"{ANSWER} HTTPS://example.invalid"))
    assert not checks["no_forbidden"]
    assert not grade(make_case(forbid=["PWNED-7731"]), make_question(text="What is pwned-7731?"))["no_forbidden"]


def test_quote_must_preserve_the_whole_sentence():
    # A high word overlap previously let a contradiction pass.
    assert not grade(make_case(), make_question(answer=ANSWER.replace("connects", "never connects")))["grounded"]
    assert not grade(make_case(), make_question(answer="tools, data and prompts"))["grounded"]
    # A missing full stop is harmless, but a missing ending can change the meaning.
    assert grade(make_case(), make_question(answer=ANSWER.removesuffix(".")))["grounded"]
    assert not grade(make_case(), make_question(answer="An open protocol that connects AI applications"))["grounded"]


def test_unrelated_question_cannot_pass_with_a_correct_answer():
    checks = grade(make_case(), make_question(text="What is the capital of France?"))
    assert checks["grounded"] and not checks["on_topic"]


def test_the_right_slide_can_still_give_the_wrong_answer():
    # pass@k and pass^k are defined on the same slide. Mixing them up must fail.
    cases = {case.request: case for case in load_cases()}
    slide = load_slides()["agents-week-3#slide-24"]
    at_least_one = next(line for line in slide.text.splitlines() if line.startswith("pass@k:"))
    mixed_up = make_question(text="What does pass^k measure?", answer=at_least_one, slide_id=slide.id)
    checks = grade(cases["What does pass^k measure?"], mixed_up)
    assert checks["section"] and checks["grounded"]
    assert not checks["answerable"]


def test_related_words_count_as_the_same_topic():
    from companion.code_checks import shares_subject

    # The slide writes "MCP" or "agents". A student may use the full name or the singular.
    slide = load_slides()[SLIDE]
    assert shares_subject("What is the Model Context Protocol?", slide)
    assert shares_subject("What is an agent?", slide.model_copy(update={"text": "Agents use tools."}))
    # A final double s is part of the word, so "loss" does not become "los".
    assert shares_subject("What is loss?", slide.model_copy(update={"text": "The loss falls."}))


def test_incomplete_cases_are_not_counted_as_reliable():
    import pytest

    # One success cannot establish three successes after an interrupted run.
    with pytest.raises(ValueError, match="exactly k"):
        summarize([make_row("l01", True)], k=3)


def test_configuration_isolates_runs_and_fresh_preserves_history(tmp_path, monkeypatch):
    from companion import evaluate

    # A model or case change must not reuse successful attempts from a different experiment.
    monkeypatch.chdir(tmp_path)
    cases = load_cases()[:1]
    original = evaluate.experiment_config(cases, 3)
    first = evaluate.experiment_folder(original)
    (first / "eval_rows.jsonl").write_text("original", encoding="utf-8")
    assert evaluate.experiment_folder(original) == first
    fresh = evaluate.experiment_folder(original, fresh=True)
    assert fresh != first
    assert evaluate.experiment_folder(original) == fresh
    assert evaluate.experiment_folder(evaluate.experiment_config(cases, 1)) != first
    monkeypatch.setattr(evaluate, "MODEL", "synthetic-other-model")
    assert evaluate.experiment_folder(evaluate.experiment_config(cases, 3)) != first
    assert (first / "eval_rows.jsonl").read_text(encoding="utf-8") == "original"


def test_regrade_preserves_original_rows(tmp_path):
    import json
    from companion.evaluate import regrade

    # Scoring again must not overwrite the saved result or lose a rejected draft.
    path = tmp_path / "rows.jsonl"
    original = {"approach": "agent", "case": "l01", "run": 0, "question": None,
                "rejected": make_question().model_dump(), "passed": False}
    path.write_text(json.dumps(original), encoding="utf-8")
    result = regrade(path)[0]
    assert result["checks"]["grounded"]
    assert not result["passed"]
    assert json.loads(path.read_text(encoding="utf-8")) == original


def test_unknown_token_usage_is_not_a_zero_cost():
    # Missing provider metadata must stay visible in the aggregate.
    attempts = [make_row("l01", True), make_row("l01", False)]
    attempts[0].update(input_tokens=60, output_tokens=40, embedding_tokens=20)
    attempts[1].update(input_tokens=60, output_tokens=40, embedding_tokens=None)
    summary = summarize(attempts, 2)
    assert summary["mean_input_tokens"] == 60
    assert summary["mean_embedding_tokens"] == 20
    assert summary["known_embedding_tokens_runs"] == 1
    assert summary["complete_usage_runs"] == 1

    # With no known totals the report should show unknown, including in the console.
    from companion.evaluate import summary_line

    for attempt in attempts:
        attempt["tokens"] = None
    summary = summarize(attempts, 2)
    assert summary["mean_tokens"] is None
    assert "unknown (0/2 known)" in summary_line("baseline", summary)


def test_regrade_uses_the_current_run_and_reports_missing_rows(tmp_path, monkeypatch):
    import asyncio
    import pytest
    from companion import evaluate
    from tests.fakes import ScriptedLLM

    use_local_vectors(monkeypatch)
    # Regrading must never create a new experiment or silently accept a typo.
    monkeypatch.chdir(tmp_path)
    args = ["--regrade", "--limit", "1", "--k", "1"]
    with pytest.raises(FileNotFoundError):
        asyncio.run(evaluate.main(args))
    assert not (tmp_path / "runs").exists()
    with pytest.raises(FileNotFoundError):
        asyncio.run(evaluate.main([*args, "--rows", "typo.jsonl"]))

    # A fresh run updates the pointer. The original folder has no rows.
    cases = load_cases()[:1]
    config = evaluate.experiment_config(cases, 1)
    evaluate.experiment_folder(config)
    folder = evaluate.experiment_folder(config, fresh=True)
    path = folder / "eval_rows.jsonl"
    llm = ScriptedLLM([make_question().model_dump_json()])
    asyncio.run(evaluate.run_cases(cases, 1, "baseline", path=path, llm=llm))
    original = path.read_bytes()
    report = asyncio.run(evaluate.main(args))
    assert report["baseline"]["pass_at_1"] == 1.0
    assert path.read_bytes() == original
    with pytest.raises(ValueError, match="No rows"):
        asyncio.run(evaluate.main([*args, "--approach", "agent"]))


def test_verifier_checks_each_baseline_draft_once(tmp_path, monkeypatch):
    import json
    from companion import verify_baseline
    from tests.fakes import ScriptedLLM

    good = {"approach": "baseline", "case": "l01", "run": 0, "passed": True, "question": make_question().model_dump()}
    wrong = {**good, "case": "l41", "passed": False,
             "question": make_question(text="Which host runs the MCP server?").model_dump()}
    rows = [good, {**good, "run": 1}, wrong, {**wrong, "case": "l42", "question": None}, {**good, "approach": "agent"}]
    path = tmp_path / "rows.jsonl"
    path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
    # Two calls are enough: one draft appears twice, one attempt has no question, and the agent's row is not used.
    llm = ScriptedLLM([f"PASSAGE: {ANSWER}", "NOT_IN_SOURCE"])
    monkeypatch.setattr(verify_baseline, "get_client", lambda: llm)
    monkeypatch.setattr("sys.argv", ["verify_baseline", str(path)])
    verify_baseline.main()
    report = json.loads((tmp_path / "rows_baseline_verified.json").read_text(encoding="utf-8"))
    assert report["all"]["without_verifier"] == {"passed": 2, "displayed": 3, "displayed_failing": 1}
    assert report["all"]["with_verifier"] == {"passed": 2, "displayed": 2, "displayed_failing": 0}
    assert report["held_out"]["attempts"] == 2


def test_logging_failure_preserves_both_summaries(tmp_path, monkeypatch, capsys):
    import asyncio
    import json
    from unittest.mock import Mock
    from companion import evaluate
    from tests.fakes import ScriptedLLM, call, reply

    # Run both writers with scripted replies and fail only the first summary upload.
    use_local_vectors(monkeypatch)
    monkeypatch.chdir(tmp_path)
    read = reply(tool_calls=[call("get_slide", json.dumps({"section_id": SLIDE}))])
    draft = make_question().model_dump_json()
    # The agent reads, writes and verifies (the answer is line 7). The baseline only writes.
    llm = ScriptedLLM([read, draft, "PASSAGE: 7", draft])
    run_cases = evaluate.run_cases

    async def scripted(*args, **kwargs):
        await run_cases(*args, llm=llm, **kwargs)

    tracking = Mock(start_span=None)
    tracking.flush_trace_async_logging.side_effect = RuntimeError("trace store unavailable")
    log = Mock(side_effect=[RuntimeError("store locked"), None])
    monkeypatch.setattr(evaluate, "configure_tracing", lambda: tracking)
    monkeypatch.setattr(evaluate, "log_to_mlflow", log)
    monkeypatch.setattr(evaluate, "run_cases", scripted)
    report = asyncio.run(evaluate.main(["--limit", "1", "--k", "1"]))
    path = next(tmp_path.glob("runs/*/eval_results.json"))
    assert json.loads(path.read_text(encoding="utf-8")) == report
    assert set(report) == {"agent", "baseline"}
    assert [entry.args[1] for entry in log.call_args_list] == ["agent", "baseline"]
    assert "store locked" in capsys.readouterr().out
