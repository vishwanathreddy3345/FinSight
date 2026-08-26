import pytest

def test_analytics_overview_and_cashflow(client, auth_headers):
    client.post("/api/v1/transactions", json={
        "date": "2026-08-01", "description": "Salary", "merchant": "Employer", "amount": 100000.0, "type": "INCOME", "category": "Income"
    }, headers=auth_headers)
    client.post("/api/v1/transactions", json={
        "date": "2026-08-05", "description": "Rent", "merchant": "Landlord", "amount": 30000.0, "type": "EXPENSE", "category": "Housing"
    }, headers=auth_headers)
    client.post("/api/v1/transactions", json={
        "date": "2026-08-10", "description": "Groceries", "merchant": "DMart", "amount": 10000.0, "type": "EXPENSE", "category": "Food"
    }, headers=auth_headers)

    res = client.get("/api/v1/analytics/overview", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["monthly_income"]["current_value"] == 100000.0
    assert data["monthly_expenses"]["current_value"] == 40000.0
    assert data["savings_rate"]["current_value"] == 60.0
    assert data["current_balance"]["current_value"] == 60000.0

def test_analytics_cash_flow_periods(client, auth_headers):
    client.post("/api/v1/transactions", json={
        "date": "2026-08-01", "description": "Salary", "merchant": "Employer", "amount": 50000.0, "type": "INCOME", "category": "Income"
    }, headers=auth_headers)
    
    # 7d
    res7d = client.get("/api/v1/analytics/cash-flow?period=7d", headers=auth_headers)
    assert res7d.status_code == 200
    assert len(res7d.json()) == 7

    # 30d
    res30d = client.get("/api/v1/analytics/cash-flow?period=30d", headers=auth_headers)
    assert res30d.status_code == 200
    assert len(res30d.json()) == 30

    # 12m
    res12m = client.get("/api/v1/analytics/cash-flow?period=12m", headers=auth_headers)
    assert res12m.status_code == 200
    assert len(res12m.json()) == 12

def test_analytics_full_endpoint(client, auth_headers):
    res = client.get("/api/v1/analytics/full?period=monthly", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert "overview" in data
    assert "cash_flow" in data
    assert "categories" in data
    assert "top_merchants" in data
    assert "recurring_vs_discretionary" in data

def test_top_merchants_ranking(client, auth_headers):
    client.post("/api/v1/transactions", json={
        "date": "2026-08-01", "description": "Coffee", "merchant": "Starbucks", "amount": 900.0, "type": "EXPENSE", "category": "Food"
    }, headers=auth_headers)
    client.post("/api/v1/transactions", json={
        "date": "2026-08-02", "description": "Groceries", "merchant": "DMart", "amount": 8500.0, "type": "EXPENSE", "category": "Food"
    }, headers=auth_headers)

    res = client.get("/api/v1/analytics/merchants?limit=5", headers=auth_headers)
    assert res.status_code == 200
    merchants = res.json()
    assert len(merchants) >= 2
    assert merchants[0]["merchant"] == "DMart"
