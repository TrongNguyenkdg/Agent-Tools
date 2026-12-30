"""Step 2b: a second call answers the question from the source text only.

The verifier never sees the expected answer written by the question writer. If its answer
does not contain the key words of the expected answer, the question is rejected.
"""

import re

from companion.generator import Draft, chat
from companion.llm import MODEL
from companion.retrieval import Chunk

VERIFY_PROMPT = """Answer the question using ONLY the source text. If the text does not contain
the answer, reply exactly NOT_IN_SOURCE. Answer in one short sentence.

SOURCE:
{text}

QUESTION: {question}"""

NOT_IN_SOURCE = "NOT_IN_SOURCE"
STOP_WORDS = {"the", "a", "an", "of", "to", "and", "or", "in", "is", "are", "be", "for", "on",
              "at", "by", "with", "that", "it", "as", "from"}


def key_words(text: str) -> set[str]:
    # Keep numbers with dots (B.105, 3.5) but not a trailing full stop.
    words = re.findall(r"[a-z0-9]+(?:\.[a-z0-9]+)*", text.lower())
    return {w for w in words if w not in STOP_WORDS}


def agrees(expected: str, answer: str, threshold: float = 0.6) -> bool:
    """Compare content words so small wording changes do not force a rejection."""
    if not answer.strip() or NOT_IN_SOURCE in answer:
        return False
    wanted = key_words(expected)
    if not wanted:
        return False
    return len(wanted & key_words(answer)) / len(wanted) >= threshold


def verify(draft: Draft, chunk: Chunk, client, model: str = MODEL) -> bool:
    # Withhold the expected answer so the verifier must derive its own from the source.
    answer = chat(client, VERIFY_PROMPT.format(text=chunk.text, question=draft.question), model)
    return agrees(draft.expected, answer)
