import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.core.database import get_session
from app.main import app


class FakeSession:
    def __init__(self, fail: bool):
        self.fail = fail

    def execute(self, _query):
        if self.fail:
            raise OperationalError("SELECT 1", {}, Exception("offline"))


@pytest.mark.parametrize("fail,expected", [(False, 200), (True, 503)])
def test_health(fail, expected):
    app.dependency_overrides[get_session] = lambda: FakeSession(fail)
    try:
        assert TestClient(app).get("/api/health").status_code == expected
    finally:
        app.dependency_overrides.clear()
