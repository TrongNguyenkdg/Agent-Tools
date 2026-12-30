import pytest

from companion import tools
from companion.campus import ToolError
from companion.retrieval import Retriever, load_chunks
from tests.fakes import FakeClient


@pytest.fixture
def fake_search(monkeypatch):
    """Supply local vectors so the search tool can be exercised without model calls."""
    monkeypatch.setattr(tools, "_retriever", Retriever(load_chunks(), client=FakeClient()))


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


def test_search_courses_rejects_a_year_that_does_not_exist():
    # Reject invalid filters rather than treating them as empty searches.
    with pytest.raises(ToolError, match="1, 2 or 3"):
        tools.search_courses("", year=7)


def test_get_course_returns_details_and_prerequisites():
    # The full lookup should include fields omitted from the search summary.
    course = tools.get_course("ACS301")
    assert course.exam == "portfolio and oral exam"
    assert course.prerequisites == ["ACS204"]
