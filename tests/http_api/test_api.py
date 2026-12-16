"""API tests (FastAPI TestClient, temporary SQLite database)."""

import pytest

from api.db import SessionLocal
from api.models import CustodyEvent, Shipment


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_login_rejects_bad_password(client):
    r = client.post("/auth/login", json={"email": "dispatch@demo.nourishnet.local", "password": "nope"})
    assert r.status_code == 401


def test_me_requires_token(client, tokens):
    assert client.get("/auth/me").status_code == 401
    assert client.get("/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401
    r = client.get("/auth/me", headers=tokens["ngo"])
    assert r.json()["role"] == "ngo" and r.json()["ngo_id"] == "REC_03"


def test_demo_accounts_public_and_generic(client):
    r = client.get("/demo-accounts".join(["/auth", ""]))
    assert r.status_code == 200
    emails = [a["email"] for a in r.json()]
    assert all(e.endswith("@demo.nourishnet.local") for e in emails)
    assert "password" not in str(r.json()).lower()


def test_scenarios_list(client):
    r = client.get("/scenarios")
    assert r.status_code == 200 and len(r.json()) == 10
    s1 = r.json()[0]
    assert s1["total_supply_kg"] == 435.0 and s1["total_demand_kg"] == 455.0


def test_run_requires_dispatcher(client, tokens):
    for role in ("donor", "ngo", "driver"):
        assert client.post("/pipeline/run", json={"scenario_id": 1}, headers=tokens[role]).status_code == 403


@pytest.fixture(scope="module")
def s1_run(client, tokens):
    r = client.post("/pipeline/run", json={"scenario_id": 1}, headers=tokens["dispatcher"])
    assert r.status_code == 201, r.text
    return r.json()


def test_run_scenario_1_reproduces_audited_csv(s1_run):
    m = s1_run["metrics"]
    assert m["shipment_safe_delivered_kg"] == pytest.approx(291.09, abs=0.01)
    assert m["jains_fairness_index"] == pytest.approx(0.9974, abs=1e-4)
    assert s1_run["runtime_seconds"] > 0
    assert len(s1_run["result"]["shipments"]) == 33
    assert all(s1_run["invariants"].values())


def test_get_run_and_latest(client, tokens, s1_run):
    r = client.get(f"/runs/{s1_run['id']}", headers=tokens["ngo"])
    assert r.status_code == 200 and r.json()["id"] == s1_run["id"]
    assert client.get("/runs/999999", headers=tokens["ngo"]).status_code == 404
    assert client.get("/runs", headers=tokens["driver"]).status_code == 200


def test_scenario_10_validation_error_is_recorded(client, tokens):
    r = client.post("/pipeline/run", json={"scenario_id": 10}, headers=tokens["dispatcher"])
    assert r.status_code == 201
    assert r.json()["status"] == "ERROR" and "Validation failure" in r.json()["error"]


def test_run_request_must_choose_one_source(client, tokens):
    r = client.post("/pipeline/run", json={"scenario_id": 1, "use_open_donations": True},
                    headers=tokens["dispatcher"])
    assert r.status_code == 422


def test_custom_scenario(client, tokens):
    body = {"custom": {
        "donors": [{"donor_id": "DON_01", "name": "Campus food court", "lat": 12.8242, "lon": 80.0458,
                    "food_category": "Cooked_Meals", "quantity_kg": 40, "preparation_time_hours_ago": 1}],
        "ngos": [{"ngo_id": "REC_07", "name": "Village relief", "lat": 12.818, "lon": 80.038,
                  "daily_demand_kg": 30, "storage_capacity_kg": 100, "vulnerability_weight": 1.5},
                 {"ngo_id": "NEW_NGO", "name": "New shelter", "lat": 12.83, "lon": 80.05,
                  "daily_demand_kg": 20, "storage_capacity_kg": 100, "vulnerability_weight": 1.8}],
        "vehicles": [{"vehicle_id": "VEH_01", "name": "Van", "capacity_kg": 250}]}}
    r = client.post("/pipeline/run", json=body, headers=tokens["dispatcher"])
    assert r.status_code == 201, r.text
    j = r.json()
    assert j["source"] == "custom"
    assert j["metrics"]["total_allocated_kg"] == pytest.approx(40.0, abs=0.05)
    labels = {n["ngo_id"]: n["label"] for n in j["result"]["ngos"]}
    assert labels["NEW_NGO"] == "New shelter"


def test_custom_scenario_schema_validation(client, tokens):
    body = {"custom": {"donors": [{"donor_id": "X", "name": "x", "lat": 200, "lon": 0,
                                   "food_category": "Cooked_Meals"}], "ngos": [], "vehicles": []}}
    assert client.post("/pipeline/run", json=body, headers=tokens["dispatcher"]).status_code == 422


# ----------------------------------------------------------------- CRUD
def test_donor_and_ngo_crud(client, tokens):
    h = tokens["dispatcher"]
    r = client.post("/donors", json={"id": "DON_T1", "name": "Test kitchen", "lat": 12.9, "lon": 80.1}, headers=h)
    assert r.status_code == 201
    assert client.post("/donors", json={"id": "DON_T1", "name": "dup", "lat": 1, "lon": 1}, headers=h).status_code == 409
    assert client.patch("/donors/DON_T1", json={"zone": "Test"}, headers=h).json()["zone"] == "Test"
    assert client.delete("/donors/DON_T1", headers=h).status_code == 204
    assert client.get("/donors/DON_T1", headers=h).json()["is_active"] is False
    assert client.post("/ngos", json={"id": "REC_T1", "name": "Test shelter", "lat": 12.9, "lon": 80.1,
                                      "vulnerability_weight": 1.7}, headers=h).status_code == 201
    # NGO users may not raise their own priority
    assert client.patch("/ngos/REC_03", json={"vulnerability_weight": 2.0}, headers=tokens["ngo"]).status_code == 403
    assert client.patch("/ngos/REC_03", json={"daily_demand_kg": 110}, headers=tokens["ngo"]).status_code == 200
    assert client.patch("/ngos/REC_01", json={"daily_demand_kg": 1}, headers=tokens["ngo"]).status_code == 403
    assert client.delete("/ngos/REC_T1", headers=h).status_code == 204
    assert client.post("/donors", json={"id": "X1", "name": "x", "lat": 1, "lon": 1},
                       headers=tokens["donor"]).status_code == 403
    ids = {v["id"] for v in client.get("/vehicles", headers=h).json()}
    assert {"VEH_01", "VEH_02", "VEH_03", "VEH_04"} <= ids


def test_donor_posts_surplus_with_prediction(client, tokens):
    r = client.post("/donations", json={"food_category": "Cooked_Meals", "quantity_kg": 25,
                                        "prepared_hours_ago": 1.0, "ambient_temp_c": 30},
                    headers=tokens["donor"])
    assert r.status_code == 201, r.text
    d = r.json()
    assert d["donor_id"] == "DON_03"
    assert d["shelf_life_source"] == "ML_PERISHABILITY_ARRHENIUS"
    assert 0 < d["predicted_shelf_life_hours"] < 24
    # donors cannot post for another site
    r = client.post("/donations", json={"donor_id": "DON_01", "food_category": "Bakery_Pastry",
                                        "quantity_kg": 5}, headers=tokens["donor"])
    assert r.status_code == 403
    mine = client.get("/donations", headers=tokens["donor"]).json()
    assert all(x["donor_id"] == "DON_03" for x in mine)
    assert client.post("/donations", json={"food_category": "Bakery_Pastry", "quantity_kg": 5},
                       headers=tokens["ngo"]).status_code == 403


# ----------------------------------------------------------------- end-to-end flow
def test_end_to_end_live_cycle(client, tokens):
    disp, drv, ngo, donor = tokens["dispatcher"], tokens["driver"], tokens["ngo"], tokens["donor"]
    run = client.post("/pipeline/run", json={"use_open_donations": True,
                                             "options": {"enforce_shift_in_insertion": True}}, headers=disp)
    assert run.status_code == 201, run.text
    run = run.json()
    assert run["source"] == "open_donations"
    assert run["options"]["enforce_shift_in_insertion"] is True
    assert run["invariants"]["driver_shift_duration_limits"] is True
    assert run["invariants"]["mass_conservation"] is True
    # all OPEN donations became ALLOCATED
    assert not client.get("/donations?status=OPEN", headers=disp).json()
    # second live run has nothing to do
    assert client.post("/pipeline/run", json={"use_open_donations": True}, headers=disp).status_code == 409

    my = client.get("/shipments", headers=drv).json()
    assert my and all(s["vehicle_id"] == "VEH_04" for s in my)
    target = next((s for s in my if s["ngo_id"] == "REC_03" and s["status"] == "PLANNED"), None)
    if target is None:  # route V04 to N03 is not guaranteed; fall back to any planned shipment
        target = next(s for s in my if s["status"] == "PLANNED")
    code = target["code"]

    detail = client.get(f"/shipments/{code}", headers=disp).json()
    qr = detail["qr_payload"]
    assert qr.startswith(f"NNSHIP:{code}:")
    assert client.get(f"/shipments/{code}", headers=drv).json()["qr_payload"] is None
    png = client.get(f"/shipments/{code}/qr.png", headers=disp)
    assert png.status_code == 200 and png.content[:4] == b"\x89PNG"

    # wrong token, wrong order, wrong driver
    assert client.post(f"/shipments/{code}/scan", json={"action": "pickup", "token": "bad"}, headers=drv).status_code == 403
    assert client.post(f"/shipments/{code}/scan", json={"action": "deliver", "qr_payload": qr}, headers=drv).status_code == 409
    other = next((s for s in client.get("/shipments", headers=disp).json()
                  if s["vehicle_id"] not in (None, "VEH_04") and s["status"] == "PLANNED"), None)
    if other:
        assert client.post(f"/shipments/{other['code']}/scan", json={"action": "pickup", "token": "x"},
                           headers=drv).status_code == 403

    r = client.post(f"/shipments/{code}/scan", json={"action": "pickup", "qr_payload": qr}, headers=drv)
    assert r.status_code == 200 and r.json()["status"] == "PICKED_UP"
    token = qr.split(":")[2]
    r = client.post(f"/shipments/{code}/scan", json={"action": "deliver", "token": token}, headers=drv)
    assert r.json()["status"] == "DELIVERED"

    ngo_id = target["ngo_id"]
    if ngo_id == "REC_03":
        r = client.post(f"/shipments/{code}/confirm", json={"accepted": True}, headers=ngo)
    else:
        assert client.post(f"/shipments/{code}/confirm", json={"accepted": True}, headers=ngo).status_code == 403
        r = client.post(f"/shipments/{code}/confirm", json={"accepted": True}, headers=disp)
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "RECEIVED"
    assert [e["event_type"] for e in body["events"]] == ["POSTED", "ALLOCATED", "PICKED_UP", "DELIVERED", "RECEIVED"]
    assert body["chain_ok"] is True
    for prev, cur in zip(body["events"], body["events"][1:]):
        assert cur["prev_hash"] == prev["hash"]
    assert body["events"][0]["prev_hash"] == "0" * 64

    v = client.get(f"/shipments/{code}/verify", headers=disp).json()
    assert v["ok"] and v["length"] == 5

    # tamper with a stored record -> verification fails at that record
    with SessionLocal() as db:
        sh = db.query(Shipment).filter(Shipment.code == code).one()
        ev = db.query(CustodyEvent).filter(CustodyEvent.shipment_id == sh.id, CustodyEvent.seq == 2).one()
        ev.details = {**ev.details, "kg": 999}
        db.commit()
    v = client.get(f"/shipments/{code}/verify", headers=disp).json()
    assert v["ok"] is False and v["first_bad_seq"] == 2

    # cannot delete a shipment with hand-offs
    assert client.delete(f"/shipments/{code}", headers=tokens["admin"]).status_code == 409


def test_role_scoped_shipment_lists(client, tokens):
    for s in client.get("/shipments", headers=tokens["ngo"]).json():
        assert s["ngo_id"] == "REC_03"
    for s in client.get("/shipments", headers=tokens["donor"]).json():
        assert s["donor_id"] == "DON_03"
