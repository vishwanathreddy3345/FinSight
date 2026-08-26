import pytest

def test_register_user_success(client):
    response = client.post("/api/v1/auth/register", json={
        "name": "Jane Doe",
        "email": "janedoe@example.com",
        "password": "SecurePassword@123"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "janedoe@example.com"
    assert data["name"] == "Jane Doe"
    assert "id" in data

def test_register_duplicate_email(client, test_user):
    response = client.post("/api/v1/auth/register", json={
        "name": "Another User",
        "email": test_user.email,
        "password": "SecurePassword@123"
    })
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "EMAIL_ALREADY_EXISTS"

def test_login_success(client, test_user):
    response = client.post("/api/v1/auth/login", json={
        "email": test_user.email,
        "password": "Password@123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["email"] == test_user.email

def test_login_invalid_password(client, test_user):
    response = client.post("/api/v1/auth/login", json={
        "email": test_user.email,
        "password": "WrongPassword"
    })
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"

def test_get_current_user_me(client, test_user, auth_headers):
    response = client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == test_user.email
    assert data["id"] == test_user.id

def test_get_current_user_unauthorized(client):
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
