# Final test results

**Code tested:** commit `704db16` on `main` (release-audit fixes on top of `d2e2580`).
The documentation commit that adds this file changes no code.
**Date:** 2026-12-17. **Who ran it:** the release audit, in a Linux cloud container.
**Environment:** fresh `git clone`, new virtualenv from `requirements.txt` +
`api/requirements.txt`, `npm ci` from the lockfile. Python 3.13.18, Node 22.23.5,
scikit-learn 1.9.1, PostgreSQL 16.15 (local server), Docker 29.9.3, Playwright Chromium.

Results below were produced by running the command shown. Nothing is copied from older
reports. CI results are listed separately at the end.

## 1. Python

| Check | Command | Result |
|---|---|---|
| All Python tests (SQLite) | `pytest -q` | **71 passed** |
| Research tests | `pytest tests --ignore=tests/http_api` | **44 passed** (38 original + 5 flag tests + 1 new determinism test) |
| Original 38 research tests | `pytest tests/test_integrated_pipeline.py tests/test_paps_allocation.py tests/test_paps_validation_edge_cases.py tests/test_routing_engine.py` | **38 passed** |
| API tests on PostgreSQL 16 | `TEST_DATABASE_URL=postgresql://…/nn_final pytest tests/http_api` | **27 passed** (16 `test_api.py` + 11 `test_accounts.py`) |
| API tests on SQLite | included in `pytest -q` | **27 passed** |

Count history: the project overview said 69 Python tests. That was correct for `d2e2580`
(re-run in a fresh environment during this audit: 69 passed). The audit added 2 tests: donor sign-up workflow
and baseline determinism.

What the Python suites check, in short:
* **Mass conservation, eligibility and capacity** (`test_paps_allocation.py`,
  `test_paps_validation_edge_cases.py`): allocated <= supplied, no NGO above demand or
  storage, dietary and verification filters, scarcity and abundance edge cases.
* **Routing safety** (`test_routing_engine.py`): 60-minute buffer guardrail, precedence,
  capacity, route continuity, OSRM matrix and road disruption.
* **Integrated pipeline** (`test_integrated_pipeline.py`, `test_research_flags.py`):
  S1 reproduces 291.09 kg / J 0.9974; opt-in flags.
* **Determinism** (`test_baseline_determinism.py`): nearest-neighbour baseline gives the
  same plan under six `PYTHONHASHSEED` values. It fails on the old code (checked).
* **API**: authentication, role checks, approval flow, rate limit (11th bad login ->
  429), pipeline through the API reproduces the audited S1, QR token checks (wrong
  token 403, wrong order 409, other van 403), custody chain, **tampering with a stored
  record makes `/verify` fail at that record**, invalid input -> 422.

## 2. Research reproduction

| Check | Command | Result |
|---|---|---|
| Phase D audit reproduction | `PYTHONHASHSEED=s python scripts/verify_audit_reproduces.py` for s = 0..7 | **PASS** every time: proposed-pipeline rows identical to `results/phase_d/final_audit/`; mass conservation and shift compliance lines PASS |
| Baseline determinism | same, before and after the fix | before: FCFS+NN and Prop+NN changed with the seed; after: identical for 6 seeds |
| Baselines vs committed audit (after fix) | same | FCFS+NN and HPF+CW identical; Prop+NN differs (1,110.88 vs 1,058.88 kg safe), reported as a warning |
| Model retraining (surplus) | `python src/models/surplus/train_surplus_models.py` (needs `requirements-research.txt`) | every row equals `results/csv/final_surplus_metrics.csv`; best R² **0.0966**, WAPE 85.58% |
| Model retraining (demand) | `python src/models/demand/train_demand_models.py` | equals `final_demand_metrics.csv`; Random Forest R² **0.8267** vs seasonal naive 0.7507 |
| Model retraining (perishability) | `python src/models/perishability/train_perishability_models.py` | equals `final_perishability_metrics.csv`; RF MAE 0.1573 h, R² 0.9990 |
| Manuscript numbers | script comparing every decimal in `paper/paper.md` with result CSVs | 121 of 127 match regenerated CSVs; the other 6 are physical constants or pre-audit values documented in `docs/remediation_report.md` and `archive/` |
| Web data current | `python scripts/export_frontend_data.py --check` | **OK** (8 of 8 files) |
| Audited files untouched | `git status -- results data models paper` | no changes (new files only under `results/v2/`) |

Model retraining was run in a throwaway clone because the scripts rewrite files under
`models/` and `results/`; nothing in the repository was overwritten.

## 3. Backend infrastructure

| Check | Command | Result |
|---|---|---|
| Migrations from an empty PostgreSQL | `alembic upgrade head` | both revisions apply |
| Models match migrations | `alembic check` | "No new upgrade operations detected" (PostgreSQL and SQLite) |
| Downgrade and re-upgrade | `alembic downgrade base && alembic upgrade head` | clean |
| API with the backend down | web route handlers with `NOURISHNET_API_URL` pointing at a closed port | login 503 `api_unreachable`, config `{"online": false}`, register 503 with a message, public pages 200 |

## 4. Frontend

| Check | Command | Result |
|---|---|---|
| Install | `npm ci --no-audit --no-fund` | 421 packages |
| Lint | `npx next lint` | no warnings or errors |
| Types | `npx tsc --noEmit` | clean |
| Production build | `npm run build` | success |
| End-to-end | `npx playwright test --trace off` | **6 passed** |
| Layout | Playwright script: 22 pages at 390x844 and 1360x900 (recorded mode) | no horizontal overflow, no page errors |
| Internal links | crawl of every `href="/…"` on the 12 public pages | 13 unique links, all 200 |

The 6 end-to-end tests: showcase numbers; `/app/*` redirects when signed out; recorded
mode works without the API and re-verifies a chain in the browser; full live flow (donor
posts -> dispatcher runs -> driver scans -> NGO confirms -> chain verifies in the
browser); self sign-up waits for approval; admin-created driver must change the
temporary password.

## 5. Docker

| Check | Command | Result |
|---|---|---|
| API image | `docker build -f Dockerfile.api` | builds |
| Web image | `docker build -f Dockerfile.web` | builds |
| Compose file | `docker compose --env-file .env.example config -q` | valid |
| Containers | both images run against PostgreSQL in production mode | `/health` reports postgresql; pages 200; `/app` redirects; admin pipeline run of S1 gives 291.09 kg, J 0.9974, 0 past margin; demo login refused in production |

In this container the builds went through a proxy, so the `RUN pip install` and
`RUN npm ci` lines were given the proxy's CA certificate through a BuildKit secret.
No other line of the Dockerfiles was changed.

## 6. Production (performed by the audit, 2026-12-16 16:34 UTC)

Against `https://nourishnet-delta.vercel.app` and `https://nourishnet-api-ahsj.onrender.com`,
script in the audit workspace, review accounts. **31 of 31 checks passed:**
API `/livez` and `/health` (PostgreSQL); production mode with demo accounts off; home
page 200 with all six security headers; all 11 public pages 200; session cookie
HttpOnly, Secure, SameSite=Lax; sign-in for admin, dispatcher, driver, donor, NGO;
wrong password 401; no token 401; donor on `/users` 403; driver running the pipeline
403; garbage token 401; donor creates a donation, dispatcher sees it, donor deletes it
(clean-up); dispatcher runs scenario 1 (12.5 s) and gets 291.09 kg safe, J 0.9974,
0 past margin, all 7 invariants passing; driver sees only own van (7 shipments);
tampered QR token 403; scanning another van's shipment 403; pickup 200; replayed
pickup 409; delivery 200; NGO confirms receipt; custody chain verifies (5 records).

This run was on `d2e2580`. After `704db16` was pushed, Vercel deployed it automatically
but Render did not (no deploy was started); the audit deployed the API by hand through
the Render API. **Post-deploy run, 2026-12-17 06:51 UTC, both services on `704db16`:
31 of 31 checks passed** (same list). The deployed web bundle was also scanned: the
recorded-run data is present and contains none of the research site names.

## 7. CI (GitHub Actions, not run by the audit)

| Workflow | Commit | Result |
|---|---|---|
| CI (4 jobs: research + audit + export check; API on PostgreSQL and SQLite + migration; lint, tsc, build, Playwright; Docker build) | `d2e2580` | success (2026-12-16) |
| CI, same 4 jobs | `704db16` | success (2026-12-17) |
| Keep API awake | `d2e2580` | 2 successful runs in about 18 hours, against a schedule of every 10 minutes. GitHub throttles it. |

## 8. Not tested / blocked

| Item | Status | Why, and the manual test |
|---|---|---|
| QR scanning with a real camera | **MANUAL VERIFICATION REQUIRED** | Headless browsers have no camera. Manual test: open the driver app on a phone over HTTPS, allow the camera, point it at a shipment QR printed from the dispatcher's Traceability page; the scan should fill the code and the pickup should be recorded. The manual-entry path (same request) is covered by the e2e test. |
| Map tiles | not visible in this container | `tile.openstreetmap.org` is blocked by the container's network policy; markers and routes render. Check in a normal browser. |
| Behaviour of the live site while Render is asleep | partly | the "starting the server" state was tested locally with the API down; a real cold start could not be forced on demand |
| Load and concurrency | not tested | no load test was run; the rate limiter is in memory and per process |
| Penetration test | not performed | only the code review and checks in `FINAL_RELEASE_AUDIT.md` section E |
