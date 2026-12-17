import pytest

from src import embeddings


class FakeVector:
    def __init__(self, values):
        self.values = values


class FakeResponse:
    def __init__(self, count):
        self.embeddings = [FakeVector([0.1, 0.2]) for _ in range(count)]


def make_chunks(count):
    return [
        {"text": f"chunk {i}", "metadata": {"source": "a.pdf", "page": 1, "chunk_index": i}}
        for i in range(count)
    ]


@pytest.fixture
def fake_api(monkeypatch):
    """Fake the Gemini call and the sleep; record batch sizes and pauses."""
    record = {"batch_sizes": [], "sleeps": []}

    def fake_embed(texts):
        record["batch_sizes"].append(len(texts))
        return FakeResponse(len(texts))

    monkeypatch.setattr(embeddings, "_embed_with_retry", fake_embed)
    monkeypatch.setattr(embeddings.time, "sleep", record["sleeps"].append)
    return record


def test_chunks_are_sent_in_batches_with_pauses_between(fake_api):
    result = embeddings.generate_embeddings(make_chunks(5), batch_size=2, pause_seconds=7)

    assert fake_api["batch_sizes"] == [2, 2, 1]
    assert fake_api["sleeps"] == [7, 7]  # between batches, not after the last one
    assert len(result) == 5


def test_output_keeps_text_metadata_and_order(fake_api):
    result = embeddings.generate_embeddings(make_chunks(3), batch_size=2, pause_seconds=0)

    assert result[2]["text"] == "chunk 2"
    assert result[2]["metadata"]["chunk_index"] == 2
    assert result[2]["embedding"] == [0.1, 0.2]


def test_no_chunks_returns_empty_without_calling_api(fake_api):
    assert embeddings.generate_embeddings([]) == []
    assert fake_api["batch_sizes"] == []


@pytest.mark.parametrize("batch_size", [0, -1])
def test_invalid_batch_size_raises(fake_api, batch_size):
    with pytest.raises(ValueError):
        embeddings.generate_embeddings(make_chunks(2), batch_size=batch_size)


def test_empty_chunk_text_raises(fake_api):
    chunks = [{"text": "   ", "metadata": {"source": "a.pdf", "page": 1, "chunk_index": 0}}]

    with pytest.raises(ValueError):
        embeddings.generate_embeddings(chunks)


def test_query_embedding_returns_the_vector(fake_api):
    assert embeddings.generate_query_embedding("what is time?") == [0.1, 0.2]


@pytest.mark.parametrize("query", ["", "   ", None])
def test_empty_query_raises(fake_api, query):
    with pytest.raises(ValueError):
        embeddings.generate_query_embedding(query)

def test_on_batch_receives_each_batch_as_it_completes(fake_api):
    received = []

    result = embeddings.generate_embeddings(
        make_chunks(5), batch_size=2, pause_seconds=0,
        on_batch=lambda batch: received.append(len(batch)),
    )

    assert received == [2, 2, 1]
    assert len(result) == 5


def test_on_batch_documents_include_embeddings(fake_api):
    received = []

    embeddings.generate_embeddings(
        make_chunks(2), batch_size=2, pause_seconds=0, on_batch=received.extend
    )

    assert received[0]["embedding"] == [0.1, 0.2]
    assert received[0]["metadata"]["chunk_index"] == 0


def test_error_in_on_batch_stops_further_embedding(fake_api):
    def broken_save(batch):
        raise RuntimeError("database down")

    with pytest.raises(RuntimeError):
        embeddings.generate_embeddings(
            make_chunks(5), batch_size=2, pause_seconds=0, on_batch=broken_save
        )

    # stopped after the first batch instead of wasting quota on the rest
    assert fake_api["batch_sizes"] == [2]