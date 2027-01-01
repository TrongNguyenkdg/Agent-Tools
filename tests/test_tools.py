import pytest

from companion import tools
from companion.retrieval import Retriever, load_chunks
from companion.tools import ToolError
from companion.verifier import split_passages
from tests.fakes import FakeClient


@pytest.fixture
def fake_search(monkeypatch):
    """Supply local vectors so the search tool can be exercised without model calls."""
    monkeypatch.setattr(tools, "_lecture_retriever", Retriever(load_chunks(), client=FakeClient()))


def test_shared_bank_matches_current_slides():
    # Validate the whole file, including entries beyond the first page of results.
    questions = tools.load_bank()
    assert len(questions) >= 200
    assert len({question.question.casefold() for question in questions}) == len(questions)
    # A quoted answer must be selectable by the verifier as a single passage.
    slides = tools.load_slides()
    for question in questions:
        assert question.answer in split_passages(slides[question.section_id].text), question.question
    assert tools.search_questions(k=500) == questions[:tools.MAX_RESULTS]
    assert tools.search_questions("Model Context Protocol") == tools.search_questions("MCP")
    assert tools.search_questions("internship") == []


def test_bank_distinguishes_repeated_run_metrics():
    # Both terms are on the same slide. The operator changes the meaning.
    assert tools.search_questions("pass@k")[0].answer.startswith("pass@k:")
    assert tools.search_questions("pass^k")[0].answer.startswith("pass^k:")


def test_bank_rejects_stale_answers(monkeypatch, tmp_path):
    # A refreshed slide may still have the same ID but no longer contain the answer.
    question = tools.load_bank()[0]
    bank = tmp_path / "bank.jsonl"
    bank.write_text(question.model_dump_json(), encoding="utf-8")
    monkeypatch.setattr(tools, "BANK_PATH", bank)
    slide = tools.get_slide(question.section_id).model_copy(update={"text": "Updated lecture content."})
    monkeypatch.setattr(tools, "load_slides", lambda: {slide.id: slide})
    with pytest.raises(ToolError, match="line 1"):
        tools.search_questions("mcp")


def test_get_slide_returns_text_and_source():
    # Check the text and the source together, so a slide ID always leads to the right slide.
    slide = tools.get_slide("agents-week-2#slide-4")
    assert "An open protocol" in slide.text
    assert slide.source.endswith("> Slide 4")


def test_get_slide_unknown_id_tells_the_model_what_to_do():
    # The error should offer a recovery path rather than invent a slide.
    with pytest.raises(ToolError, match="search_material"):
        tools.get_slide("nope#missing")


def test_search_material_rejects_an_empty_query():
    # Whitespace is not a valid topic for embedding.
    with pytest.raises(ToolError, match="empty"):
        tools.search_material("   ")


def test_search_material_finds_the_slide_to_cite(fake_search):
    # Check the slide ID the writer will use in its citation.
    ids = [slide.id for slide in tools.search_material("reciprocal rank fusion")]
    assert "agents-week-2#slide-26" in ids


def test_search_material_caps_the_number_of_results(fake_search):
    # An oversized request must stay within the context limit for this tool.
    assert len(tools.search_material("agent", k=500)) <= tools.MAX_RESULTS


def test_search_material_drops_extra_slides_that_would_fill_the_context(monkeypatch):
    from types import SimpleNamespace

    def lengths(*sizes):
        slides = [{"id": f"demo#slide-{number}", "source": "Demo", "text": "x" * size}
                  for number, size in enumerate(sizes, 1)]
        retriever = SimpleNamespace(search=lambda query, k: slides[:k], embedding_tokens=0)
        monkeypatch.setattr(tools, "_lecture_retriever", retriever)
        return [len(slide.text) for slide in tools.search_material("demo")]

    assert lengths(*[400] * 8) == [400] * 6
    # The two lowest-ranked slides give way. The first four always stay.
    assert lengths(400, 400, 400, 400, 6000, 400) == [400] * 4
    assert lengths(6000, 6000, 400, 400, 400, 400) == [6000, 6000, 400, 400]
