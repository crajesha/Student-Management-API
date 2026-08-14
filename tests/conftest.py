import pytest
from fastapi.testclient import TestClient

from app.database import repository
from app.main import app


@pytest.fixture()
def client():
    """A TestClient backed by a freshly-reset in-memory repository.

    Resetting before *and* after each test guarantees tests don't leak
    state into one another regardless of run order.
    """
    repository.clear()
    with TestClient(app) as test_client:
        yield test_client
    repository.clear()


@pytest.fixture()
def sample_student_payload() -> dict:
    return {
        "name": "Ada Lovelace",
        "email": "ada@example.com",
        "age": 21,
        "grade": "Sophomore",
    }
