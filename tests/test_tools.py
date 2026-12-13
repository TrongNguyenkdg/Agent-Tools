import pytest

from companion import tools
from companion.campus import ToolError
from companion.retrieval import Retriever, load_chunks
from tests.fakes import FakeClient


@pytest.fixture
def fake_search(monkeypatch):
    monkeypatch.setattr(tools, "_retriever", Retriever(load_chunks(), client=FakeClient()))


def test_get_section_returns_text_and_source():
    section = tools.get_section("retake-exams#retake-fee")
    assert "free of charge" in section.text
    assert section.source == "Retake exams > Retake fee"


def test_get_section_unknown_id_tells_the_model_what_to_do():
    with pytest.raises(ToolError, match="search_regulations"):
        tools.get_section("nope#missing")


def test_search_regulations_rejects_an_empty_query():
    with pytest.raises(ToolError, match="empty"):
        tools.search_regulations("   ")


def test_search_regulations_finds_the_fee_section(fake_search):
    ids = [hit.id for hit in tools.search_regulations("retake exam fee", k=3)]
    assert "retake-exams#retake-fee" in ids


def test_search_regulations_caps_the_number_of_results(fake_search):
    assert len(tools.search_regulations("exam", k=500)) <= tools.MAX_RESULTS


def test_search_courses_rejects_a_year_that_does_not_exist():
    with pytest.raises(ToolError, match="1, 2 or 3"):
        tools.search_courses("", year=7)


def test_get_course_returns_details_and_prerequisites():
    course = tools.get_course("ACS301")
    assert course.exam == "portfolio and oral exam"
    assert course.prerequisites == ["ACS204"]
