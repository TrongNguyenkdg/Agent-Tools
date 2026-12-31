"""The tools of the course companion. Plain functions with typed results.

The MCP server exposes them (companion/mcp_server.py). Each docstring is what the model reads
to decide when to call a tool. Mistakes the model can fix raise ToolError with a helpful message.
"""

from pathlib import Path

from pydantic import ValidationError

from companion import campus
from companion.campus import ToolError
from companion.contracts import CourseDetail, CourseSummary, Question, SectionHit
from companion.evidence import output_error, topic_words
from companion.retrieval import LECTURES, Retriever, load_chunks

CACHE = Path(__file__).parent.parent / ".embeddings.json"
BANK = LECTURES.parent / "question_bank.jsonl"
MAX_RESULTS = 10
# Why six? The right slide was among the first six for 39 of the 40 lecture cases. With four
# slides it was 36.
SLIDES_PER_SEARCH = 6
# Ollama gives the model room for 4,096 tokens by default. A few slides contain a whole page of
# code (about 6,000 characters), and six of those would push our instructions out. When the text
# gets too long we drop slide six, then slide five. The first four always stay.
ALWAYS_RETURNED = 4
MAX_SEARCH_CHARS = 6000
YEARS = {1, 2, 3}

# Keep text lookups independent of embeddings so get_section also works offline.
_sections: dict[str, SectionHit] | None = None
_retriever: Retriever | None = None
_lecture_retriever: Retriever | None = None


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


def lecture_sections(deck: str | None = None) -> dict[str, SectionHit]:
    """Return slides by citation ID. A single lecture fits the baseline's prompt."""
    # Filter by the generated deck ID so an unknown name cannot select other files.
    chunks = [c for c in load_chunks(LECTURES) if deck is None or c.id.split("#")[0] == deck]
    if not chunks:
        raise ToolError("No matching lecture. Import the slides with scripts/import_slides.py "
                        "and check the deck name in data/lectures/sources.json.")
    return {c.id: SectionHit(id=c.id, source=f"{c.doc} > {c.heading}", text=c.text) for c in chunks}


def lecture_retriever() -> Retriever:
    """Load the shared vectors on the first search and embed only missing slides."""
    # Keep lecture vectors separate from the workshop index. Reuse them across runs.
    global _lecture_retriever
    if _lecture_retriever is None:
        chunks = load_chunks(LECTURES)
        if not chunks:
            raise ToolError("Import the slides with scripts/import_slides.py before searching.")
        _lecture_retriever = Retriever(chunks, cache_path=LECTURES.parent.parent / ".lecture-embeddings.json")
    return _lecture_retriever


def search_material(query: str, k: int = SLIDES_PER_SEARCH) -> list[SectionHit]:
    """Search the DAI6 lectures by topic. Return slide IDs, lecture titles and slide text."""
    if not query.strip():
        raise ToolError("The query is empty. Give a topic such as 'hybrid search'.")
    # A warm index charges only the query. A cold index also counts its build.
    if _lecture_retriever is not None:
        _lecture_retriever.embedding_tokens = 0
    k = min(max(k, 1), MAX_RESULTS)
    hits = [SectionHit(**hit) for hit in lecture_retriever().search(query.strip(), k=k)]
    while len(hits) > ALWAYS_RETURNED and sum(len(hit.text) for hit in hits) > MAX_SEARCH_CHARS:
        hits.pop()
    return hits


def get_slide(section_id: str) -> SectionHit:
    """Read one DAI6 slide by its ID, such as agents-week-2#slide-25."""
    # Use the same ID as search_material so a citation can be checked offline.
    slide = lecture_sections().get(section_id.strip())
    if slide is None:
        raise ToolError("Unknown slide ID. Use search_material to find the slide.")
    return slide


def bank_questions() -> list[Question]:
    """Read the shared bank and check every entry against the current slides."""
    # Read the deck files once per lookup so a refreshed slide cannot leave stale answers.
    slides = lecture_sections()
    try:
        lines = BANK.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise ToolError("Cannot read data/question_bank.jsonl as UTF-8.") from exc

    questions = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        # Report the line to repair without echoing untrusted file contents.
        try:
            item = Question.model_validate_json(line)
        except ValidationError as exc:
            raise ToolError(f"Invalid question bank entry on line {number}.") from exc
        slide = slides.get(item.section_id)
        if slide is None or output_error(item, slide, course=True):
            raise ToolError(f"Check the citation and answer on question bank line {number}.")
        questions.append(item)
    return questions


def search_questions(query: str = "", k: int = 10) -> list[Question]:
    """Find saved DAI6 candidates and slide IDs. Verify each pair before displaying it."""
    # Reuse the writer's topic vocabulary so both MCP and Model Context Protocol match.
    words = topic_words(query)
    # Prefer the question covering the most requested terms. A single shared word
    # such as "search" should not outrank a direct match for "hybrid search".
    matches = [item for item in bank_questions()
               if not query.strip() or words & topic_words(f"{item.question} {item.answer}")]
    matches.sort(key=lambda item: len(words & topic_words(item.question)), reverse=True)
    return matches[:min(max(k, 1), MAX_RESULTS)]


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
