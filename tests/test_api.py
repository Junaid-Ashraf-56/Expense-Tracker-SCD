"""Integration tests for the FastAPI endpoints."""

from fastapi.testclient import TestClient

from api.index import app

client = TestClient(app)


def test_root_serves_html():
    res = client.get("/")
    assert res.status_code == 200
    assert "Simple Expense Tracker" in res.text


def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_create_list_and_delete_expense():
    create_res = client.post(
        "/api/expenses",
        json={"title": "Test Coffee", "amount": 5.5, "category": "Food"},
    )
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["title"] == "Test Coffee"

    list_res = client.get("/api/expenses?category=Food")
    assert list_res.status_code == 200
    assert any(e["id"] == created["id"] for e in list_res.json()["expenses"])

    del_res = client.delete(f"/api/expenses/{created['id']}")
    assert del_res.status_code == 200


def test_create_expense_invalid_returns_400():
    res = client.post(
        "/api/expenses",
        json={"title": "", "amount": -5, "category": "Food"},
    )
    assert res.status_code == 400


def test_update_budget():
    res = client.put("/api/budget", json={"budget_limit": 1000})
    assert res.status_code == 200
    assert res.json()["budget_limit"] == 1000.0
