"""Step 2a: write one practice question per regulation section.

The writer sees one section and returns a question plus the short answer it expects.
The question is not trusted yet: companion/verifier.py checks it in a separate call.
"""

import json
import re
from dataclasses import dataclass

from companion.llm import MODEL
from companion.retrieval import Chunk

GEN_PROMPT = """You write exam practice questions for a study assistant.
Use ONLY the source text below. Write one question a student can answer from this text,
and give the short correct answer, copied from the text.
Reply with JSON only: {{"question": "...", "answer": "..."}}

SOURCE ({source}):
{text}"""


@dataclass
class Draft:
    question: str
    expected: str
    chunk_id: str


def parse_json(text: str | None) -> dict | None:
    """Models often wrap JSON in prose. Take the first {...} block, or give up."""
    match = re.search(r"\{.*\}", text or "", re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def chat(client, prompt: str, model: str = MODEL) -> str:
    response = client.chat.completions.create(
        model=model, temperature=0, messages=[{"role": "user", "content": prompt}])
    return response.choices[0].message.content or ""


def generate_question(chunk: Chunk, client, model: str = MODEL) -> Draft | None:
    data = parse_json(chat(client, GEN_PROMPT.format(source=chunk.id, text=chunk.text), model))
    if not data or not data.get("question") or not data.get("answer"):
        return None
    return Draft(str(data["question"]).strip(), str(data["answer"]).strip(), chunk.id)
