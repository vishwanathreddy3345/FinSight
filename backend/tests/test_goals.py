import pytest
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

def test_goals_progress_and_required_contribution(client, auth_headers):
    # Goal 6 months ahead
    target_d = (date.today() + relativedelta(months=6)).isoformat()
    res = client.post("/api/v1/goals", json={
        "name": "Emergency Cushion",
        "target_amount": 300000.0,
        "current_amount": 120000.0,
        "target_date": target_d,
        "category": "Savings"
    }, headers=auth_headers)
    assert res.status_code == 201
    goal = res.json()
    assert goal["progress_percentage"] == 40.0
    assert goal["remaining_amount"] == 180000.0
    assert goal["required_monthly_contribution"] > 0.0
    assert goal["status"] in ["ON_TRACK", "BEHIND"]
    goal_id = goal["id"]

    # Update goal progress
    up_res = client.patch(f"/api/v1/goals/{goal_id}", json={
        "current_amount": 300000.0
    }, headers=auth_headers)
    assert up_res.status_code == 200
    assert up_res.json()["progress_percentage"] == 100.0
    assert up_res.json()["status"] == "COMPLETED"
    assert up_res.json()["required_monthly_contribution"] == 0.0

    # Delete goal
    del_res = client.delete(f"/api/v1/goals/{goal_id}", headers=auth_headers)
    assert del_res.status_code == 204
