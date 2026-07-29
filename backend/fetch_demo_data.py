"""Fetch live data from the running backend for the demo artifact."""
import httpx, json, sys

BASE = "http://localhost:8000"

# Try known test accounts, register fresh if none exist
token = None
for user, pw in [
    ("smoke_user",   "Smoke12345!"),
    ("live_user",    "Live12345!"),
    ("local_user",   "Local123!"),  # 8+ chars
    ("final_gonogo", "FinalGO123!"),
]:
    r = httpx.post(f"{BASE}/api/v1/auth/login",
        data={"username": user, "password": pw},
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    if r.status_code == 200:
        token = r.json().get("access_token")
        if token:
            break

if not token:
    httpx.post(f"{BASE}/api/v1/auth/register", json={
        "email": "artifact@jcp.com", "username": "artifact_user",
        "password": "ArtifactJCP2026!", "role": "analyst"
    })
    r = httpx.post(f"{BASE}/api/v1/auth/login",
        data={"username": "artifact_user", "password": "ArtifactJCP2026!"},
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    token = r.json()["access_token"]

h = {"Authorization": f"Bearer {token}"}

dash   = httpx.get(f"{BASE}/api/v1/dashboard/metrics", headers=h).json()
istats = httpx.get(f"{BASE}/api/v1/dashboard/investor-stats", headers=h).json()
inv    = httpx.post(f"{BASE}/api/v1/investors/discover",
           json={"criteria": {"womens_sports_focus": True}, "limit": 8},
           headers=h, timeout=30).json()
rpts   = httpx.get(f"{BASE}/api/v1/reports/", headers=h).json()

print("DASH:",   json.dumps(dash))
print("ISTATS:", json.dumps(istats))
print("INV:",    json.dumps(inv))
print("RPTS:",   json.dumps(rpts))
