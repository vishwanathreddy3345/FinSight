import pytest

def test_copilot_natural_language_queries(client, auth_headers):
    # Seed background data
    client.post("/api/v1/transactions", json={
        "date": "2026-08-01", "description": "Salary Paycheck", "merchant": "Tech Global", "amount": 150000.0, "type": "INCOME", "category": "Income"
    }, headers=auth_headers)
    client.post("/api/v1/transactions", json={
        "date": "2026-08-05", "description": "Shopping Spree", "merchant": "Zara Apparels", "amount": 18000.0, "type": "EXPENSE", "category": "Shopping"
    }, headers=auth_headers)
    client.post("/api/v1/subscriptions", json={
        "merchant": "Netflix Premium", "amount": 649.0, "billing_cycle": "MONTHLY", "next_billing_date": "2026-09-01", "category": "Entertainment"
    }, headers=auth_headers)

    # 1. Monthly spending query
    res1 = client.get("/api/v1/copilot/query?q=How much did I spend this month?", headers=auth_headers)
    assert res1.status_code == 200
    d1 = res1.json()
    assert d1["intent"] == "MONTHLY_SPENDING"
    assert "18,000" in d1["answer"]
    assert len(d1["direct_metrics"]) >= 1

    # 2. Subscriptions query
    res2 = client.post("/api/v1/copilot/query", json={"query": "Which subscriptions cost me the most?"}, headers=auth_headers)
    assert res2.status_code == 200
    d2 = res2.json()
    assert d2["intent"] == "SUBSCRIPTIONS"
    assert "active subscription" in d2["answer"]

    # 3. Health score query
    res3 = client.get("/api/v1/copilot/query?q=What is my current financial health score?", headers=auth_headers)
    assert res3.status_code == 200
    d3 = res3.json()
    assert d3["intent"] == "HEALTH_SCORE"
    assert "/ 100" in d3["answer"]

    # 4. Fallback / general query
    res4 = client.get("/api/v1/copilot/query?q=Hello tell me about my finances", headers=auth_headers)
    assert res4.status_code == 200
    d4 = res4.json()
    assert d4["intent"] == "GENERAL_OVERVIEW"
    assert len(d4["suggested_followups"]) > 0
