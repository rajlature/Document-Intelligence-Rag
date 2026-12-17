import pytest

from src.text_chunker import chunk_documents, chunk_text


def test_empty_and_whitespace_text_give_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   \n  ") == []
    assert chunk_text(None) == []


def test_short_text_is_one_stripped_chunk():
    assert chunk_text("  hello world  ") == ["hello world"]


def test_default_chunk_layout():
    text = "abcdefghij" * 120  # 1200 characters, size 500, overlap 100
    chunks = chunk_text(text)

    assert len(chunks) == 3
    assert chunks[0] == text[0:500]
    assert chunks[1] == text[400:900]
    assert chunks[2] == text[800:1200]


def test_consecutive_chunks_share_the_overlap():
    chunks = chunk_text("abcdefghij" * 120)
    assert chunks[0][-100:] == chunks[1][:100]


def test_custom_chunk_size_and_overlap():
    assert chunk_text("abcdefghi", chunk_size=4, overlap=1) == ["abcd", "defg", "ghi"]


def test_zero_overlap():
    assert chunk_text("abcdefgh", chunk_size=4, overlap=0) == ["abcd", "efgh"]


def test_whitespace_only_chunks_are_skipped():
    text = "a" * 10 + " " * 600
    assert chunk_text(text) == ["a" * 10]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"chunk_size": 0},
        {"chunk_size": -5},
        {"overlap": -1},
        {"chunk_size": 100, "overlap": 100},
        {"chunk_size": 100, "overlap": 150},
    ],
)
def test_invalid_settings_raise(kwargs):
    with pytest.raises(ValueError):
        chunk_text("some text", **kwargs)


@pytest.mark.xfail(
    reason="Known issue: a tail shorter than the overlap becomes a redundant extra chunk"
)
def test_text_exactly_chunk_size_is_one_chunk():
    assert len(chunk_text("a" * 500)) == 1


def test_chunk_documents_keeps_metadata_and_adds_chunk_index():
    docs = [{"text": "a" * 1200, "metadata": {"source": "a.pdf", "page": 1}}]
    result = chunk_documents(docs)

    assert [c["metadata"]["chunk_index"] for c in result] == [0, 1, 2]
    assert all(c["metadata"]["source"] == "a.pdf" for c in result)
    assert all(c["metadata"]["page"] == 1 for c in result)


def test_chunk_index_restarts_for_each_page():
    docs = [
        {"text": "a" * 1200, "metadata": {"source": "a.pdf", "page": 1}},
        {"text": "hello", "metadata": {"source": "a.pdf", "page": 2}},
    ]
    result = chunk_documents(docs)

    page_2 = [c for c in result if c["metadata"]["page"] == 2]
    assert len(page_2) == 1
    assert page_2[0]["metadata"]["chunk_index"] == 0


def test_chunk_documents_does_not_modify_its_input():
    docs = [{"text": "hello", "metadata": {"source": "a.pdf", "page": 1}}]
    chunk_documents(docs)
    assert "chunk_index" not in docs[0]["metadata"]


def test_chunk_documents_handles_empty_input():
    assert chunk_documents([]) == []
    assert chunk_documents([{"text": "  ", "metadata": {"source": "a.pdf", "page": 1}}]) == []