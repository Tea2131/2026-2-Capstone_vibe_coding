"""API 동작 테스트:  python -m pytest -q"""
import pytest

from app import create_app


@pytest.fixture()
def client(tmp_path):
    app = create_app({"DATABASE": str(tmp_path / "test.db"), "SEED_DEMO": False})
    return app.test_client()


def test_index_page(client):
    assert client.get("/").status_code == 200


def test_create_list_update_delete(client):
    tx = {"type": "expense", "amount": "12,000", "category": "식비", "date": "2026-12-03", "memo": "학식"}
    res = client.post("/api/transactions", json=tx)
    assert res.status_code == 201
    tx_id = res.get_json()["id"]

    items = client.get("/api/transactions?month=2026-12").get_json()["items"]
    assert len(items) == 1 and items[0]["amount"] == 12000

    res = client.put(f"/api/transactions/{tx_id}", json={**tx, "amount": 9000})
    assert res.get_json()["amount"] == 9000

    assert client.delete(f"/api/transactions/{tx_id}").status_code == 204
    assert client.get("/api/transactions?month=2026-12").get_json()["items"] == []


@pytest.mark.parametrize("bad", [
    {"type": "expense", "amount": -1, "category": "식비", "date": "2026-12-01"},
    {"type": "expense", "amount": 1000, "category": "용돈", "date": "2026-12-01"},
    {"type": "gift", "amount": 1000, "category": "식비", "date": "2026-12-01"},
    {"type": "expense", "amount": 1000, "category": "식비", "date": "12/01"},
])
def test_validation(client, bad):
    res = client.post("/api/transactions", json=bad)
    assert res.status_code == 400 and "error" in res.get_json()


def test_stats_and_budget(client):
    client.put("/api/budgets", json={"category": "전체", "amount": 100000})
    client.put("/api/budgets", json={"category": "식비", "amount": 10000})
    client.post("/api/transactions", json={"type": "income", "amount": 50000, "category": "용돈", "date": "2026-11-01"})
    client.post("/api/transactions", json={"type": "expense", "amount": 20000, "category": "식비", "date": "2026-11-05"})

    s = client.get("/api/stats?month=2026-11").get_json()
    assert s["income"] == 50000 and s["expense"] == 20000 and s["balance"] == 30000
    assert s["budget_usage"] == 20.0
    assert len(s["daily"]) == 30
    assert any("식비" in t["text"] and t["level"] == "warn" for t in s["insights"])


def test_csv_export(client):
    client.post("/api/transactions", json={"type": "expense", "amount": 3000, "category": "교통", "date": "2026-12-01"})
    res = client.get("/api/transactions/export.csv?month=2026-12")
    text = res.data.decode("utf-8-sig")
    assert text.splitlines()[0] == "날짜,구분,카테고리,금액,메모"
    assert "교통" in text
