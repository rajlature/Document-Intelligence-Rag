import chromadb
import pytest

from src import vector_store


@pytest.fixture(autouse=True)
def temp_database(tmp_path, monkeypatch):
    """Every test gets its own empty ChromaDB folder."""
    temp_client = chromadb.PersistentClient(path=str(tmp_path / "db"))
    monkeypatch.setattr(vector_store, "client", temp_client)


def make_item(source, page, chunk, vector):
    return {
        "text": f"text of {source} p{page} c{chunk}",
        "metadata": {"source": source, "page": page, "chunk_index": chunk},
        "embedding": vector,
    }


def test_store_returns_number_of_records_and_updates_count():
    items = [
        make_item("a.pdf", 1, 0, [0.1, 0.2, 0.3]),
        make_item("a.pdf", 1, 1, [0.3, 0.2, 0.1]),
    ]
    assert vector_store.store_embeddings(items) == 2
    assert vector_store.get_collection_count() == 2


def test_storing_nothing_returns_zero():
    assert vector_store.store_embeddings([]) == 0
    assert vector_store.get_collection_count() == 0


def test_storing_the_same_chunks_twice_does_not_duplicate():
    items = [make_item("a.pdf", 1, 0, [0.1, 0.2, 0.3])]
    vector_store.store_embeddings(items)
    vector_store.store_embeddings(items)
    assert vector_store.get_collection_count() == 1


def test_ids_follow_source_page_chunk_format():
    vector_store.store_embeddings([make_item("a.pdf", 3, 7, [0.1, 0.2, 0.3])])
    ids = vector_store.get_collection().get()["ids"]
    assert ids == ["a.pdf::page-3::chunk-7"]


def test_inconsistent_embedding_dimensions_raise():
    items = [
        make_item("a.pdf", 1, 0, [0.1, 0.2, 0.3]),
        make_item("a.pdf", 1, 1, [0.1, 0.2]),
    ]
    with pytest.raises(ValueError):
        vector_store.store_embeddings(items)


def test_list_documents_is_empty_for_empty_database():
    assert vector_store.list_documents() == {}


def test_list_documents_counts_chunks_per_source():
    vector_store.store_embeddings([
        make_item("a.pdf", 1, 0, [0.1, 0.2, 0.3]),
        make_item("a.pdf", 1, 1, [0.2, 0.1, 0.3]),
        make_item("b.pdf", 1, 0, [0.3, 0.1, 0.2]),
    ])
    assert vector_store.list_documents() == {"a.pdf": 2, "b.pdf": 1}


def test_delete_document_removes_only_that_source():
    vector_store.store_embeddings([
        make_item("a.pdf", 1, 0, [0.1, 0.2, 0.3]),
        make_item("a.pdf", 1, 1, [0.2, 0.1, 0.3]),
        make_item("b.pdf", 1, 0, [0.3, 0.1, 0.2]),
    ])

    removed = vector_store.delete_document("a.pdf")

    assert removed == 2
    assert vector_store.list_documents() == {"b.pdf": 1}


def test_deleting_an_unknown_document_removes_nothing():
    vector_store.store_embeddings([make_item("a.pdf", 1, 0, [0.1, 0.2, 0.3])])
    assert vector_store.delete_document("missing.pdf") == 0
    assert vector_store.get_collection_count() == 1