import pytest

from src import generator


class FakeResponse:
    def __init__(self, text):
        self.text = text


DOCS = [{
    "text": "Time is an abstract concept.",
    "metadata": {"source": "book.pdf", "page": 5},
    "distance": 0.25,
}]


def test_empty_question_raises():
    with pytest.raises(ValueError):
        generator.generate_answer("   ", DOCS)


def test_no_documents_skips_gemini(monkeypatch):
    def fail(prompt):
        raise AssertionError("Gemini must not be called without context")

    monkeypatch.setattr(generator, "_generate_with_retry", fail)
    answer = generator.generate_answer("What is time?", [])
    assert "couldn't find" in answer


def test_prompt_contains_question_source_and_page(monkeypatch):
    captured = {}

    def fake(prompt):
        captured["prompt"] = prompt
        return FakeResponse("An answer. [Source: book.pdf, Page: 5]")

    monkeypatch.setattr(generator, "_generate_with_retry", fake)
    answer = generator.generate_answer("What is time?", DOCS)

    assert "What is time?" in captured["prompt"]
    assert "book.pdf" in captured["prompt"]
    assert "Time is an abstract concept." in captured["prompt"]
    assert answer.startswith("An answer.")


def test_empty_model_response_gets_fallback_message(monkeypatch):
    monkeypatch.setattr(generator, "_generate_with_retry", lambda p: FakeResponse(""))
    answer = generator.generate_answer("What is time?", DOCS)
    assert "no answer" in answer