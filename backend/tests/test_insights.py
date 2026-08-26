import pytest
from datetime import date
from dateutil.relativedelta import relativedelta

def test_insights_generation(client, auth_headers):
    today = date.today()
    # Prior month
    p_m = date(today.year, today.month, 1) - relativedelta(months=1)
    # Current month
    c_m = date(today.year, today.month, 1)

    # Food was 5,000 last month, 15,000 this month (200% spike)
    client.post("/api/v1/transactions", json={
        "date": p_m.isoformat(), "description": "Prior Food", "merchant": "Swiggy", "amount": 5000.0, "type": "EXPENSE", "category": "Food"
    }, headers=auth_headers)
    client.post("/api/v1/transactions", json={
        "date": c_m.isoformat(), "description": "Current Food", "merchant": "Swiggy", "amount": 15000.0, "type": "EXPENSE", "category": "Food"
    }, headers=auth_headers)
    # Income
    client.post("/api/v1/transactions", json={
        "date": c_m.isoformat(), "description": "Income", "merchant": "Employer", "amount": 100000.0, "type": "INCOME", "category": "Income"
    }, headers=auth_headers)

    res = client.get("/api/v1/insights", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total_count"] >= 1
    assert any(i["type"] == "CATEGORY_SPIKE" for i in data["insights"])
    
    # Mark read
    first_id = data["insights"][0]["id"]
    read_res = client.patch(f"/api/v1/insights/{first_id}/read", headers=auth_headers)
    assert read_res.status_code == 200
    assert read_res.json()["is_read"] is True
