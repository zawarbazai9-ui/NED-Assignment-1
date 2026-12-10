"""Starter pytest suite for Class 5 Mini Ticket Tracker."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

STARTER_ROOT = Path(__file__).resolve().parents[1]
if str(STARTER_ROOT) not in sys.path:
    sys.path.insert(0, str(STARTER_ROOT))

from app.main import create_app


def _make_client(tmp_path: Path) -> TestClient:
    app = create_app(db_path=tmp_path / "test_tickets.db")
    return TestClient(app)


def test_health(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_and_list_ticket(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    create_resp = client.post(
        "/tickets",
        json={"title": "Finish Class 5 starter", "description": "Implement PATCH", "priority": "high"},
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["title"] == "Finish Class 5 starter"
    assert created["status"] == "open"

    list_resp = client.get("/tickets")
    assert list_resp.status_code == 200
    items = list_resp.json()
    assert len(items) == 1
    assert items[0]["id"] == created["id"]


def test_list_tickets_filters_by_priority_and_status(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    high_open = client.post("/tickets", json={"title": "High open", "priority": "high"}).json()
    high_done = client.post("/tickets", json={"title": "High done", "priority": "high"}).json()
    low_done = client.post("/tickets", json={"title": "Low done", "priority": "low"}).json()
    client.patch(f"/tickets/{high_done['id']}", json={"status": "done"})
    client.patch(f"/tickets/{low_done['id']}", json={"status": "done"})

    high_priority = client.get("/tickets", params={"priority": "high"}).json()
    completed = client.get("/tickets", params={"status": "done"}).json()
    matching_both = client.get(
        "/tickets",
        params={"priority": "high", "status": "done"},
    ).json()

    assert {ticket["id"] for ticket in high_priority} == {high_open["id"], high_done["id"]}
    assert {ticket["id"] for ticket in completed} == {high_done["id"], low_done["id"]}
    assert [ticket["id"] for ticket in matching_both] == [high_done["id"]]


def test_delete_ticket(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    created = client.post("/tickets", json={"title": "Delete me"}).json()

    resp = client.delete(f"/tickets/{created['id']}")

    assert resp.status_code == 204
    assert resp.content == b""
    assert client.get("/tickets").json() == []


def test_delete_missing_ticket_returns_404(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    resp = client.delete("/tickets/9999")

    assert resp.status_code == 404
    assert resp.json()["detail"] == "Ticket not found"


# @pytest.mark.skip(reason="Student TODO: implement PATCH /tickets/{ticket_id} and unskip this test")
# def test_update_ticket_status(tmp_path: Path) -> None:
#     client = _make_client(tmp_path)
#     created = client.post("/tickets", json={"title": "Update me"}).json()

#     resp = client.patch(f"/tickets/{created['id']}", json={"status": "done"})
#     assert resp.status_code == 200
#     assert resp.json()["status"] == "done"


# @pytest.mark.skip(reason="Student TODO: verify invalid priority returns HTTP 422 and unskip this test")
# def test_create_ticket_invalid_priority(tmp_path: Path) -> None:
#     client = _make_client(tmp_path)
#     resp = client.post("/tickets", json={"title": "Bad priority", "priority": "critical"})
#     assert resp.status_code == 422


# @pytest.mark.skip(reason="Student TODO: implement 404 handling on PATCH and unskip this test")
# def test_update_missing_ticket_returns_404(tmp_path: Path) -> None:
#     client = _make_client(tmp_path)
#     resp = client.patch("/tickets/9999", json={"status": "done"})
#     assert resp.status_code == 404
