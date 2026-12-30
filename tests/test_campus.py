import pytest

from companion import campus


def test_search_by_lecturer_finds_their_courses():
    # A lecturer can teach multiple courses, so check the complete set of matches.
    codes = {c["code"] for c in campus.search_courses("Martens")}
    assert codes == {"ACS101", "ACS201"}


def test_search_filters_by_year():
    # An empty query should still respect the year filter.
    hits = campus.search_courses("", year=3)
    assert hits and all(c["year"] == 3 for c in hits)


def test_get_course_is_case_insensitive():
    # User input may differ from the catalogue in case and surrounding spaces.
    assert campus.get_course(" acs301 ")["name"] == "Data and AI 6"


def test_unknown_code_gives_actionable_error():
    # A useful error should tell the agent which lookup to try next.
    with pytest.raises(campus.ToolError) as err:
        campus.get_course("ACS999")
    assert "search_courses" in str(err.value)
    assert "ACS101" in str(err.value)
