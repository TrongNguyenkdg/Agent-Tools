"""Search over the DAI6 lecture slides.

Each slide is one chunk. We can rank slides by meaning (dense, with embeddings), by exact words
(sparse, with BM25) or by both together (hybrid, with reciprocal rank fusion). The agent and the
baseline use hybrid.
"""

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

from companion.llm import EMBED_MODEL, get_client

LECTURES_PATH = Path(__file__).parent.parent / "data" / "lectures"


@dataclass
class Chunk:
    id: str        # "agents-week-2#slide-4"
    doc: str       # the lecture title, from the first line of the file
    heading: str   # "Slide 4"
    text: str


def slug(text: str) -> str:
    """Turn "Slide 4" into "slide-4", so an ID stays the same after every run."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def load_chunks(folder: Path = LECTURES_PATH) -> list[Chunk]:
    """Read every lecture file and make one chunk per "## Slide". Each chunk keeps the lecture
    title, because a slide that only says "Example" means little without it."""
    chunks = []
    # Keep a deterministic order so equal scores resolve consistently across runs.
    for path in sorted(folder.glob("*.md")):
        markdown = path.read_text(encoding="utf-8")
        title = markdown.splitlines()[0].lstrip("# ").strip()
        for slide in re.split(r"\n(?=## )", markdown)[1:]:
            heading, _, body = slide.partition("\n")
            heading = heading.lstrip("# ").strip()
            chunks.append(Chunk(f"{path.stem}#{slug(heading)}", title, heading, body.strip()))
    return chunks


def tokenize(text: str) -> list[str]:
    """Use the same lowercase terms for BM25 queries and indexed text."""
    return re.findall(r"[a-z0-9]+", text.lower())


# These words shape a question without naming its subject. BM25 would otherwise reward
# slides that happen to repeat "what" or "does". Measured in companion/evaluate_retrieval.py.
QUESTION_WORDS = set("a an and are as at be by can define describe did do does explain for from how in is it "
                     "my of on or that the to what when where which who why with you your".split())


def abbreviations(chunks: list[Chunk]) -> dict[str, str]:
    """Collect terms the slides define themselves, such as "Model Context Protocol (MCP)"."""
    found = {}
    for chunk in chunks:
        for match in re.finditer(r"\(([A-Z]{2,6})s?\)", chunk.text):
            short = match[1]
            words = re.findall(r"[A-Za-z]+", chunk.text[:match.start()].rpartition("\n")[2])[-len(short):]
            # Matching initials separate a definition from an unrelated remark in brackets.
            if "".join(word[0] for word in words).upper() == short:
                found.setdefault(short.lower(), f"{' '.join(words)} ({short})")
    return found


class Retriever:
    def __init__(self, chunks: list[Chunk], client=None, cache_path: Path | None = None):
        self.chunks = chunks
        self.client = client or get_client()
        # Count actual embedding requests, including the first index build on a cold cache.
        self.embedding_tokens: int | None = 0
        self.cache_path = cache_path
        # Index each slide with its lecture title, so a short slide keeps its subject.
        self.texts = [f"{chunk.doc} - {chunk.heading}\n{chunk.text}" for chunk in chunks]
        self.bm25 = BM25Okapi([tokenize(text) for text in self.texts])
        self.abbreviations = abbreviations(chunks)
        self.vectors = self._normalise(self._embed(self.texts, cache=True))

    # ---- dense ---------------------------------------------------------------------------
    def _embed(self, texts: list[str], cache: bool = False) -> np.ndarray:
        # Cache only document vectors. The model name and text invalidate stale entries.
        use_cache = cache and self.cache_path is not None
        store = json.loads(self.cache_path.read_text()) if use_cache and self.cache_path.exists() else {}
        key = lambda text: hashlib.sha1(f"{EMBED_MODEL}|{text}".encode()).hexdigest()
        missing = [text for text in texts if key(text) not in store]
        # A full course can contain hundreds of slides. Bound each request so
        # the local embedding server can finish before the client timeout.
        for start in range(0, len(missing), 32):
            batch = missing[start:start + 32]
            response = self.client.embeddings.create(model=EMBED_MODEL, input=batch)
            if len(response.data) != len(batch):
                raise ValueError("The embedding provider returned an incomplete batch.")
            usage = getattr(response, "usage", None)
            count = getattr(usage, "total_tokens", None)
            if count is None or self.embedding_tokens is None:
                # Missing usage is unknown, even when the provider returns valid vectors.
                self.embedding_tokens = None
            else:
                self.embedding_tokens += count
            for text, entry in zip(batch, response.data):
                store[key(text)] = entry.embedding
        # Write only a complete index so an interrupted build cannot leave a partial cache.
        if missing and use_cache:
            self.cache_path.write_text(json.dumps(store))
        return np.array([store[key(text)] for text in texts], dtype=float)

    @staticmethod
    def _normalise(vectors: np.ndarray) -> np.ndarray:
        """Scale vectors for cosine ranking and avoid dividing by zero."""
        return vectors / np.clip(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-9, None)

    def dense(self, query: str, k: int = 5) -> list[int]:
        """Rank by vector similarity to find paraphrases of the query."""
        query_vector = self._normalise(self._embed([query]))[0]
        return list(np.argsort(-(self.vectors @ query_vector))[:k])

    # ---- sparse --------------------------------------------------------------------------
    def sparse(self, query: str, k: int = 5) -> list[int]:
        """Rank by BM25 so exact terms and rare identifiers can influence the result."""
        words = tokenize(query)
        scores = self.bm25.get_scores([word for word in words if word not in QUESTION_WORDS] or words)
        return list(np.argsort(-scores)[:k])

    # ---- hybrid: reciprocal rank fusion ---------------------------------------------------
    def hybrid(self, query: str, k: int = 5, depth: int = 20, rrf_k: int = 60) -> list[int]:
        """score(chunk) = sum over rankings of 1 / (rrf_k + rank). Ranks are fused, not scores,
        so BM25 scores and cosine similarities never need to be on the same scale."""
        # Count ranks from one so the best slide receives the largest contribution.
        fused: dict[int, float] = {}
        for ranking in (self.dense(query, depth), self.sparse(query, depth)):
            for rank, position in enumerate(ranking, start=1):
                fused[position] = fused.get(position, 0.0) + 1.0 / (rrf_k + rank)
        return sorted(fused, key=fused.get, reverse=True)[:k]

    def search(self, query: str, k: int = 4, mode: str = "hybrid") -> list[dict]:
        """Return source text and stable IDs so the writer can quote and cite each slide."""
        # A bare abbreviation gives the ranking little to work with. Use the slides' own full term.
        subject = [word for word in tokenize(query) if word not in QUESTION_WORDS]
        if len(subject) == 1:
            query = self.abbreviations.get(subject[0], query)
        positions = getattr(self, mode)(query, k)
        return [{"id": self.chunks[position].id,
                 "source": f"{self.chunks[position].doc} > {self.chunks[position].heading}",
                 "text": self.chunks[position].text} for position in positions]
