import pytest

def test_deterministic_health_score_calculation(client, auth_headers):
    # Setup healthy financial profile
    client.post("/api/v1/transactions", json={
        "date": "2026-08-01", "description": "Salary", "merchant": "TechCorp", "amount": 150000.0, "type": "INCOME", "category": "Income"
    }, headers=auth_headers)
    client.post("/api/v1/transactions", json={
        "date": "2026-08-02", "description": "Rent", "merchant": "Landlord", "amount": 35000.0, "type": "EXPENSE", "category": "Housing"
    }, headers=auth_headers)
    client.post("/api/v1/transactions", json={
        "date": "2026-08-03", "description": "Groceries", "merchant": "DMart", "amount": 15000.0, "type": "EXPENSE", "category": "Food"
    }, headers=auth_headers)

    res = client.get("/api/v1/health-score", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert "overall_score" in data
    assert 0.0 <= data["overall_score"] <= 100.0
    assert len(data["components"]) == 5
    assert sum(c["weight"] for c in data["components"]) == pytest.approx(1.0)
    assert "disclaimer" in data
    assert "not financial advice" in data["disclaimer"]

def test_health_score_empty_profile(client, other_auth_headers):
    res = client.get("/api/v1/health-score", headers=other_auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert "overall_score" in data
    assert len(data["recommendations"]) >= 1
