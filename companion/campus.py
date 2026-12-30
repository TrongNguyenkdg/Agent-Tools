"""Course catalogue of the (fictional) Scheldt Polytechnic. Plain Python, no LLM code."""

import json
from pathlib import Path

# Resolve the catalogue relative to this module so the MCP subprocess can find it.
DATA = Path(__file__).parent.parent / "data"
COURSES = json.loads((DATA / "courses.json").read_text(encoding="utf-8"))


class ToolError(Exception):
    """An error the model can read and act on (unknown code, ...)."""


def search_courses(query: str = "", year: int | None = None) -> list[dict]:
    """Courses whose code, name, lecturer or description contains every word of the query."""
    # Match all search words across fields so a lecturer name can narrow a course search.
    words = query.lower().split()
    hits = []
    for c in COURSES:
        text = " ".join([c["code"], c["name"], c["lecturer"], c["description"]]).lower()
        if all(w in text for w in words) and (year is None or c["year"] == year):
            hits.append({"code": c["code"], "name": c["name"], "ects": c["ects"], "year": c["year"],
                         "semester": c["semester"], "lecturer": c["lecturer"]})
    return hits


def get_course(code: str) -> dict:
    """All details of one course, by its code (e.g. ACS301)."""
    for c in COURSES:
        if c["code"].lower() == code.strip().lower():
            return c
    # Give the model real codes to choose from when its first lookup fails.
    known = ", ".join(c["code"] for c in COURSES)
    raise ToolError(f"Unknown course code '{code}'. Use search_courses to find the code. Known codes: {known}")
