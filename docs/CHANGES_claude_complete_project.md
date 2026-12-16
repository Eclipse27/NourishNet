# Changes on branch `claude/complete-project`

Every change, what was verified, and what remains. Audited research outputs
(`results/` outside `results/v2/`, `data/raw`, `data/processed`, `models/`, `paper/`,
`notebooks/`, `experiments/`, `archive/`) were **not modified**. CI checks this with
`git diff --exit-code -- results/ data/ models/ paper/`.

## A. Credibility fixes

| Change | Files |
|---|---|
| Every number in the web UI is read from JSON generated from the audited CSVs. The export re-runs Phase D scenarios 1-9 and aborts if safe kg, J, Gini, allocated, held-back kg, distance, duration or shipment counts differ from `phase_d_scenario_comparison.csv`. `--check` mode for CI. | `scripts/export_frontend_data.py`, `lib/generated/*.json`, `lib/data.ts`, `lib/recorded.ts` |
| Removed the hand-written `lib/scenarios-data.ts` (e.g. it claimed S1 435 kg safe / J 0.9842; audited CSV: 291.09 / 0.9974) and the rest of the previous UI. | removed `app/*` (old), `components/*` (old), `lib/scenarios-data.ts`, `lib/chennai-data.ts`, `lib/auth.ts`, `lib/api-client.ts`, `lib/types.ts`, `scripts/test_frontend_suite.js` |
| Docs: stale Jain 0.9416 replaced with the audited mean 0.9738 (with source). `paper/` untouched. | `docs/phase_e_architecture.md`, `docs/phase_e_visual_validation.md`, `docs/phase_e_api_integration.md` |
| Generic demo accounts (`*@demo.nourishnet.local`) and generic site labels in all UI code; no real NGO names or institutional emails. The research site table keeps its names. | `api/seed.py`, `src/pipeline/display.py` |
| `requirements.txt`: pin scikit-learn 1.9.1 (the pickled models fail with 1.10, which made the 38 tests error in a fresh environment); add networkx (imported by `src/routing/network.py`). | `requirements.txt` |

## B. Real system

| Change | Files |
|---|---|
| FastAPI service: `POST /pipeline/run` (scenario id, custom donors/NGOs/vehicles, or live open donations; research flags), `GET /scenarios`, `/runs`, `/runs/latest`, `/runs/{id}`; CRUD for donors, NGOs, donations, shipments, custody events; vehicles list; health. Pydantic schemas mirror `src/pipeline/contracts.py`. | `api/main.py`, `api/schemas.py`, `api/routers/*.py`, `api/services/pipeline_service.py` |
| Full-plan serializer (lots, allocations, rejections, shipments with margin and spare-after-buffer, routes with stop times). Pure view; pipeline behaviour unchanged. | `src/pipeline/serialization.py` |
| Distances for sites not in the OSRM matrix: haversine x 1.166 and 25 km/h (the research code's fallback); research sites keep OSRM rows, so API runs of scenarios reproduce the CSV. | `api/services/pipeline_service.py` (`SiteAwareDistanceManager`) |
| Orchestrator accepts an optional `node_lookup` (needed for API-created sites); default behaviour unchanged. | `src/pipeline/orchestrator.py` |
| Database: SQLAlchemy models, Alembic migration, PostgreSQL via `DATABASE_URL` (psycopg 3), SQLite fallback; idempotent seed from the site table and scenario 1 lots. | `api/db.py`, `api/models.py`, `api/alembic/`, `api/alembic.ini`, `api/seed.py` |
| Auth: PBKDF2-SHA256 passwords, HS256 JWT with role and site claims, role guards (admin, dispatcher, donor, ngo, driver) and ownership checks. Web: login proxied by Next route handlers, token in httpOnly cookie, `middleware.ts` guards `/app/*` and `/m/*`, verifying the JWT when `JWT_SECRET` is set. NextAuth was not used: a small cookie/JWT layer was enough and avoids a second secret. | `api/security.py`, `api/routers/auth.py`, `app/api/auth/*`, `lib/session.ts`, `middleware.ts` |
| Next.js proxy `/api/nn/*` to FastAPI (`NOURISHNET_API_URL`). "Run pipeline" calls the real pipeline and shows the measured server runtime. When the API is down (or in read-only demo mode) screens fall back to recorded runs with a visible `RECORDED RUN` banner. | `app/api/nn/[...path]/route.ts`, `components/RunProvider.tsx`, `components/AppShell.tsx` |
| End-to-end flow: donor post (Stage 1 shelf-life prediction) -> PAPS -> PA-VRP -> driver QR scans (pickup, drop) -> NGO receipt -> custody chain in DB. | `api/routers/donations.py`, `api/routers/shipments.py` |
| Custody chain: SHA-256 over canonical JSON including the previous hash; language-neutral number normalisation so the browser re-verifies with WebCrypto; tamper detection tested. | `api/custody.py`, `lib/custody.ts` |
| Maps: Leaflet + react-leaflet, OpenStreetMap tiles with attribution, 17 sites, vehicle routes; optional road geometry from the public OSRM server with fallback to straight segments. No paid keys. | `components/SiteMap*.tsx` |
| QR: real QR codes (`qrcode`) for shipment labels and `GET /shipments/{code}/qr.png`; camera scanning with jsQR plus manual entry. | `components/Qr.tsx`, `components/QrScanner.tsx` |
| UI in the v3 engineering design (IBM Plex, report-style figures with sources, square corners, faint grid, no emoji): showcase Home, System, Models, Allocation (live γ/β/κ explorer mirroring `calculate_paps_weight`), Routing, Results (9-scenario selector + v2 section), Data, Limitations, Paper & team; app Sign-in, Overview, Donations, Allocation matrix, Routes, Partners, Traceability, Alerts; mobile Donor, NGO, Driver. Labels, focus rings, aria attributes, keyboard-operable controls, phone layouts. | `app/**`, `components/**`, `styles/globals.css`, `tailwind.config.js` |

## C. Research hygiene (new outputs only)

| Change | Files | Result |
|---|---|---|
| `enforce_min_drop_size` flag (default off) in PAPS. | `src/allocation/engine.py`, `src/pipeline/orchestrator.py` | `results/v2/min_drop/`: +75.15 safe kg, -0.1428 summed J over 9 scenarios |
| `enforce_shift_limit` flag (default off) during PA-VRP insertion. | `src/routing/engine.py`, `src/pipeline/orchestrator.py` | `results/v2/shift_enforced/`: no change on scenarios 1-9; fixes a 533-min live tour (466 min with flag) |
| Tests for both flags. | `tests/test_research_flags.py` | 5 passed |
| Allocator x router decomposition. | `scripts/run_allocator_router_matrix.py` | `results/v2/allocator_router/` |
| Multi-seed statistics, 95% CI, Wilcoxon. | `scripts/run_multiseed_stats.py` | `results/v2/stats/` |
| Scalability 17/50/100/250 sites. | `scripts/run_scalability.py` | `results/v2/scalability/`; found the PAPS large-pool stall |
| OR-Tools PDPTW comparison. | `scripts/run_ortools_comparison.py` | `results/v2/ortools/`: 2,214.65 vs 1,867.94 safe kg |
| Shared helpers. | `scripts/v2_common.py` | |
| Non-destructive audit runner (the original audit script overwrote two audited CSVs on every run). | `scripts/verify_audit_reproduces.py` | PASS; documents baseline set-order drift |

Findings: `docs/research_v2_findings.md`.

## D. Engineering

| Change | Files |
|---|---|
| API tests (16, TestClient; SQLite or PostgreSQL via `TEST_DATABASE_URL`). | `tests/http_api/` |
| Playwright e2e (4 tests incl. the full live flow). | `e2e/e2e.spec.ts`, `playwright.config.ts` |
| CI: research tests, audit reproduction, export check, results untouched, API tests on PostgreSQL + SQLite, Alembic, lint, tsc, build, e2e, Docker build. | `.github/workflows/ci.yml` |
| Docker: API and web images, compose with PostgreSQL 16, health checks. | `Dockerfile.api`, `Dockerfile.web`, `docker-compose.yml`, `.dockerignore` |
| Deployment configs (not deployed): Vercel (web), Render blueprint and Railway (API). | `vercel.json`, `render.yaml`, `railway.json` |
| Env template with placeholders only; `.gitignore` allows `.env.example`, ignores `*.db`, test artefacts. | `.env.example`, `.gitignore` |
| ESLint config for `next lint`. | `.eslintrc.json` |

## E. Documentation

`docs/architecture.md`, `docs/er_diagram.md`, `docs/sequence_diagrams.md`,
`docs/use_cases.md`, `docs/api_reference.md`, `docs/setup_guide.md`,
`docs/testing_report.md`, `docs/user_manual.md`,
`docs/limitations_and_future_work.md`, `docs/research_v2_findings.md`,
`docs/screenshots/*.png` (14 screenshots), README quick start.

## Verified

See `docs/testing_report.md` for outputs. In short: original 38 tests pass; 59 Python
tests pass (SQLite and PostgreSQL for the API suite); audit reproduction PASS;
export `--check` OK; lint, tsc and build clean; Playwright 4/4 against local servers
and 4/4 against `docker compose up` with PostgreSQL.

## Not done, or partly done

* **Deployment**: configs and instructions only, as requested; nothing was deployed.
* **CI has not run on GitHub yet** from this session; every step was run locally.
* **Camera scanning** is implemented but only the manual-entry path is covered by
  automated tests (headless browsers have no camera).
* **Map tiles** could not be loaded in this build container (network policy), so the
  screenshots show markers and routes on a grey background.
* **Baseline nondeterminism** (Python set order in `src/routing/baselines.py`) is
  documented, not fixed, because fixing it changes audited baseline numbers.
* **PAPS large-pool stall** and **PA-VRP optimality gap** (vs OR-Tools) are documented
  as limitations L10 and L11; the research algorithms were not changed.
* **Paper text** (`paper/`) still states the original claims; it was out of scope to
  edit. `docs/research_v2_findings.md` lists what a revision should address.
* No refresh tokens, rate limiting or password reset; demo accounts only.

## Production readiness (later on the same branch)

| Change | Files |
|---|---|
| Accounts: self sign-up for kitchens and NGOs with dispatcher approval; admin-created staff with one-time temporary passwords; forced password change; reset and deactivate; password policy; login/sign-up rate limits; bootstrap admin from env | `api/routers/auth.py`, `api/routers/users.py`, `api/security.py`, `api/ratelimit.py`, `api/alembic/versions/5bbc943aa361_*` |
| `APP_ENV=production`: no demo accounts, JWT_SECRET required (32+ chars); `/livez` without DB | `api/config.py`, `api/main.py`, `api/seed.py` |
| Fleet management (add/edit vans) | `api/routers/sites.py`, `app/app/fleet` |
| Web: real sign-in, `/signup` with map location picker, `/account`, `/app/users`, `/privacy`; demo wording removed; research results stay as a read-only view; server wake-up status | `app/signin`, `app/signup`, `app/account`, `app/app/users`, `app/privacy`, `lib/useServerStatus.tsx` |
| Security headers incl. CSP, HSTS, frame-ancestors none, Permissions-Policy | `next.config.js` |
| Free-tier production deployment (Vercel + Render + Neon) and keep-awake job | `docs/deployment.md`, `render.yaml`, `.github/workflows/keep-awake.yml` |
| Bug fix: driver screen showed another van's route when the driver's van had none | `app/m/driver/page.tsx` |

Verified: 69 Python tests, 6 Playwright e2e tests, and a full rescue cycle on the
live deployment (sign-up and review, donor post, dispatcher run with all invariants
passing, 16 driver scans, NGO receipt, 5-record custody chain verified in browser and
server, no 5xx responses).

## What the owner must set

* `JWT_SECRET` (API and web, same value, long random string) in every deployment.
* `DATABASE_URL` for the API (Render blueprint wires it automatically).
* `NOURISHNET_API_URL` on the web deployment.
* `DEMO_PASSWORD` before the first seed if the demo should not use `demo1234`;
  `NEXT_PUBLIC_SHOW_DEMO_PASSWORD=0` to hide the hint.
* `CORS_ORIGINS` on the API to the web origin.
* No third-party API keys are required.
