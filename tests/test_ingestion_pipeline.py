import pytest

from src import ingestion_pipeline as pipeline

PAGES = [
    {"text": "a" * 1200, "metadata": {"source": "sample.pdf", "page": 1}},  # 3 chunks
    {"text": "hello world", "metadata": {"source": "sample.pdf", "page": 2}},  # 1 chunk
]


def fake_embed(chunks):
    return [{**chunk, "embedding": [0.1, 0.2]} for chunk in chunks]


@pytest.fixture
def pdf_file(tmp_path):
    path = tmp_path / "sample.pdf"
    path.write_bytes(b"%PDF-fake")  # contents don't matter: the loader is faked
    return path


@pytest.fixture
def fakes(monkeypatch):
    """Replace loader, embedder and store; record what each one received."""
    seen = {"stored": None, "store_calls": 0}

    def fake_store(documents):
        seen["stored"] = documents
        seen["store_calls"] += 1
        return len(documents)

    monkeypatch.setattr(pipeline, "load_pdf", lambda path: PAGES)
    monkeypatch.setattr(pipeline, "generate_embeddings", fake_embed)
    monkeypatch.setattr(pipeline, "store_embeddings", fake_store)
    return seen


def test_summary_counts_are_correct(pdf_file, fakes):
    result = pipeline.ingest_document(str(pdf_file))

    assert result == {
        "source": "sample.pdf",
        "pages_processed": 2,
        "chunks_created": 4,
        "embeddings_generated": 4,
        "records_stored": 4,
        "status": "Success",
    }


def test_embedded_chunks_are_what_gets_stored(pdf_file, fakes):
    pipeline.ingest_document(str(pdf_file))

    assert len(fakes["stored"]) == 4
    assert all("embedding" in item for item in fakes["stored"])
    assert fakes["stored"][0]["metadata"]["chunk_index"] == 0


def test_missing_file_raises(tmp_path, fakes):
    with pytest.raises(FileNotFoundError):
        pipeline.ingest_document(str(tmp_path / "nope.pdf"))


def test_non_pdf_is_rejected(tmp_path, fakes):
    notes = tmp_path / "notes.txt"
    notes.write_text("hello")

    with pytest.raises(ValueError, match="PDF"):
        pipeline.ingest_document(str(notes))


def test_uppercase_pdf_extension_is_accepted(tmp_path, fakes):
    path = tmp_path / "SAMPLE.PDF"
    path.write_bytes(b"%PDF-fake")

    assert pipeline.ingest_document(str(path))["status"] == "Success"


def test_pdf_without_text_raises_and_stores_nothing(pdf_file, monkeypatch, fakes):
    monkeypatch.setattr(pipeline, "load_pdf", lambda path: [])

    with pytest.raises(ValueError, match="No extractable text"):
        pipeline.ingest_document(str(pdf_file))

    assert fakes["store_calls"] == 0


def test_embedding_failure_stores_nothing(pdf_file, monkeypatch, fakes):
    def failing_embed(chunks):
        raise RuntimeError("quota exhausted")

    monkeypatch.setattr(pipeline, "generate_embeddings", failing_embed)

    with pytest.raises(RuntimeError):
        pipeline.ingest_document(str(pdf_file))

    assert fakes["store_calls"] == 0