"""Accounts: self sign-up with approval, admin user management, password rules."""

import pytest

SITE = {"name": "Test community kitchen", "zone": "Tambaram", "lat": 12.92, "lon": 80.12,
        "storage_capacity_kg": 150, "daily_demand_kg": 40}


def _login(client, email, pw):
    return client.post("/auth/login", json={"email": email, "password": pw})


def _hdr(token):
    return {"Authorization": "Bearer " + token}


def test_bootstrap_admin_exists(client):
    r = _login(client, "owner@example.org", "Owner-pass-2026")
    assert r.status_code == 200 and r.json()["user"]["role"] == "admin"


def test_public_config(client):
    j = client.get("/auth/config").json()
    assert j["allow_self_signup"] is True


def test_signup_password_rules(client):
    body = {"role": "ngo", "name": "Asha", "email": "weak@example.org", "password": "aaaaaaaaaaaa", "site": SITE}
    r = client.post("/auth/register", json=body)
    assert r.status_code == 422 and "mix of letters" in r.json()["detail"]
    body["password"] = "short1"
    assert client.post("/auth/register", json=body).status_code == 422


def test_signup_pending_then_approved(client, tokens):
    body = {"role": "ngo", "name": "Asha", "email": "Asha@Example.org", "password": "kitchen-2026-ok",
            "phone": "+91 90000 00000", "site": SITE}
    r = client.post("/auth/register", json=body)
    assert r.status_code == 201 and r.json()["status"] == "pending"
    assert client.post("/auth/register", json=body).status_code == 409  # duplicate (case-insensitive)
    r = _login(client, "asha@example.org", "kitchen-2026-ok")
    assert r.status_code == 403 and "waiting for approval" in r.json()["detail"]

    pending = client.get("/users?status=pending", headers=tokens["dispatcher"]).json()
    me = next(u for u in pending if u["email"] == "asha@example.org")
    assert me["site_name"] == "Test community kitchen"
    ngo_id = me["ngo_id"]
    assert client.get(f"/ngos/{ngo_id}", headers=tokens["dispatcher"]).json()["is_active"] is False
    # NGOs and drivers cannot review sign-ups
    assert client.post(f"/users/{me['id']}/approve", json={}, headers=tokens["ngo"]).status_code == 403
    r = client.post(f"/users/{me['id']}/approve", json={"note": "verified by phone"}, headers=tokens["dispatcher"])
    assert r.status_code == 200 and r.json()["status"] == "active"
    ngo = client.get(f"/ngos/{ngo_id}", headers=tokens["dispatcher"]).json()
    assert ngo["is_active"] and ngo["is_verified"]
    r = _login(client, "asha@example.org", "kitchen-2026-ok")
    assert r.status_code == 200 and r.json()["user"]["ngo_id"] == ngo_id


def test_donor_signup_approved_then_posts_donation(client, tokens):
    """Workflow A: donor signs up -> waits -> admin approves -> signs in -> posts surplus."""
    body = {"role": "donor", "name": "Meena", "email": "meena.kitchen@example.org",
            "password": "donor-kitchen-2026", "site": {**SITE, "name": "Test hostel kitchen"}}
    r = client.post("/auth/register", json=body)
    assert r.status_code == 201 and r.json()["status"] == "pending"
    assert _login(client, body["email"], body["password"]).status_code == 403
    uid = next(u["id"] for u in client.get("/users?status=pending", headers=tokens["admin"]).json()
               if u["email"] == body["email"])
    assert client.post(f"/users/{uid}/approve", json={}, headers=tokens["admin"]).json()["status"] == "active"
    r = _login(client, body["email"], body["password"])
    assert r.status_code == 200 and r.json()["user"]["role"] == "donor"
    tok, donor_id = _hdr(r.json()["access_token"]), r.json()["user"]["donor_id"]
    r = client.post("/donations", json={"food_category": "Cooked_Meals", "quantity_kg": 18,
                                        "prepared_hours_ago": 0.5, "ambient_temp_c": 30}, headers=tok)
    assert r.status_code == 201, r.text
    d = r.json()
    assert d["donor_id"] == donor_id and d["status"] == "OPEN" and d["predicted_shelf_life_hours"] > 0
    # the new donation is visible to the dispatcher but not editable by another donor
    assert any(x["id"] == d["id"] for x in client.get("/donations", headers=tokens["dispatcher"]).json())
    assert client.delete(f"/donations/{d['id']}", headers=tokens["donor"]).status_code in (403, 404)


def test_signup_rejected(client, tokens):
    body = {"role": "donor", "name": "Ravi", "email": "spam@example.org", "password": "donor-2026-ok",
            "site": {**SITE, "name": "Unknown caterer"}}
    assert client.post("/auth/register", json=body).status_code == 201
    uid = next(u["id"] for u in client.get("/users?status=pending", headers=tokens["dispatcher"]).json()
               if u["email"] == "spam@example.org")
    r = client.post(f"/users/{uid}/reject", json={"note": "could not verify"}, headers=tokens["dispatcher"])
    assert r.json()["status"] == "rejected"
    r = _login(client, "spam@example.org", "donor-2026-ok")
    assert r.status_code == 403 and "could not verify" in r.json()["detail"]


def test_admin_creates_driver_with_temp_password(client, tokens):
    body = {"email": "driver2@example.org", "name": "Second driver", "role": "driver", "vehicle_id": "VEH_02"}
    assert client.post("/users", json=body, headers=tokens["dispatcher"]).status_code == 403  # admin only
    r = client.post("/users", json=body, headers=tokens["admin"])
    assert r.status_code == 201
    temp = r.json()["temporary_password"]
    assert len(temp) >= 14
    login = _login(client, "driver2@example.org", temp).json()
    assert login["user"]["must_change_password"] is True
    h = _hdr(login["access_token"])
    # everything except changing the password is blocked until it is changed
    r = client.get("/shipments", headers=h)
    assert r.status_code == 403 and r.json()["detail"] == "password_change_required"
    assert client.post("/auth/change-password", json={"current_password": "wrong", "new_password": "Driver-2026-x"},
                       headers=h).status_code == 400
    r = client.post("/auth/change-password", json={"current_password": temp, "new_password": "Driver-2026-x"}, headers=h)
    assert r.status_code == 200 and r.json()["user"]["must_change_password"] is False
    assert client.get("/shipments", headers=h).status_code == 200
    assert client.get("/shipments", headers=_hdr(r.json()["access_token"])).status_code == 200
    # driver needs a real van
    bad = {**body, "email": "d3@example.org", "vehicle_id": "NOPE"}
    assert client.post("/users", json=bad, headers=tokens["admin"]).status_code == 422


def test_admin_reset_and_deactivate(client, tokens):
    uid = next(u["id"] for u in client.get("/users", headers=tokens["admin"]).json() if u["email"] == "driver2@example.org")
    temp = client.post(f"/users/{uid}/reset-password", headers=tokens["admin"]).json()["temporary_password"]
    assert _login(client, "driver2@example.org", "Driver-2026-x").status_code == 401
    assert _login(client, "driver2@example.org", temp).status_code == 200
    assert client.patch(f"/users/{uid}", json={"is_active": False}, headers=tokens["admin"]).json()["is_active"] is False
    assert _login(client, "driver2@example.org", temp).status_code == 403
    admin_id = next(u["id"] for u in client.get("/users", headers=tokens["admin"]).json() if u["email"] == "admin@demo.nourishnet.local")
    assert client.patch(f"/users/{admin_id}", json={"is_active": False}, headers=tokens["admin"]).status_code == 409


def test_login_rate_limited(client):
    codes = [_login(client, "nobody@example.org", "wrong-password-1").status_code for _ in range(11)]
    assert codes[:10] == [401] * 10 and codes[10] == 429


def test_vehicle_create_and_update(client, tokens):
    r = client.post("/vehicles", json={"id": "VEH_05", "name": "Van 05", "capacity_kg": 300}, headers=tokens["dispatcher"])
    assert r.status_code == 201
    assert client.patch("/vehicles/VEH_05", json={"is_active": False}, headers=tokens["dispatcher"]).json()["is_active"] is False
    assert client.post("/vehicles", json={"id": "VEH_06", "name": "x", "capacity_kg": 1}, headers=tokens["ngo"]).status_code == 403


def test_livez_needs_no_database(client):
    assert client.get("/livez").json() == {"status": "ok"}
