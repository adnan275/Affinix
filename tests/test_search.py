import pytest
from backend.search.bm25 import BM25Index
from backend.search.embeddings import DenseVectorEncoder, VectorIndex
from backend.search.hybrid_retriever import HybridRetriever

def test_bm25_indexing_and_search():
    index = BM25Index()
    index.index_document("doc1", "FastAPI Python backend developer microservices")
    index.index_document("doc2", "React TypeScript frontend engineer user interfaces")
    index.index_document("doc3", "Machine learning PyTorch models LLM RAG pipelines")

    results = index.search("Python backend", top_k=2)
    assert len(results) > 0
    assert results[0][0] == "doc1"

    ml_results = index.search("PyTorch LLM", top_k=2)
    assert len(ml_results) > 0
    assert ml_results[0][0] == "doc3"

def test_vector_encoder_and_similarity():
    encoder = DenseVectorEncoder(dim=64)
    v1 = encoder.encode("Machine learning AI engineer PyTorch")
    v2 = encoder.encode("Deep learning AI neural networks PyTorch")
    v3 = encoder.encode("Frontend CSS styling React design")

    index = VectorIndex(encoder)
    index.index_document("ml1", "Machine learning AI engineer PyTorch")
    index.index_document("fe1", "Frontend CSS styling React design")

    results = index.search("AI engineer PyTorch", top_k=2)
    assert len(results) == 2
    assert results[0][0] == "ml1"

def test_hybrid_retriever_rrf():
    bm25 = BM25Index()
    vector = VectorIndex()

    bm25.index_document("job1", "Senior AI LLM Engineer")
    bm25.index_document("job2", "Senior Backend Distributed Systems")
    vector.index_document("job1", "Senior AI LLM Engineer")
    vector.index_document("job2", "Senior Backend Distributed Systems")

    retriever = HybridRetriever(bm25, vector)
    results = retriever.retrieve("LLM Engineer", mode="hybrid", top_k=2)
    assert len(results) > 0
    assert results[0][0] == "job1"
