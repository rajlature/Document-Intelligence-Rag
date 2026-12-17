import pytest

from src import retriever


class FakeCollection:
    """Stands in for a ChromaDB collection."""

    def __init__(self, distances):
        self.distances = distances

    def count(self):
        return len(self.distances)

    def query(self, query_embeddings, n_results):
        d = self.distances[:n_results]
        return {
            "documents": [[f"chunk {i}" for i in range(len(d))]],
            "metadatas": [[{"source": "doc.pdf", "page": 1, "chunk_index": i}
                           for i in range(len(d))]],
            "distances": [d],
        }


@pytest.fixture
def patch_embedding(monkeypatch):
    monkeypatch.setattr(retriever, "generate_query_embedding", lambda q: [0.1, 0.2])


def use_collection(monkeypatch, distances):
    monkeypatch.setattr(retriever, "get_collection", lambda: FakeCollection(distances))


def test_keeps_only_chunks_within_threshold(monkeypatch, patch_embedding):
    use_collection(monkeypatch, [0.25, 0.35, 0.45])
    results = retriever.search_documents("question", n_results=3)
    assert [r["distance"] for r in results] == [0.25, 0.35]


def test_chunk_exactly_at_threshold_is_kept(monkeypatch, patch_embedding):
    use_collection(monkeypatch, [0.40])
    assert len(retriever.search_documents("question")) == 1


def test_returns_empty_when_nothing_is_relevant(monkeypatch, patch_embedding):
    use_collection(monkeypatch, [0.5, 0.6])
    assert retriever.search_documents("question") == []


def test_returns_empty_for_empty_collection(monkeypatch, patch_embedding):
    use_collection(monkeypatch, [])
    assert retriever.search_documents("question") == []


def test_result_contains_text_metadata_and_distance(monkeypatch, patch_embedding):
    use_collection(monkeypatch, [0.2])
    result = retriever.search_documents("question")[0]
    assert result["text"] == "chunk 0"
    assert result["metadata"]["source"] == "doc.pdf"
    assert result["distance"] == 0.2


def test_invalid_n_results_raises(patch_embedding):
    with pytest.raises(ValueError):
        retriever.search_documents("question", n_results=0)