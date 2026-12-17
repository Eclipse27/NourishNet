# Testing report

Last full run: `main` at `d2e2580` plus the release-audit fixes, 2026-12-17, in a fresh
clone with a new virtualenv and `npm ci` (Python 3.13.18, Node 22.23.5, scikit-learn
1.9.1, PostgreSQL 16.15, Playwright Chromium). The complete record, with every command,
is in `docs/FINAL_TEST_RESULTS.md`; this page keeps the summary and what each suite covers.

## Summary

| Suite | Command | Result |
|---|---|---|
| Original research tests | `pytest tests/test_integrated_pipeline.py tests/test_paps_allocation.py tests/test_paps_validation_edge_cases.py tests/test_routing_engine.py` | **38 passed** |
| Research + flag tests | `pytest tests --ignore=tests/http_api` | **43 passed** (38 + 5 in `test_research_flags.py`) |
| API (SQLite) | `pytest tests/http_api` | **26 passed** (16 in `test_api.py`, 10 in `test_accounts.py`) |
| API (PostgreSQL 16) | `TEST_DATABASE_URL=postgresql://… pytest tests/http_api` | **26 passed** |
| All Python | `pytest` | **69 passed** |
| Audit reproduction | `python scripts/verify_audit_reproduces.py` | **PASS** under `PYTHONHASHSEED` 0-7: proposed rows identical to the committed audit |
| Baseline determinism | same script, 6 hash seeds | identical output every time after the tie-break fix (see below) |
| Web data current | `python scripts/export_frontend_data.py --check` | **OK** for all 8 files |
| Migrations | `alembic upgrade head`, `alembic check`, `downgrade base`, `upgrade head` on empty PostgreSQL and SQLite | clean; models match migrations |
| Lint / types / build | `npm run lint`, `npx tsc --noEmit`, `npm run build` | clean / clean / success |
| End-to-end | `npx playwright test --trace off` | **6 passed** |
| Docker | `docker build` of `Dockerfile.api` and `Dockerfile.web`, both containers run against PostgreSQL | build and smoke test pass |
| Layout | 22 pages at 390 px and 1360 px | no horizontal overflow, no JS errors |
| Audited files untouched | `git diff -- results/ data/ models/ paper/` (excluding new `results/v2/` folders) | no changes |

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

* **Baseline drift (fixed in the release audit).** The FCFS+NN and Prop+NN baselines
  changed between runs because `src/routing/baselines.py` broke ties in travel time by
  Python `set` order, which depends on `PYTHONHASHSEED`. Over 8 seeds FCFS+NN gave
  1,855 or 1,780 kg shipment-safe and Prop+NN 1,016.78-1,128.00 kg. The tie is now
  broken by request id. FCFS+NN and HPF+CW then match the committed audit exactly;
  Prop+NN settles at 1,110.88 kg safe / 1,229.13 kg past margin (committed: 1,058.88 /
  1,281.13). The committed files are unchanged; the deterministic rerun is in
  `results/v2/deterministic_baselines/`. The proposed pipeline was never affected.
* **Keep-awake job.** Scheduled every 10 minutes, but GitHub ran it only twice in the
  first 18 hours, so the free API does sleep and the first request takes up to about a
  minute. The website shows a wake-up message while this happens.
* **Map tiles in this test container** were blocked by its network policy, so
  screenshots show a grey map background with markers and routes. In a normal
  browser the OpenStreetMap tiles load.
* **Camera scanning** was not exercised by automated tests (headless Chromium has no
  camera); the manual-entry path, which posts the same payload, is.
