import pytest

from companion import tools
from companion.campus import ToolError
from companion.retrieval import Retriever, load_chunks
from companion.verifier import passages
from tests.fakes import FakeClient


@pytest.fixture
def fake_search(monkeypatch):
    """Supply local vectors so the search tool can be exercised without model calls."""
    monkeypatch.setattr(tools, "_retriever", Retriever(load_chunks(), client=FakeClient()))


def test_shared_bank_matches_current_slides():
    # Validate the whole file, including entries beyond the first page of results.
    items = tools.bank_questions()
    assert len(items) >= 200
    assert len({item.question.casefold() for item in items}) == len(items)
    # A quoted answer must be selectable by the verifier as a single passage.
    slides = tools.lecture_sections()
    for item in items:
        assert item.answer in passages(slides[item.section_id].text), item.question
    assert tools.search_questions(k=500) == items[:tools.MAX_RESULTS]
    assert tools.search_questions("Model Context Protocol") == tools.search_questions("MCP")
    assert tools.search_questions("internship") == []


def test_bank_distinguishes_repeated_run_metrics():
    # Both terms are on the same slide. The operator changes the meaning.
    assert tools.search_questions("pass@k")[0].answer.startswith("pass@k:")
    assert tools.search_questions("pass^k")[0].answer.startswith("pass^k:")


def test_bank_rejects_stale_answers(monkeypatch, tmp_path):
    # A refreshed slide may still have the same ID but no longer contain the answer.
    item = tools.bank_questions()[0]
    bank = tmp_path / "bank.jsonl"
    bank.write_text(item.model_dump_json(), encoding="utf-8")
    monkeypatch.setattr(tools, "BANK", bank)
    slide = tools.get_slide(item.section_id).model_copy(update={"text": "Updated lecture content."})
    monkeypatch.setattr(tools, "lecture_sections", lambda: {slide.id: slide})
    with pytest.raises(ToolError, match="line 1"):
        tools.search_questions("mcp")


def test_get_section_returns_text_and_source():
    # Verify the evidence and its label together so citations stay meaningful.
    section = tools.get_section("retake-exams#retake-fee")
    assert "free of charge" in section.text
    assert section.source == "Retake exams > Retake fee"


def test_get_section_unknown_id_tells_the_model_what_to_do():
    # The error should offer a recovery path rather than invent a section.
    with pytest.raises(ToolError, match="search_regulations"):
        tools.get_section("nope#missing")


def test_search_regulations_rejects_an_empty_query():
    # Whitespace is not a valid topic for embedding.
    with pytest.raises(ToolError, match="empty"):
        tools.search_regulations("   ")


def test_search_regulations_finds_the_fee_section(fake_search):
    # Check the section ID the writer will use in its citation.
    ids = [hit.id for hit in tools.search_regulations("retake exam fee", k=3)]
    assert "retake-exams#retake-fee" in ids


def test_search_regulations_caps_the_number_of_results(fake_search):
    # An oversized request must stay within the context limit for this tool.
    assert len(tools.search_regulations("exam", k=500)) <= tools.MAX_RESULTS


def test_search_material_drops_extra_slides_that_would_fill_the_context(monkeypatch):
    from types import SimpleNamespace

    def lengths(*sizes):
        hits = [{"id": f"demo#slide-{n}", "source": "Demo", "text": "x" * size} for n, size in enumerate(sizes, 1)]
        index = SimpleNamespace(search=lambda query, k: hits[:k], embedding_tokens=0)
        monkeypatch.setattr(tools, "_lecture_retriever", index)
        return [len(hit.text) for hit in tools.search_material("demo")]

    assert lengths(*[400] * 8) == [400] * 6
    # The two lowest-ranked slides give way. The first four always stay.
    assert lengths(400, 400, 400, 400, 6000, 400) == [400] * 4
    assert lengths(6000, 6000, 400, 400, 400, 400) == [6000, 6000, 400, 400]


def test_search_courses_rejects_a_year_that_does_not_exist():
    # Reject invalid filters rather than treating them as empty searches.
    with pytest.raises(ToolError, match="1, 2 or 3"):
        tools.search_courses("", year=7)


def test_get_course_returns_details_and_prerequisites():
    # The full lookup should include fields omitted from the search summary.
    course = tools.get_course("ACS301")
    assert course.exam == "portfolio and oral exam"
    assert course.prerequisites == ["ACS204"]
