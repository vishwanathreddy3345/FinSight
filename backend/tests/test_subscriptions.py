import pytest

def test_subscriptions_crud_and_duplicate_detection(client, auth_headers):
    # Create subscription 1
    res1 = client.post("/api/v1/subscriptions", json={
        "merchant": "Netflix Premium",
        "amount": 649.0,
        "billing_cycle": "MONTHLY",
        "next_billing_date": "2026-09-01",
        "category": "Entertainment",
        "status": "ACTIVE"
    }, headers=auth_headers)
    assert res1.status_code == 201
    sub1_id = res1.json()["id"]

    # Create subscription 2 (duplicate merchant)
    res2 = client.post("/api/v1/subscriptions", json={
        "merchant": "Netflix Standard Plan",
        "amount": 499.0,
        "billing_cycle": "MONTHLY",
        "next_billing_date": "2026-09-05",
        "category": "Entertainment",
        "status": "ACTIVE"
    }, headers=auth_headers)
    assert res2.status_code == 201

    # Create subscription 3 (yearly)
    res3 = client.post("/api/v1/subscriptions", json={
        "merchant": "Amazon Prime",
        "amount": 1499.0,
        "billing_cycle": "YEARLY",
        "next_billing_date": "2026-12-15",
        "category": "Entertainment",
        "status": "ACTIVE"
    }, headers=auth_headers)
    assert res3.status_code == 201

    # Summary
    sum_res = client.get("/api/v1/subscriptions/summary", headers=auth_headers)
    assert sum_res.status_code == 200
    data = sum_res.json()
    assert data["active_count"] == 3
    # Monthly cost = 649 + 499 + (1499 / 12) = 1272.92
    assert data["total_monthly_cost"] == pytest.approx(1272.92, rel=1e-2)
    assert len(data["potential_duplicates"]) >= 1
    assert "Netflix" in data["potential_duplicates"][0]["merchant"]

    # Delete subscription
    del_res = client.delete(f"/api/v1/subscriptions/{sub1_id}", headers=auth_headers)
    assert del_res.status_code == 204
