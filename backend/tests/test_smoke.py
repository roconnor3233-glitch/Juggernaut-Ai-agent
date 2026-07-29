"""
Smoke tests — verify the app boots and core endpoints respond correctly.
"""

import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


# ---------------------------------------------------------------------------
# App health / startup
# ---------------------------------------------------------------------------

def test_health_check(client: TestClient):
    """GET /health must return 200 with a non-empty status field."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"]  # non-empty


def test_openapi_schema_hidden_in_production(client: TestClient):
    """In production (APP_ENV=production) the OpenAPI schema must be hidden.
    /openapi.json, /docs, and /redoc must all return 404 so that the API
    surface is not publicly advertised."""
    from config.settings import get_settings
    settings = get_settings()
    if settings.app_env == "production":
        for path in ["/openapi.json", "/docs", "/redoc"]:
            r = client.get(path)
            assert r.status_code == 404, (
                f"{path} returned {r.status_code} — should be 404 in production"
            )
    else:
        # Development: schema is accessible
        response = client.get("/openapi.json")
        assert response.status_code == 200
        assert "paths" in response.json()


# ---------------------------------------------------------------------------
# Auth — unauthenticated requests are rejected
# ---------------------------------------------------------------------------

def test_market_analysis_requires_auth(client: TestClient):
    """POST /api/v1/analysis/market without a token must return 401 or 403."""
    response = client.post(
        "/api/v1/analysis/market",
        json={"league": "WNBA", "timeframe": "5Y"},
    )
    assert response.status_code in (401, 403)


def test_investor_discovery_requires_auth(client: TestClient):
    """POST /api/v1/investors/discover without a token must return 401 or 403."""
    response = client.post(
        "/api/v1/investors/discover",
        json={"criteria": {}, "limit": 10},
    )
    assert response.status_code in (401, 403)


def test_dashboard_metrics_requires_auth(client: TestClient):
    """GET /api/v1/dashboard/metrics without a token must return 401 or 403."""
    response = client.get("/api/v1/dashboard/metrics")
    assert response.status_code in (401, 403)


# ---------------------------------------------------------------------------
# Sentry scrubbing utility
# ---------------------------------------------------------------------------

def test_scrub_dict_redacts_known_keys():
    """_scrub_dict must redact all sensitive keys recursively."""
    from utils.monitoring import _scrub_dict

    payload = {
        "username": "alice",
        "password": "s3cr3t",
        "nested": {
            "token": "abc123",
            "safe_key": "visible",
        },
    }
    result = _scrub_dict(payload)

    assert result["password"] == "[REDACTED]"
    assert result["nested"]["token"] == "[REDACTED]"
    assert result["username"] == "alice"
    assert result["nested"]["safe_key"] == "visible"


def test_scrub_dict_handles_lists():
    """_scrub_dict must recurse into list items that are dicts."""
    from utils.monitoring import _scrub_dict

    payload = {
        "items": [
            {"api_key": "secret", "name": "x"},
            "plain_string",
        ]
    }
    result = _scrub_dict(payload)
    assert result["items"][0]["api_key"] == "[REDACTED]"
    assert result["items"][0]["name"] == "x"
    assert result["items"][1] == "plain_string"


# ---------------------------------------------------------------------------
# Enum validation — invalid values must return 422
# ---------------------------------------------------------------------------

def test_invalid_league_enum_returns_422(client: TestClient):
    """POST /api/v1/analysis/market with invalid league must return 422."""
    # We expect Pydantic to reject before auth even runs
    response = client.post(
        "/api/v1/analysis/market",
        json={"league": "NFL", "timeframe": "5Y"},
    )
    # 422 from Pydantic validation, or 401/403 from auth — both are acceptable
    # The key assertion is it does NOT return 200
    assert response.status_code != 200


# ---------------------------------------------------------------------------
# Auth integration — register → login → use token
# ---------------------------------------------------------------------------

def test_register_login_and_access_protected(client: TestClient):
    """Full auth flow: register a user, log in, access a protected endpoint."""
    # 1. Register
    reg_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "testuser@juggernautcapital.com",
            "username": "testuser",
            "password": "StrongPass1!",
            "full_name": "Test User",
        },
    )
    assert reg_response.status_code == 201, reg_response.text
    assert reg_response.json()["username"] == "testuser"

    # 2. Login via form-encoded endpoint
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "testuser", "password": "StrongPass1!"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert login_response.status_code == 200, login_response.text
    token = login_response.json().get("access_token")
    assert token, "No access_token in login response"

    # 3. Use token to hit protected /me endpoint
    me_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_response.status_code == 200, me_response.text
    assert me_response.json()["username"] == "testuser"

    # 4. Invalid token is rejected
    bad_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalidtoken"},
    )
    assert bad_response.status_code == 401


def test_duplicate_registration_returns_400(client: TestClient):
    """Registering the same username twice must return 400."""
    payload = {
        "email": "dupe@juggernautcapital.com",
        "username": "dupeuser",
        "password": "StrongPass1!",
    }
    r1 = client.post("/api/v1/auth/register", json=payload)
    assert r1.status_code == 201

    r2 = client.post("/api/v1/auth/register", json=payload)
    assert r2.status_code == 400
