from companion.retrieval import Retriever, load_chunks
from tests.fakes import FakeClient


def make_retriever():
    return Retriever(load_chunks(), client=FakeClient())


def test_one_chunk_per_section_with_document_title():
    chunks = load_chunks()
    ids = {c.id for c in chunks}
    assert "exam-regulations#absence-from-an-exam" in ids
    assert "retake-exams#retake-fee" in ids
    fee = next(c for c in chunks if c.id == "retake-exams#retake-fee")
    assert fee.doc == "Retake exams"


def test_sparse_finds_the_retake_fee_section():
    top = make_retriever().search("retake exam fee", k=1, mode="sparse")[0]
    assert top["id"] == "retake-exams#retake-fee"


def test_hybrid_returns_k_results_with_sources():
    hits = make_retriever().search("internship duration", k=3)
    assert len(hits) == 3
    assert all(" > " in h["source"] for h in hits)


def test_hybrid_puts_the_internship_duration_section_in_the_top_results():
    ids = [h["id"] for h in make_retriever().search("how long does the internship take", k=4)]
    assert "internship#duration" in ids
