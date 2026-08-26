import pytest

def test_investments_valuation_and_allocation(client, auth_headers):
    # Holding 1: Stock
    res1 = client.post("/api/v1/investments", json={
        "asset_name": "Infosys Ltd",
        "symbol": "INFY",
        "asset_type": "STOCK",
        "quantity": 50.0,
        "average_buy_price": 1500.0,
        "current_price": 1800.0
    }, headers=auth_headers)
    assert res1.status_code == 201
    h1 = res1.json()
    assert h1["invested_value"] == 75000.0
    assert h1["current_value"] == 90000.0
    assert h1["profit_loss"] == 15000.0
    assert h1["return_percentage"] == 20.0

    # Holding 2: ETF
    res2 = client.post("/api/v1/investments", json={
        "asset_name": "Nifty 50 ETF",
        "symbol": "NIFTYBEES",
        "asset_type": "ETF",
        "quantity": 200.0,
        "average_buy_price": 250.0,
        "current_price": 270.0
    }, headers=auth_headers)
    assert res2.status_code == 201

    # Portfolio Summary
    port_res = client.get("/api/v1/investments", headers=auth_headers)
    assert port_res.status_code == 200
    p = port_res.json()
    assert p["holdings_count"] == 2
    assert p["total_invested_value"] == 75000.0 + 50000.0
    assert p["total_current_value"] == 90000.0 + 54000.0
    assert p["total_profit_loss"] == 19000.0
    assert len(p["asset_allocation"]) == 2
    assert "disclaimer" in p
