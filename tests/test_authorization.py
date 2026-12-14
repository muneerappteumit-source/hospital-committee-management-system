from types import SimpleNamespace

from fastapi.testclient import TestClient

from main import app
from db import get_db
from service import report_service
from utils.dependencies import get_current_member


client = TestClient(app)


def test_reports_require_authentication():
    response = client.get("/api/reports/member-summary/")

    assert response.status_code == 401


def test_regular_member_cannot_access_reports():
    app.dependency_overrides[get_current_member] = lambda: (
        SimpleNamespace(is_admin=False)
    )

    try:
        response = client.get("/api/reports/member-summary/")
        assert response.status_code == 403
        assert response.json()["detail"] == (
            "Administrator privileges required"
        )
    finally:
        app.dependency_overrides.clear()


def test_admin_can_access_reports(monkeypatch):
    app.dependency_overrides[get_current_member] = lambda: (
        SimpleNamespace(is_admin=True)
    )

    def override_get_db():
        yield object()

    app.dependency_overrides[get_db] = override_get_db

    monkeypatch.setattr(
        report_service,
        "get_member_summary",
        lambda db: {"total_members": 14}
    )

    try:
        response = client.get("/api/reports/member-summary/")

        assert response.status_code == 200
        assert response.json() == {"total_members": 14}
    finally:
        app.dependency_overrides.clear()
