# Testing report

Branch `claude/complete-project`, 2026-12-16. Commands were run in a Linux container
(Python 3.13.18, Node 22.23.5, scikit-learn 1.9.1, Chromium/Playwright 1.63.0).

## Summary

| Suite | Command | Result |
|---|---|---|
| Original research tests | `pytest tests/test_integrated_pipeline.py tests/test_paps_allocation.py tests/test_paps_validation_edge_cases.py tests/test_routing_engine.py` | **38 passed** |
| Research + new flag tests | `pytest tests --ignore=tests/http_api` | **43 passed** (38 + 5 in `test_research_flags.py`) |
| API (SQLite) | `pytest tests/http_api` | **16 passed** |
| API (PostgreSQL 16) | `TEST_DATABASE_URL=postgresql://… pytest tests/http_api` | **16 passed** |
| All Python | `pytest tests` | **59 passed** |
| Audit reproduction | `python scripts/verify_audit_reproduces.py` | **PASS**: proposed-pipeline rows identical to committed audit; baseline drift reported as warnings (see below) |
| Web data current | `python scripts/export_frontend_data.py --check` | **OK** for all 8 files; scenarios 1-9 re-run and match `phase_d_scenario_comparison.csv` |
| Lint | `npm run lint` | No ESLint warnings or errors |
| Types | `npx tsc --noEmit` | clean |
| Build | `npm run build` | success, 28 routes |
| End-to-end (local servers) | `npx playwright test --trace off` | **4 passed** (13 s) |
| End-to-end (docker compose, PostgreSQL) | same suite against `docker compose up` | **4 passed** (12 s) |
| Phone layout | script: `document.documentElement.scrollWidth` at 390 px on all 20 pages | no horizontal overflow (fixed 7 pages during testing) |
| Audited files untouched | `git status results/ data/ models/ paper/` (excluding `results/v2/`) | no changes |

Before this branch the 38 original tests failed in a fresh environment (10 errors):
the pickled models need scikit-learn 1.9.1 and 1.10 was being installed.
`requirements.txt` now pins it.

## What the tests cover

**`tests/test_research_flags.py`** (new): defaults reproduce S1 (291.09 kg, J 0.9974);
documents the audited sub-5 kg drop; `enforce_min_drop_size` removes the 2.87 kg drop
and keeps mass conservation; `enforce_shift_limit` keeps every tour within a 2 h shift
in a constructed instance where the default router exceeds it; no-op when the shift is
generous.

**`tests/http_api/test_api.py`** (new, FastAPI TestClient):
health; bad password; missing/garbage token; public demo accounts contain only
`@demo.nourishnet.local` emails; scenario list totals; dispatcher-only pipeline runs;
**S1 through the API reproduces the audited CSV** (291.09 kg, J 0.9974, 33 shipments,
all invariants); run lookup and 404; scenario 10 stored as `ERROR` with the
validation message; exactly-one-source validation; custom scenario with a new NGO
(haversine fallback, generic name kept); schema validation (lat 200 -> 422); donor and
NGO CRUD incl. 409 duplicates, soft delete, NGO cannot raise its own priority, NGO
cannot edit another NGO, donor cannot create sites; donor post runs the shelf-life
model and cannot post for another site; **full live cycle**: open donations -> run with
shift enforcement -> driver sees only VEH_04 -> QR payload hidden from driver -> PNG QR
-> wrong token 403, wrong order 409, other van 403 -> pickup -> deliver (manual token)
-> NGO confirm (or 403 for a foreign NGO) -> five records POSTED, ALLOCATED,
PICKED_UP, DELIVERED, RECEIVED with linked hashes -> `/verify` ok -> **tampering with
record 2 in the database makes `/verify` fail at seq 2** -> delete refused after
hand-offs; role-scoped shipment lists.

**`e2e/e2e.spec.ts`** (new, Playwright): showcase numbers (1,867.9), results tab
switch, PAPS sliders change shares, all showcase pages 200; `/app/*` redirects to
sign-in; recorded mode without API, browser re-verifies S021's 4-record chain;
**live flow through the UI**: donor posts 42 kg and sees the model's shelf life ->
dispatcher clicks Run pipeline and sees server runtime -> driver works through the
route via the manual-entry fallback until the target shipment is delivered -> NGO
confirms in the NGO app -> trace page re-verifies the 5-record chain in the browser and
shows the QR.

## Known issues found while testing

* **Baseline drift.** `final_numerical_consistency_audit.py` overwrote two audited
  files on every run, and its FCFS+NN and Prop+NN rows change between runs. Cause:
  `src/routing/baselines.py` iterates a Python `set` of request ids, so results depend
  on `PYTHONHASHSEED` (with seeds 0 and 1 the number of differing rows was 8 and 7).
  The proposed pipeline is unaffected. Use `scripts/verify_audit_reproduces.py`, which
  redirects the audit's writes to a temp directory. The audited CSVs were restored
  with `git checkout` after the one accidental run and are unchanged on this branch.
* **Map tiles in this test container** were blocked by its network policy, so
  screenshots show a grey map background with markers and routes. In a normal
  browser the OpenStreetMap tiles load.
* **Camera scanning** was not exercised by automated tests (headless Chromium has no
  camera); the manual-entry path, which posts the same payload, is.
