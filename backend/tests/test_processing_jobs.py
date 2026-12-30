import pytest

from app.services.processing_jobs import run_with_retries


def test_run_with_retries_succeeds_after_transient_failure():
    attempts = {"count": 0}

    def operation():
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise RuntimeError("transient")
        return "ready"

    assert run_with_retries(operation, max_attempts=3) == "ready"
    assert attempts["count"] == 3


def test_run_with_retries_stops_at_attempt_limit():
    attempts = {"count": 0}

    def operation():
        attempts["count"] += 1
        raise RuntimeError("permanent")

    with pytest.raises(RuntimeError, match="permanent"):
        run_with_retries(operation, max_attempts=2)
    assert attempts["count"] == 2
