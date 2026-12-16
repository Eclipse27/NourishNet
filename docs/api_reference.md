# API reference

Base URL: `http://localhost:8000` (local). Interactive OpenAPI docs: `/docs`, schema
`/openapi.json`. All endpoints except `/health`, `/auth/login` and
`/auth/demo-accounts` need `Authorization: Bearer <JWT>`. `admin` passes every role check.

## Auth

| Method | Path | Roles | Notes |
|---|---|---|---|
| POST | `/auth/login` | public | `{email, password}` -> `{access_token, user}`; JWT HS256, claims `sub, role, donor_id, ngo_id, vehicle_id, exp` |
| GET | `/auth/me` | any | current user |
| GET | `/auth/demo-accounts` | public | seeded demo accounts (no passwords) |

## Pipeline

| Method | Path | Roles | Notes |
|---|---|---|---|
| GET | `/scenarios` | public | the 10 Phase D scenarios with supply/demand totals |
| POST | `/pipeline/run` | dispatcher | exactly one of `scenario_id` (1-10), `custom` {donors, ngos, vehicles}, `use_open_donations: true`; optional `options.enforce_min_drop`, `options.enforce_shift_in_insertion`. Returns 201 with the run. Contract validation failures (e.g. scenario 10) are stored with `status: "ERROR"` and `error`. 409 if there are no open donations. |
| GET | `/runs?limit=20` | any | run summaries, newest first |
| GET | `/runs/latest` | any | latest non-error run with full `result` (404 if none) |
| GET | `/runs/{id}` | any | one run with full `result` |

`result` is the output of `src/pipeline/serialization.py`: `metrics`, `invariants`,
`lots`, `ngos`, `vehicles`, `allocations`, `rejections`, `shipments` (status
`SAFE|EXPIRED|HELD_BACK`, `margin_min`, `spare_after_buffer_min`), `routes` (stops
with `arrival_min`, `load_on_departure_kg`, actions). `runtime_seconds` is measured
server-side around the pipeline call.

Custom scenario example:

```json
{"custom": {
  "donors": [{"donor_id": "DON_01", "name": "Campus food court", "lat": 12.8242, "lon": 80.0458,
              "food_category": "Cooked_Meals", "quantity_kg": 40, "preparation_time_hours_ago": 1}],
  "ngos": [{"ngo_id": "REC_07", "name": "Village relief", "lat": 12.818, "lon": 80.038,
            "daily_demand_kg": 30, "storage_capacity_kg": 100, "vulnerability_weight": 1.5}],
  "vehicles": [{"vehicle_id": "VEH_01", "name": "Van", "capacity_kg": 250}]},
 "options": {"enforce_shift_in_insertion": true}}
```

Field rules mirror `src/pipeline/contracts.py` (lat/lon bounds, non-negative kg,
`vulnerability_weight >= 1`, positive capacities, `food_category` one of
`Cooked_Meals, Dairy_Paneer, Bakery_Pastry, Fresh_Produce, Packaged_Pantry`).

## Sites and fleet

| Method | Path | Roles |
|---|---|---|
| GET | `/donors`, `/donors/{id}` | any |
| POST | `/donors` | dispatcher |
| PATCH | `/donors/{id}` | dispatcher, or the donor for its own site |
| DELETE | `/donors/{id}` | dispatcher (soft delete: inactive) |
| GET | `/ngos`, `/ngos/{id}` | any |
| POST | `/ngos` | dispatcher |
| PATCH | `/ngos/{id}` | dispatcher, or the NGO for itself (not `vulnerability_weight` / `is_verified`) |
| DELETE | `/ngos/{id}` | dispatcher (soft delete) |
| GET | `/vehicles` | any |

## Donations

| Method | Path | Roles | Notes |
|---|---|---|---|
| GET | `/donations?status=&donor_id=` | any | donors only see their own |
| POST | `/donations` | donor, dispatcher | runs Stage 1 shelf-life model; donors post for their own site only |
| GET | `/donations/{id}` | any (donor: own) | |
| PATCH | `/donations/{id}` | donor (own), dispatcher | only while OPEN |
| DELETE | `/donations/{id}` | donor (own), dispatcher | cancels an OPEN donation |

## Shipments and custody

| Method | Path | Roles | Notes |
|---|---|---|---|
| GET | `/shipments?run_id=&status=` | any | default latest run; scoped to own van / NGO / donor site |
| GET | `/shipments/{code}` | visible to role | includes `events`, `chain_ok`, `chain_message`; `qr_payload` only for dispatcher and the donor site |
| PATCH | `/shipments/{code}` | dispatcher | reassign van or status while PLANNED/HELD_BACK |
| DELETE | `/shipments/{code}` | admin | refused once any hand-off is recorded |
| GET | `/shipments/{code}/qr.png` | dispatcher, donor (own) | PNG of `NNSHIP:<code>:<token>` |
| POST | `/shipments/{code}/scan` | driver (own van), dispatcher | `{action: pickup|deliver, qr_payload | token}`; enforces PLANNED -> PICKED_UP -> DELIVERED |
| POST | `/shipments/{code}/confirm` | ngo (own), dispatcher | `{accepted, received_kg?, note?, qr_payload?|token?}`; DELIVERED -> RECEIVED/REJECTED |
| GET | `/shipments/{code}/custody` | visible to role | ordered records |
| POST | `/shipments/{code}/custody` | dispatcher | append a `REJECTED` annotation |
| GET | `/shipments/{code}/verify` | visible to role | `{ok, first_bad_seq, message, length}` |

### Custody hash

`hash = sha256(json.dumps(normalize({shipment_code, seq, event_type, actor, timestamp,
details, prev_hash}), sort_keys=True, separators=(",", ":"), ensure_ascii=False))`
where `normalize` turns integral floats into ints and rounds other floats to 6
decimals. The first record's `prev_hash` is 64 zeros. Implemented in
`api/custody.py` and, identically, in `lib/custody.ts` (browser re-verification).

## Errors

FastAPI JSON `{detail}`: 401 missing/invalid token, 403 role or ownership, 404 not
found or not visible, 409 state conflict, 422 validation.
