"""The tools of the course companion: search the slides, read one slide, search the question bank.

The MCP server (companion/mcp_server.py) offers them and uses these docstrings as the tool
descriptions that the model reads. Only search_material has its own description there.
Mistakes the model can fix raise ToolError with a helpful message.
"""

from pydantic import ValidationError

from companion.code_checks import output_error, topic_words
from companion.contracts import Question, SectionHit
from companion.retrieval import LECTURES, Retriever, load_chunks

BANK = LECTURES.parent / "question_bank.jsonl"
MAX_RESULTS = 10
# Why six? The right slide is among the first six for 37 of the 38 earlier cases without an
# attack, and among the first four for 35 (docs/runs/retrieval.json).
SLIDES_PER_SEARCH = 6
# Ollama gives the model room for 4,096 tokens by default. A few slides contain a whole page of
# code (about 6,000 characters), and six of those would push our instructions out. When the text
# gets too long we drop slide six, then slide five. The first four always stay.
ALWAYS_RETURNED = 4
MAX_SEARCH_CHARS = 6000
# Built on the first search and then reused, because loading the vectors takes a few seconds.
_lecture_retriever: Retriever | None = None


class ToolError(Exception):
    """A mistake the model can fix, such as an unknown slide ID. The model reads the message."""


def lecture_sections(deck: str | None = None) -> dict[str, SectionHit]:
    """Return slides by citation ID. A single lecture fits the baseline's prompt."""
    # Filter by the generated deck ID so an unknown name cannot select other files.
    chunks = [c for c in load_chunks(LECTURES) if deck is None or c.id.split("#")[0] == deck]
    if not chunks:
        raise ToolError("No matching lecture in data/lectures. A deck name is a file name, such as agents-week-2.")
    return {c.id: SectionHit(id=c.id, source=f"{c.doc} > {c.heading}", text=c.text) for c in chunks}


def lecture_retriever() -> Retriever:
    """Load the shared vectors on the first search and embed only missing slides."""
    global _lecture_retriever
    if _lecture_retriever is None:
        chunks = load_chunks(LECTURES)
        if not chunks:
            raise ToolError("No slides found in data/lectures. This folder is part of the repository.")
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
        if slide is None or output_error(item, slide):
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
