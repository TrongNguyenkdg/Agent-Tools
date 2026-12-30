"""The tools of the course companion. Plain functions with typed results.

The MCP server exposes them (companion/mcp_server.py). Each docstring is what the model reads
to decide when to call a tool. Mistakes the model can fix raise ToolError with a helpful message.
"""

from pathlib import Path

from companion import campus
from companion.campus import ToolError
from companion.contracts import CourseDetail, CourseSummary, SectionHit
from companion.retrieval import Retriever, load_chunks

CACHE = Path(__file__).parent.parent / ".embeddings.json"
MAX_RESULTS = 10
YEARS = {1, 2, 3}

# Keep text lookups independent of embeddings so get_section also works offline.
_sections: dict[str, SectionHit] | None = None
_retriever: Retriever | None = None


def sections() -> dict[str, SectionHit]:
    """All regulation sections by id. Reads the text only: no embedding model needed."""
    global _sections
    if _sections is None:
        _sections = {c.id: SectionHit(id=c.id, source=f"{c.doc} > {c.heading}", text=c.text)
                     for c in load_chunks()}
    return _sections


def retriever() -> Retriever:
    """Hybrid search. The first call embeds all sections with the model in .env."""
    global _retriever
    if _retriever is None:
        _retriever = Retriever(load_chunks(), cache_path=CACHE)
    return _retriever


def search_regulations(query: str, k: int = 4) -> list[SectionHit]:
    """Search the study regulations of Scheldt Polytechnic (exams, retakes, deadlines, ECTS, internship, rooms, tuition, special status). Returns the best matching sections with their ids, such as retake-exams#retake-fee. Use this before you write any question about rules."""
    if not query.strip():
        raise ToolError("The query is empty. Give a few words, such as 'retake fee'.")
    # Limit the result count so a broad query cannot fill the model's context.
    k = min(max(int(k), 1), MAX_RESULTS)
    # Reset a warm index's usage before each query. A new index also counts its build.
    if _retriever is not None:
        _retriever.embedding_tokens = 0
    return [SectionHit(**hit) for hit in retriever().search(query.strip(), k=k)]


def get_section(section_id: str) -> SectionHit:
    """The full text of one regulation section, by the id that search_regulations returned, such as retake-exams#retake-fee."""
    wanted = section_id.strip()
    found = sections().get(wanted)
    if found is None:
        raise ToolError(f"Unknown section id '{wanted}'. Use search_regulations to find the id.")
    return found


def search_courses(query: str = "", year: int | None = None) -> list[CourseSummary]:
    """Search the course catalogue by words in the code, name, lecturer or description. An empty query lists all courses. Optionally filter on study year: 1, 2 or 3."""
    # Report invalid years explicitly so the model can correct its filter.
    if year is not None and year not in YEARS:
        raise ToolError("year must be 1, 2 or 3.")
    return [CourseSummary(**c) for c in campus.search_courses(query, year)]


def get_course(code: str) -> CourseDetail:
    """All details of one course by its code, such as ACS301. Use search_courses first if you do not know the code."""
    course = campus.get_course(code)
    # Only expose fields promised by the tool's output contract.
    return CourseDetail(**{key: course[key] for key in CourseDetail.model_fields})
