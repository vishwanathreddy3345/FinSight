import pytest
from datetime import date

def test_suggest_category(client, auth_headers):
    # Test food keyword
    res = client.post("/api/v1/transactions/suggest-category", json={
        "merchant": "Swiggy Delivery",
        "description": "Lunch order"
    }, headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["category"] == "Food"

    # Test transport keyword
    res2 = client.post("/api/v1/transactions/suggest-category", json={
        "merchant": "Uber Ride Airport",
        "description": ""
    }, headers=auth_headers)
    assert res2.status_code == 200
    assert res2.json()["category"] == "Transport"

def test_create_and_get_transaction(client, auth_headers):
    payload = {
        "date": "2026-08-15",
        "description": "Weekly organic groceries",
        "merchant": "Nature's Basket",
        "amount": 2450.50,
        "type": "EXPENSE",
        "category": "Food",
        "payment_method": "Credit Card",
        "notes": "Healthy weekend haul"
    }
    create_res = client.post("/api/v1/transactions", json=payload, headers=auth_headers)
    assert create_res.status_code == 201
    txn = create_res.json()
    assert txn["merchant"] == "Nature's Basket"
    assert txn["amount"] == 2450.50

    get_res = client.get(f"/api/v1/transactions/{txn['id']}", headers=auth_headers)
    assert get_res.status_code == 200
    assert get_res.json()["id"] == txn["id"]

def test_update_transaction(client, auth_headers):
    create_res = client.post("/api/v1/transactions", json={
        "date": "2026-08-10",
        "description": "Cafe meet",
        "merchant": "Starbucks",
        "amount": 450.00,
        "type": "EXPENSE",
        "category": "Food",
        "payment_method": "UPI"
    }, headers=auth_headers)
    txn_id = create_res.json()["id"]

    update_res = client.patch(f"/api/v1/transactions/{txn_id}", json={
        "amount": 620.00,
        "notes": "Added pastry"
    }, headers=auth_headers)
    assert update_res.status_code == 200
    assert update_res.json()["amount"] == 620.00
    assert update_res.json()["notes"] == "Added pastry"

def test_delete_transaction(client, auth_headers):
    create_res = client.post("/api/v1/transactions", json={
        "date": "2026-08-01",
        "description": "Fuel fillup",
        "merchant": "Shell",
        "amount": 1500.00,
        "type": "EXPENSE",
        "category": "Transport",
        "payment_method": "UPI"
    }, headers=auth_headers)
    txn_id = create_res.json()["id"]

    del_res = client.delete(f"/api/v1/transactions/{txn_id}", headers=auth_headers)
    assert del_res.status_code == 204

    get_res = client.get(f"/api/v1/transactions/{txn_id}", headers=auth_headers)
    assert get_res.status_code == 404

def test_transaction_user_isolation(client, auth_headers, other_auth_headers):
    # User 1 creates txn
    create_res = client.post("/api/v1/transactions", json={
        "date": "2026-08-01",
        "description": "Private salary",
        "merchant": "Tech Corp",
        "amount": 90000.00,
        "type": "INCOME",
        "category": "Income",
        "payment_method": "Net Banking"
    }, headers=auth_headers)
    txn_id = create_res.json()["id"]

    # User 2 tries to access User 1's txn
    res = client.get(f"/api/v1/transactions/{txn_id}", headers=other_auth_headers)
    assert res.status_code == 403

def test_transaction_filter_and_search(client, auth_headers):
    # Create distinct records
    client.post("/api/v1/transactions", json={
        "date": "2026-08-01", "description": "Amazon Shoes", "merchant": "Amazon", "amount": 3500.0, "type": "EXPENSE", "category": "Shopping"
    }, headers=auth_headers)
    client.post("/api/v1/transactions", json={
        "date": "2026-08-02", "description": "Flipkart TV", "merchant": "Flipkart", "amount": 25000.0, "type": "EXPENSE", "category": "Shopping"
    }, headers=auth_headers)
    client.post("/api/v1/transactions", json={
        "date": "2026-08-03", "description": "Salary Payroll", "merchant": "Employer", "amount": 80000.0, "type": "INCOME", "category": "Income"
    }, headers=auth_headers)

    # Search
    search_res = client.get("/api/v1/transactions?search=Shoes", headers=auth_headers)
    assert search_res.status_code == 200
    assert len(search_res.json()["items"]) == 1

    # Filter by type
    income_res = client.get("/api/v1/transactions?type=INCOME", headers=auth_headers)
    assert income_res.status_code == 200
    assert len(income_res.json()["items"]) >= 1
    assert all(i["type"] == "INCOME" for i in income_res.json()["items"])

def test_transaction_sort_order(client, auth_headers):
    res_desc = client.get("/api/v1/transactions?sort_by=amount&sort_order=desc", headers=auth_headers)
    assert res_desc.status_code == 200
    items = res_desc.json()["items"]
    if len(items) >= 2:
        assert items[0]["amount"] >= items[1]["amount"]

def test_transaction_validation_invalid_type(client, auth_headers):
    res = client.post("/api/v1/transactions", json={
        "date": "2026-08-01",
        "description": "Invalid",
        "merchant": "Test",
        "amount": 100.0,
        "type": "INVALID_TYPE",
        "category": "Other"
    }, headers=auth_headers)
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"
