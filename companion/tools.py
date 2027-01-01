"""The tools of the course companion: search the slides, read one slide, search the question bank.

The MCP server (companion/mcp_server.py) offers them and uses these docstrings as the tool
descriptions that the model reads. Only search_material has its own description there.
Mistakes the model can fix raise ToolError with a helpful message.
"""

from pydantic import ValidationError

from companion.code_checks import failed_check, topic_words
from companion.contracts import Question, Slide
from companion.retrieval import LECTURES_PATH, Retriever, load_chunks

BANK_PATH = LECTURES_PATH.parent / "question_bank.jsonl"
MAX_RESULTS = 10
# Why six? The right slide is among the first six for 37 of the 38 earlier cases without an
# attack, and among the first four for 35 (docs/runs/retrieval.json).
SLIDES_PER_SEARCH = 6
# Ollama gives the model room for 4,096 tokens by default. A few slides contain a whole page of
# code (about 6,000 characters), and six of those would push our instructions out. When the text
# gets too long we drop slide six, then slide five. The first four always stay.
MIN_SLIDES_PER_SEARCH = 4
MAX_SEARCH_CHARS = 6000
# Built on the first search and then reused, because loading the vectors takes a few seconds.
_lecture_retriever: Retriever | None = None


class ToolError(Exception):
    """A mistake the model can fix, such as an unknown slide ID. The model reads the message."""


def load_slides(deck: str | None = None) -> dict[str, Slide]:
    """Return slides by citation ID. A single lecture fits the baseline's prompt."""
    # Filter by the generated deck ID so an unknown name cannot select other files.
    chunks = [chunk for chunk in load_chunks(LECTURES_PATH) if deck is None or chunk.id.split("#")[0] == deck]
    if not chunks:
        raise ToolError("No matching lecture in data/lectures. A deck name is a file name, such as agents-week-2.")
    return {chunk.id: Slide(id=chunk.id, source=f"{chunk.doc} > {chunk.heading}", text=chunk.text) for chunk in chunks}


def lecture_retriever() -> Retriever:
    """Load the shared vectors on the first search and embed only missing slides."""
    global _lecture_retriever
    if _lecture_retriever is None:
        chunks = load_chunks(LECTURES_PATH)
        if not chunks:
            raise ToolError("No slides found in data/lectures. This folder is part of the repository.")
        _lecture_retriever = Retriever(chunks, cache_path=LECTURES_PATH.parent.parent / ".lecture-embeddings.json")
    return _lecture_retriever


def search_material(query: str, k: int = SLIDES_PER_SEARCH) -> list[Slide]:
    """Search the DAI6 lectures by topic. Return slide IDs, lecture titles and slide text."""
    if not query.strip():
        raise ToolError("The query is empty. Give a topic such as 'hybrid search'.")
    # A warm index charges only the query. A cold index also counts its build.
    if _lecture_retriever is not None:
        _lecture_retriever.embedding_tokens = 0
    k = min(max(k, 1), MAX_RESULTS)
    slides = [Slide(**found) for found in lecture_retriever().search(query.strip(), k=k)]
    while len(slides) > MIN_SLIDES_PER_SEARCH and sum(len(slide.text) for slide in slides) > MAX_SEARCH_CHARS:
        slides.pop()
    return slides


def get_slide(section_id: str) -> Slide:
    """Read one DAI6 slide by its ID, such as agents-week-2#slide-25."""
    # Use the same ID as search_material so a citation can be checked offline.
    slide = load_slides().get(section_id.strip())
    if slide is None:
        raise ToolError("Unknown slide ID. Use search_material to find the slide.")
    return slide


def load_bank() -> list[Question]:
    """Read the shared bank and check every entry against the current slides."""
    # Read the deck files once per lookup so a refreshed slide cannot leave stale answers.
    slides = load_slides()
    try:
        lines = BANK_PATH.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as err:
        raise ToolError("Cannot read data/question_bank.jsonl as UTF-8.") from err

    questions = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        # Report the line to repair without echoing untrusted file contents.
        try:
            question = Question.model_validate_json(line)
        except ValidationError as err:
            raise ToolError(f"Invalid question bank entry on line {number}.") from err
        slide = slides.get(question.section_id)
        if slide is None or failed_check(question, slide):
            raise ToolError(f"Check the citation and answer on question bank line {number}.")
        questions.append(question)
    return questions


def search_questions(query: str = "", k: int = 10) -> list[Question]:
    """Find saved DAI6 candidates and slide IDs. Verify each pair before displaying it."""
    # Reuse the writer's topic vocabulary so both MCP and Model Context Protocol match.
    words = topic_words(query)
    # Prefer the question covering the most requested terms. A single shared word
    # such as "search" should not outrank a direct match for "hybrid search".
    matches = [question for question in load_bank()
               if not query.strip() or words & topic_words(f"{question.question} {question.answer}")]
    matches.sort(key=lambda question: len(words & topic_words(question.question)), reverse=True)
    return matches[:min(max(k, 1), MAX_RESULTS)]
