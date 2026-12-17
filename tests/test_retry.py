import pytest
from google.genai import errors

from src import embeddings, generator


def make_error(error_class, code, message="boom"):
    return error_class(code, {"error": {"code": code, "message": message, "status": "TEST"}})


class FakeModels:
    """Returns or raises the queued outcomes, one per call."""

    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0

    def _respond(self):
        self.calls += 1
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    def embed_content(self, model, contents):
        return self._respond()

    def generate_content(self, model, contents):
        return self._respond()


class FakeClient:
    def __init__(self, outcomes):
        self.models = FakeModels(outcomes)


# module, helper name, max attempts, first two wait times
TARGETS = [
    pytest.param(embeddings, "_embed_with_retry", 6, [10, 20], id="embeddings"),
    pytest.param(generator, "_generate_with_retry", 5, [5, 10], id="generator"),
]


def install(monkeypatch, module, outcomes):
    fake = FakeClient(outcomes)
    monkeypatch.setattr(module, "client", fake)
    sleeps = []
    monkeypatch.setattr(module.time, "sleep", sleeps.append)
    return fake, sleeps


@pytest.mark.parametrize("module, name, max_retries, first_waits", TARGETS)
def test_success_on_first_try_does_not_wait(monkeypatch, module, name, max_retries, first_waits):
    fake, sleeps = install(monkeypatch, module, ["ok"])

    assert getattr(module, name)("input") == "ok"
    assert fake.models.calls == 1
    assert sleeps == []


@pytest.mark.parametrize("module, name, max_retries, first_waits", TARGETS)
def test_temporary_errors_are_retried_with_growing_waits(
    monkeypatch, module, name, max_retries, first_waits
):
    outcomes = [
        make_error(errors.ServerError, 503, "high demand"),
        make_error(errors.ClientError, 429, "RequestsPerMinute exceeded"),
        "ok",
    ]
    fake, sleeps = install(monkeypatch, module, outcomes)

    assert getattr(module, name)("input") == "ok"
    assert fake.models.calls == 3
    assert sleeps == first_waits


@pytest.mark.parametrize("module, name, max_retries, first_waits", TARGETS)
def test_gives_up_after_max_retries(monkeypatch, module, name, max_retries, first_waits):
    outcomes = [make_error(errors.ServerError, 503) for _ in range(max_retries)]
    fake, sleeps = install(monkeypatch, module, outcomes)

    with pytest.raises(errors.ServerError):
        getattr(module, name)("input")

    assert fake.models.calls == max_retries
    assert len(sleeps) == max_retries - 1


@pytest.mark.parametrize("module, name, max_retries, first_waits", TARGETS)
def test_daily_quota_error_is_not_retried(monkeypatch, module, name, max_retries, first_waits):
    error = make_error(errors.ClientError, 429, "Quota exceeded: RequestsPerDay limit")
    fake, sleeps = install(monkeypatch, module, [error])

    with pytest.raises(errors.ClientError):
        getattr(module, name)("input")

    assert fake.models.calls == 1
    assert sleeps == []


@pytest.mark.parametrize("module, name, max_retries, first_waits", TARGETS)
def test_client_errors_like_bad_key_are_not_retried(
    monkeypatch, module, name, max_retries, first_waits
):
    error = make_error(errors.ClientError, 400, "API key not valid")
    fake, sleeps = install(monkeypatch, module, [error])

    with pytest.raises(errors.ClientError):
        getattr(module, name)("input")

    assert fake.models.calls == 1
    assert sleeps == []