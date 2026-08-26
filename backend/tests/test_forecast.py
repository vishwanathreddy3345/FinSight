import pytest
from datetime import date
from dateutil.relativedelta import relativedelta

def test_forecasting_wma_engine(client, auth_headers):
    # Seed 6 months of historical transactions
    today = date.today()
    for m in range(6):
        d = today - relativedelta(months=m)
        d_str = date(d.year, d.month, 1).isoformat()
        client.post("/api/v1/transactions", json={
            "date": d_str, "description": "Monthly Salary", "merchant": "Employer", "amount": 120000.0, "type": "INCOME", "category": "Income"
        }, headers=auth_headers)
        client.post("/api/v1/transactions", json={
            "date": d_str, "description": "Living Expenses", "merchant": "Various", "amount": 70000.0, "type": "EXPENSE", "category": "Housing"
        }, headers=auth_headers)

    # 3-Month Forecast
    res = client.get("/api/v1/forecast?horizon=3", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["horizon_months"] == 3
    assert len(data["forecast_points"]) == 3
    assert len(data["historical_points"]) == 6
    assert len(data["all_points"]) == 9
    assert data["average_projected_monthly_savings"] > 0
    assert "Weighted Moving Average" in data["methodology"]

    # 6-Month Forecast
    res6 = client.get("/api/v1/forecast?horizon=6", headers=auth_headers)
    assert res6.status_code == 200
    assert len(res6.json()["forecast_points"]) == 6
