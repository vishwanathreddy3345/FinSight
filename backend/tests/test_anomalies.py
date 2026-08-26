import pytest
from datetime import date, timedelta

def test_anomaly_detection_engine(client, auth_headers):
    # Seed normal food expenses
    today = date.today()
    for i in range(10):
        client.post("/api/v1/transactions", json={
            "date": (today - timedelta(days=i*2)).isoformat(),
            "description": f"Lunch {i}",
            "merchant": "Swiggy",
            "amount": 400.0 + (i * 20),  # 400 to 580
            "type": "EXPENSE",
            "category": "Food"
        }, headers=auth_headers)

    # Seed an extreme outlier anomaly in Food
    outlier_res = client.post("/api/v1/transactions", json={
        "date": today.isoformat(),
        "description": "Exotic Feast",
        "merchant": "Swiggy Luxury",
        "amount": 18500.0,
        "type": "EXPENSE",
        "category": "Food"
    }, headers=auth_headers)
    outlier_id = outlier_res.json()["id"]

    # Check anomalies endpoint
    anom_res = client.get("/api/v1/anomalies", headers=auth_headers)
    assert anom_res.status_code == 200
    data = anom_res.json()
    assert data["total_anomalies"] >= 1
    found = any(a["transaction_id"] == outlier_id for a in data["items"])
    assert found is True
    high_anom = [a for a in data["items"] if a["transaction_id"] == outlier_id][0]
    assert high_anom["severity"] in ["MEDIUM", "HIGH"]
    assert "Swiggy Luxury" in high_anom["reason"]
