"""Tests for authentication endpoints."""


def test_register_user(client):
    resp = client.post(
        "/auth/register",
        json={"username": "newuser", "password": "secret123"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == "newuser"
    assert "id" in data


def test_login_user(client):
    # Register first
    client.post(
        "/auth/register",
        json={"username": "loginuser", "password": "secret123"},
    )
    resp = client.post(
        "/auth/login",
        json={"username": "loginuser", "password": "secret123"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_protected_endpoint_without_token(client):
    resp = client.post("/logs", json={
        "source": "test",
        "level": "INFO",
        "message": "should fail",
    })
    # FastAPI's HTTPBearer returns 403 when header is absent
    assert resp.status_code in (401, 403)
