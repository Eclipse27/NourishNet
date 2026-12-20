# Architecture

Checked against `main` = `88b56bc` on 2026-12-20. More diagrams: `docs/architecture.md`,
`docs/er_diagram.md`, `docs/sequence_diagrams.md`, `docs/use_cases.md`,
`docs/api_reference.md`.

## 1. System overview

```
 Browser (desktop console, phone screens)
   |  HTTPS, httpOnly cookie nn_token
   v
 Next.js 14 app on Vercel  (app/, components/, lib/, middleware.ts)
   |  - public research pages render bundled JSON from lib/generated/ (no API needed)
   |  - middleware.ts guards /app, /m, /account by role (verifies the JWT with jose)
   |  - route handlers app/api/auth/* (login, logout, register, change-password, config,
   |    demo-accounts, recorded) and app/api/nn/[...path] (proxy: adds Bearer token)
   v  server-to-server HTTPS (NOURISHNET_API_URL)
 FastAPI on Render, Docker  (api/)
   |  - routers: auth, users, sites (donors, ngos, vehicles), donations, pipeline, shipments
   |  - services/pipeline_service.py calls the research pipeline in-process
   |  - custody.py: SHA-256 hash chain
   v  SQLAlchemy 2 + psycopg 3
 PostgreSQL 16 on Neon (SQLite file in local dev/tests)

 Research pipeline (src/), imported by the API and by scripts/
   Stage 1 prediction -> Stage 2 PAPS 2.0 -> Stage 3 PA-VRP -> Stage 4 verification
   reads models/*.joblib, data/processed/*.csv, results/phase_c/matrices/*.csv
```

The browser also calls two public endpoints directly: the API `/livez` (wake-up ping,
`NEXT_PUBLIC_API_PUBLIC_URL`, see `lib/useServerStatus.tsx`) and the public OSRM demo
server for drawn road geometry (`NEXT_PUBLIC_OSRM_URL`, optional). Map tiles come from
`tile.openstreetmap.org`.

## 2. Technology stack (versions from the lockfile / verified venv)

| Layer | Technology |
|---|---|
| Web | Next.js 14.2.35 (app router, `output: "standalone"`), React 18.3.1, TypeScript 5.9.3, Tailwind CSS 3.4.19, Leaflet 1.9.4 + react-leaflet 4.2.1, `jose` 5.9.6 (JWT verify), `qrcode` 1.5.4, `jsqr` 1.4.0 (camera QR decode), lucide-react |
| E2E tests | Playwright 1.63.0 (`@playwright/test`), Chromium |
| API | Python 3.13 (Docker image `python:3.13-slim`), FastAPI 0.168.1, Starlette 1.10.0, Pydantic 2.14.4, Uvicorn 0.58.0, SQLAlchemy 2.1.10, Alembic 1.20.1, psycopg 3.3.10 (binary), PyJWT 2.15.1, qrcode 8.3.1 + Pillow 13.0.0 |
| Research | numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, **scikit-learn 1.9.1 (pinned: pickled models fail on 1.10)**, joblib 1.6.0, networkx 3.7, matplotlib, seaborn; optional xgboost + ortools (`requirements-research.txt`) |
| Database | PostgreSQL 16 (Neon in production, `postgres:16-alpine` in docker compose and CI), SQLite for dev/tests |
| Hosting | Vercel Hobby (web), Render free web service, Docker, Singapore (API), Neon free (DB) |
| CI | GitHub Actions: `.github/workflows/ci.yml` (4 jobs), `.github/workflows/keep-awake.yml` (schedule) |

## 3. Directory structure

```
.
├── AGENTS.md                  instructions for coding agents (start here)
├── README.md
├── app/                       Next.js app router
│   ├── (showcase)/            public research site: page.tsx (home), system, models,
│   │                          allocation, routing, results, data, limitations, paper
│   ├── signin/ signup/ privacy/ account/
│   ├── app/                   dispatcher/admin console: page.tsx (overview + Run pipeline),
│   │                          donations, allocation, routes, partners, trace, alerts, fleet, users
│   ├── m/                     phone screens: donor, ngo, driver
│   └── api/                   route handlers: auth/{login,logout,register,change-password,
│                              config,demo-accounts,recorded}, nn/[...path] (API proxy), status
├── components/                AppShell, MobileHeader, AuthFrame, SiteMap(+Inner), LocationPickerInner,
│                              Qr, QrScanner, RouteTimeline, RunProvider, ShipmentClock, ui.tsx, ...
├── lib/                       session.ts (roles, JWT verify, homeFor, canAccess), serverSession.ts,
│                              client.ts, custody.ts (browser chain verify), recorded.ts, data.ts,
│                              paps.ts (in-browser PAPS explorer), runStats.ts, types.ts,
│                              useServerStatus.tsx, generated/*.json (exported research data)
├── middleware.ts              role guard for /app, /m, /account; forces password change
├── styles/globals.css         design tokens
├── public/branding/           logo files (keep)
├── api/                       FastAPI service
│   ├── main.py                app, lifespan (create/seed), CORS, /livez, /health, prod checks
│   ├── config.py              settings from environment variables
│   ├── db.py                  engine/session; postgres URL -> postgresql+psycopg
│   ├── models.py              ORM models (section 6)
│   ├── schemas.py             Pydantic request/response models
│   ├── security.py            PBKDF2, password rules, JWT, get_current_user, require_roles
│   ├── ratelimit.py           in-memory sliding-window limiter
│   ├── custody.py             canonical JSON, append_event, verify_chain
│   ├── seed.py                bootstrap admin, 17-site network, vans, optional demo accounts
│   ├── routers/               auth.py users.py sites.py donations.py pipeline.py shipments.py
│   ├── services/pipeline_service.py   runs the pipeline, writes runs/shipments/custody
│   ├── alembic/ + alembic.ini migrations (2 revisions)
│   └── requirements.txt
├── src/                       research pipeline (Python package)
│   ├── allocation/            PAPS 2.0 engine, baselines (FCFS, HPF, proportional), constraints, metrics
│   ├── routing/               PA-VRP engine, NN + Clarke-Wright baselines, OSRM matrices, perishability
│   ├── pipeline/              orchestrator, prediction_service, scenarios (S1-S10), contracts,
│   │                          serialization, display (generic labels), baselines
│   ├── models/{surplus,demand,perishability}/train_*.py   model training (needs xgboost)
│   ├── data/ features/        dataset download/cleaning, feature engineering
├── scripts/                   experiment runners, audits, export_frontend_data.py,
│                              verify_audit_reproduces.py, run_*_v2 experiments
├── tests/                     pytest: research tests + tests/http_api (API, accounts)
├── e2e/e2e.spec.ts            Playwright tests; playwright.config.ts starts API + web
├── data/ models/ results/ paper/ notebooks/ experiments/ archive/   FROZEN research artifacts
├── docs/                      all documentation (handover/ = this migration package)
├── Dockerfile.api Dockerfile.web docker-compose.yml
├── render.yaml railway.json vercel.json .vercelignore
├── requirements.txt requirements-research.txt pytest.ini package.json package-lock.json
└── .env.example
```

## 4. Module relationships

* `api/services/pipeline_service.py` builds an `OperationalScenario` from the database
  (open donations, active NGOs, vans) or from `src/pipeline/scenarios.py`, wraps the OSRM
  matrices in a `SiteAwareDistanceManager` (haversine fallback for new sites), calls
  `src/pipeline/orchestrator.NourishNetIntegratedPipeline.run(...)`, serializes with
  `src/pipeline/serialization.py`, stores a `PipelineRun`, one `Shipment` per planned
  pickup/drop (with a random QR token), and two custody events per shipment (POSTED,
  ALLOCATED).
* `orchestrator` -> `prediction_service` (Stage 1, loads `models/perishability/*.joblib`)
  -> `src/allocation/engine.py` (PAPS 2.0) -> `src/routing/engine.py` (PA-VRP) ->
  invariant checks -> metrics (shipment-level and plan-level safe kg).
* `scripts/export_frontend_data.py` -> reads audited CSVs, re-runs S1-S9, aborts if they
  differ from the audit, writes `lib/generated/*.json` (sites, phase_c, phase_d, models,
  paps, v2, recorded_runs, meta). The website imports these JSON files.
* `lib/custody.ts` reimplements `api/custody.py` verification in the browser (WebCrypto).
* `lib/session.ts` and `api/security.py` share the JWT claim format: `sub, role,
  donor_id, ngo_id, vehicle_id, mcp (must change password), exp`.

## 5. API endpoints

`admin` passes every role check (`require_roles`). Extracted from the routers on
2026-12-20. Per-object rules apply on top (drivers only their van's shipments, NGOs only
shipments addressed to them, donors only their own donations and site).

| Method | Path | Access | Handler |
|---|---|---|---|
| POST | `/auth/login` | public | `api/routers/auth.py` login |
| GET | `/auth/me` | any signed-in user | `api/routers/auth.py` me |
| POST | `/auth/register` | public | `api/routers/auth.py` register |
| POST | `/auth/change-password` | any signed-in user | `api/routers/auth.py` change_password |
| GET | `/auth/demo-accounts` | public | `api/routers/auth.py` demo_accounts |
| GET | `/auth/config` | public | `api/routers/auth.py` public_config |
| GET | `/donations` | any signed-in user | `api/routers/donations.py` list_donations |
| POST | `/donations` | roles: admin, donor, dispatcher | `api/routers/donations.py` create_donation |
| GET | `/donations/{donation_id}` | any signed-in user | `api/routers/donations.py` get_donation |
| PATCH | `/donations/{donation_id}` | roles: admin, donor, dispatcher | `api/routers/donations.py` update_donation |
| DELETE | `/donations/{donation_id}` | roles: admin, donor, dispatcher | `api/routers/donations.py` cancel_donation |
| GET | `/scenarios` | public | `api/routers/pipeline.py` list_scenarios |
| POST | `/pipeline/run` | roles: admin, dispatcher | `api/routers/pipeline.py` run_pipeline |
| GET | `/runs` | any signed-in user | `api/routers/pipeline.py` list_runs |
| GET | `/runs/latest` | any signed-in user | `api/routers/pipeline.py` latest_run |
| GET | `/runs/{run_id}` | any signed-in user | `api/routers/pipeline.py` get_run |
| GET | `/shipments` | any signed-in user | `api/routers/shipments.py` list_shipments |
| GET | `/shipments/{code}` | any signed-in user | `api/routers/shipments.py` get_shipment |
| PATCH | `/shipments/{code}` | roles: admin, dispatcher | `api/routers/shipments.py` update_shipment |
| DELETE | `/shipments/{code}` | roles: admin | `api/routers/shipments.py` delete_shipment |
| GET | `/shipments/{code}/qr.png` | roles: admin, dispatcher, donor | `api/routers/shipments.py` shipment_qr |
| POST | `/shipments/{code}/scan` | roles: admin, driver, dispatcher | `api/routers/shipments.py` scan |
| POST | `/shipments/{code}/confirm` | roles: admin, ngo, dispatcher | `api/routers/shipments.py` confirm_receipt |
| GET | `/shipments/{code}/custody` | any signed-in user | `api/routers/shipments.py` custody |
| POST | `/shipments/{code}/custody` | roles: admin, dispatcher | `api/routers/shipments.py` add_custody_event |
| GET | `/shipments/{code}/verify` | any signed-in user | `api/routers/shipments.py` verify |
| GET | `/donors` | any signed-in user | `api/routers/sites.py` list_donors |
| GET | `/donors/{donor_id}` | any signed-in user | `api/routers/sites.py` get_donor |
| POST | `/donors` | roles: admin, dispatcher | `api/routers/sites.py` create_donor |
| PATCH | `/donors/{donor_id}` | any signed-in user | `api/routers/sites.py` update_donor |
| DELETE | `/donors/{donor_id}` | roles: admin, dispatcher | `api/routers/sites.py` delete_donor |
| GET | `/ngos` | any signed-in user | `api/routers/sites.py` list_ngos |
| GET | `/ngos/{ngo_id}` | any signed-in user | `api/routers/sites.py` get_ngo |
| POST | `/ngos` | roles: admin, dispatcher | `api/routers/sites.py` create_ngo |
| PATCH | `/ngos/{ngo_id}` | any signed-in user | `api/routers/sites.py` update_ngo |
| DELETE | `/ngos/{ngo_id}` | roles: admin, dispatcher | `api/routers/sites.py` delete_ngo |
| GET | `/vehicles` | any signed-in user | `api/routers/sites.py` list_vehicles |
| POST | `/vehicles` | roles: admin, dispatcher | `api/routers/sites.py` create_vehicle |
| PATCH | `/vehicles/{vehicle_id}` | roles: admin, dispatcher | `api/routers/sites.py` update_vehicle |
| GET | `/users` | roles: admin, dispatcher | `api/routers/users.py` list_users |
| POST | `/users/{user_id}/approve` | roles: admin, dispatcher | `api/routers/users.py` approve |
| POST | `/users/{user_id}/reject` | roles: admin, dispatcher | `api/routers/users.py` reject |
| POST | `/users` | roles: admin | `api/routers/users.py` create_user |
| PATCH | `/users/{user_id}` | roles: admin | `api/routers/users.py` update_user |
| POST | `/users/{user_id}/reset-password` | roles: admin | `api/routers/users.py` reset_password |
| GET | `/livez` | public | `api/main.py` livez |
| GET | `/health` | public | `api/main.py` health |

Other rules: while `must_change_password` is set, everything except `/auth/me` and
`/auth/change-password` returns 403 `password_change_required`. Rate limits (per process,
in memory): login 30/IP and 10/email per 15 min, register 5/IP per hour, change-password
10/user per 15 min. Full request/response notes: `docs/api_reference.md` and `/docs` on
a running API.

### Web route handlers (Next.js, same origin as the website)

| Path | Purpose |
|---|---|
| `POST /api/auth/login` | calls API login, sets `nn_token` (httpOnly, SameSite=Lax, Secure in production, 8 h) and `nn_mode=live` |
| `POST /api/auth/logout` | clears cookies |
| `POST /api/auth/register` | forwards sign-up to the API |
| `POST /api/auth/change-password` | forwards, replaces the cookie with the fresh token |
| `GET /api/auth/config` | API status + sign-up/demo flags (`{"online": false}` if unreachable) |
| `GET /api/auth/demo-accounts` | demo accounts (local only) |
| `POST /api/auth/recorded` | enter research view (`nn_mode=recorded`, `nn_role`) |
| `/api/nn/[...path]` | proxy to the API with the Bearer token from the cookie (`maxDuration` 60 s) |
| `GET /api/status` | proxies the API `/health` (3 s timeout) or returns `{"online": false}` |

## 6. Database schema (`api/models.py`, migrations in `api/alembic/versions/`)

| Table | Key columns |
|---|---|
| `users` | id PK, email UNIQUE, name, role (admin, dispatcher, donor, ngo, driver), password_hash, donor_id FK, ngo_id FK, vehicle_id FK, is_active, status (pending, active, rejected), must_change_password, phone, review_note, last_login_at, created_at |
| `donors` | id PK (e.g. `DON_03`), code (`D03`), name (generic label), zone, lat, lon, capacity_kg, is_active, created_at |
| `ngos` | id PK (`REC_03`), code (`N03`), name, zone, lat, lon, storage_capacity_kg, daily_demand_kg, vulnerability_weight, accepted_categories JSON, is_verified, is_active, created_at |
| `vehicles` | id PK (`VEH_01`), code (`V01`), name, capacity_kg (default 250), max_shift_hours (8), is_active |
| `donations` | id PK, donor_id FK, food_category, dietary_type, quantity_kg, prepared_hours_ago, ambient_temp_c, storage_type, reported_shelf_life_hours, predicted_shelf_life_hours, shelf_life_source, status (OPEN, ALLOCATED, CLOSED, CANCELLED), run_id FK, created_by FK, created_at |
| `pipeline_runs` | id PK, source (scenario, custom, open_donations), scenario_ref, status (SUCCESS, PARTIAL, FAILED, ERROR), runtime_seconds, metrics JSON, invariants JSON, result JSON (full plan), options JSON, error, created_by FK, created_at |
| `shipments` | id PK, code UNIQUE (`R12-S003`), run_id FK, request_id, donation_id FK, donor_id, ngo_id, vehicle_id, food_category, quantity_kg, shelf_life_hours, planned_pickup_min, planned_delivery_min, margin_min, status (PLANNED, HELD_BACK, PICKED_UP, DELIVERED, RECEIVED, REJECTED), qr_token, created_at, updated_at |
| `custody_events` | id PK, shipment_id FK, seq, event_type (POSTED, ALLOCATED, PICKED_UP, DELIVERED, RECEIVED, REJECTED, ...), actor, timestamp, details JSON, prev_hash, hash; UNIQUE (shipment_id, seq) |

Migrations: `7283a6662162_initial_schema.py`, then `5bbc943aa361` (user accounts:
status, password change, contact). In production `CREATE_TABLES_ON_START=false` and the
Docker command runs `alembic -c api/alembic.ini upgrade head` before Uvicorn.

## 7. Data flows

**Live rescue cycle**
1. Donor posts surplus -> `POST /donations` -> Stage 1 model predicts shelf life ->
   donation OPEN.
2. Dispatcher presses **Run pipeline** (`/app`, input "Open donations") ->
   `POST /pipeline/run {use_open_donations: true, options}` -> pipeline runs in the API
   process (~15-20 s on the free CPU) -> run + shipments + POSTED/ALLOCATED custody events
   saved; donations become ALLOCATED.
3. Driver (`/m/driver`) sees only their van's route -> scans the shipment QR
   (`NNSHIP:<code>:<token>`) or types it -> `POST /shipments/<code>/scan` pickup then
   deliver -> custody events appended.
4. NGO (`/m/ngo`) -> `POST /shipments/<code>/confirm` -> RECEIVED event.
5. Anyone allowed to see the shipment -> `GET /shipments/<code>/verify` (server) or
   **Re-check chain in this browser** on `/app/trace` (client-side recomputation).

**Research data to website**: audited CSVs -> `scripts/export_frontend_data.py` ->
`lib/generated/*.json` (committed) -> bundled into the Next.js build. CI checks they are
current with `--check`.

**Accounts**: sign-up -> pending user + inactive, unverified site -> dispatcher/admin
approves on `/app/users` -> user active, site verified. Staff: admin creates a user ->
one-time temporary password -> first sign-in forced to `/account?first=1`.

## 8. Security model (summary)

Passwords PBKDF2-SHA256 240k iterations; JWT HS256 with expiry (`JWT_EXPIRE_MINUTES`,
default 480); the API refuses to start in production without `JWT_SECRET` (min 32
characters); disabled or non-active users are rejected on every request; CORS limited to
`CORS_ORIGINS`; security headers in `next.config.js` (CSP in production, HSTS,
X-Frame-Options DENY, nosniff, Referrer-Policy, Permissions-Policy); QR tokens
`secrets.token_urlsafe(12)` compared in constant time; scan/confirm state machine blocks
replays. Open findings: `docs/FINAL_RELEASE_AUDIT.md` section E.
