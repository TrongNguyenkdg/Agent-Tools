from companion.retrieval import Retriever, load_chunks
from tests.fakes import FakeClient


def make_retriever():
    """Use deterministic vectors so ranking tests need neither Ollama nor a network."""
    return Retriever(load_chunks(), client=FakeClient())


def test_one_chunk_per_section_with_document_title():
    # Keep the document title with every section so short passages retain their subject.
    chunks = load_chunks()
    ids = {c.id for c in chunks}
    assert "exam-regulations#absence-from-an-exam" in ids
    assert "retake-exams#retake-fee" in ids
    fee = next(c for c in chunks if c.id == "retake-exams#retake-fee")
    assert fee.doc == "Retake exams"


def test_sparse_finds_the_retake_fee_section():
    # Exact terms should rank the fee rule ahead of other retake sections.
    top = make_retriever().search("retake exam fee", k=1, mode="sparse")[0]
    assert top["id"] == "retake-exams#retake-fee"


def test_hybrid_returns_k_results_with_sources():
    # Check count and provenance because the writer needs both to cite a result.
    hits = make_retriever().search("internship duration", k=3)
    assert len(hits) == 3
    assert all(" > " in h["source"] for h in hits)


def test_hybrid_puts_the_internship_duration_section_in_the_top_results():
    # A natural question should retrieve the duration rule even without its heading.
    ids = [h["id"] for h in make_retriever().search("how long does the internship take", k=4)]
    assert "internship#duration" in ids


def test_embedding_cost_includes_index_and_query_but_not_cached_vectors(tmp_path):
    from types import SimpleNamespace

    class MeteredEmbeddings:
        def create(self, model, input):
            # Synthetic usage lets the test distinguish cached documents from a new query.
            response = FakeClient.embeddings.create(model, input)
            response.usage = SimpleNamespace(total_tokens=5 * len(input))
            return response

    client = SimpleNamespace(embeddings=MeteredEmbeddings())
    chunks = load_chunks()
    cache = tmp_path / "embeddings.json"
    cold = Retriever(chunks, client=client, cache_path=cache)
    cold.search("retake fee")
    assert cold.embedding_tokens == 5 * (len(chunks) + 1)
    warm = Retriever(chunks, client=client, cache_path=cache)
    warm.search("retake fee")
    assert warm.embedding_tokens == 5


def test_large_lecture_index_uses_bounded_requests():
    from types import SimpleNamespace
    from companion.retrieval import Chunk

    # A synthetic lecture crosses the batch boundary. Count every request once.
    batches = []

    class MeteredEmbeddings:
        def create(self, model, input):
            batches.append(len(input))
            response = FakeClient.embeddings.create(model, input)
            response.usage = SimpleNamespace(total_tokens=len(input))
            return response

    slides = [Chunk(f"demo#slide-{n}", "Demo", f"Slide {n}", "Hybrid search") for n in range(1, 35)]
    index = Retriever(slides, client=SimpleNamespace(embeddings=MeteredEmbeddings()))
    assert batches == [32, 2]
    assert index.embedding_tokens == len(slides)
    assert len(index.vectors) == len(slides)


def test_slides_supply_the_full_term_for_a_bare_abbreviation():
    from companion.retrieval import Chunk, abbreviations

    chunks = [Chunk("d#1", "D", "S", "Model Context Protocol (MCP)\nAn open protocol."),
              Chunk("d#2", "D", "S", "Cache frequent predictions (REDIS)")]
    # The second bracket is a remark. Its initials do not match the words before it.
    assert abbreviations(chunks) == {"mcp": "Model Context Protocol (MCP)"}


def test_question_words_do_not_decide_the_keyword_ranking():
    from companion.retrieval import Chunk

    chunks = [Chunk("d#1", "D", "S", "What does the lecture cover and what does it skip?"),
              Chunk("d#2", "D", "S", "Drift changes the input."), Chunk("d#3", "D", "S", "Other text.")]
    index = Retriever(chunks, client=FakeClient())
    assert index.sparse("What does drift do?", 1) == [1]
    # A query made only of such words still searches instead of returning nothing useful.
    assert index.sparse("what does", 1) == [0]
