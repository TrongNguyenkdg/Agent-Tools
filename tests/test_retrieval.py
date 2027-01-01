from companion.retrieval import Retriever, load_chunks
from tests.fakes import FakeClient


def make_retriever():
    """Use deterministic vectors so ranking tests need neither Ollama nor a network."""
    return Retriever(load_chunks(), client=FakeClient())


def test_one_chunk_per_slide_with_the_lecture_title():
    # Keep the lecture title with every slide so a short slide retains its subject.
    chunks = {chunk.id: chunk for chunk in load_chunks()}
    slide = chunks["agents-week-2#slide-4"]
    assert slide.heading == "Slide 4"
    assert slide.doc == chunks["agents-week-2#slide-26"].doc != chunks["mlops#slide-64"].doc


def test_sparse_finds_the_slide_with_the_exact_terms():
    # Exact terms should rank the DVC slide ahead of the other MLOps slides.
    top = make_retriever().search("lightweight pointers in Git", k=1, mode="sparse")[0]
    assert top["id"] == "mlops#slide-27"


def test_hybrid_returns_k_results_with_sources():
    # Check count and provenance because the writer needs both to cite a result.
    slides = make_retriever().search("cold start problem", k=3)
    assert len(slides) == 3
    assert all(" > " in slide["source"] for slide in slides)


def test_hybrid_finds_the_slide_for_a_natural_question():
    # A full question should still retrieve the slide behind it.
    ids = [slide["id"] for slide in make_retriever().search("what does reciprocal rank fusion combine", k=6)]
    assert "agents-week-2#slide-26" in ids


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
    cold.search("hybrid search")
    assert cold.embedding_tokens == 5 * (len(chunks) + 1)
    warm = Retriever(chunks, client=client, cache_path=cache)
    warm.search("hybrid search")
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

    chunks = [Chunk(f"demo#slide-{number}", "Demo", f"Slide {number}", "Hybrid search") for number in range(1, 35)]
    retriever = Retriever(chunks, client=SimpleNamespace(embeddings=MeteredEmbeddings()))
    assert batches == [32, 2]
    assert retriever.embedding_tokens == len(chunks)
    assert len(retriever.vectors) == len(chunks)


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
    retriever = Retriever(chunks, client=FakeClient())
    assert retriever.sparse("What does drift do?", 1) == [1]
    # A query made only of such words still searches instead of returning nothing useful.
    assert retriever.sparse("what does", 1) == [0]
