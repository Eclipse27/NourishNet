# Development history

Sources: `git log` (38 commits up to `88b56bc`), the project documents in `docs/`, and
the Claude Code session that did most of the December 2026 work (session id
`session_01RUMsAQdoq15iMeXLyudYew`). Three later commits (`9d1a9af`, `66b8ab1`, `88b56bc`)
came from a different Claude session (`session_01RUMsAN1F6Gb94iGKobzVit`), whose
conversation is not available here; they are described only from their diffs.

## Phase overview

| Phase | Dates | Who | What |
|---|---|---|---|
| A: data and ML | before 2026-11-21 | project team (`Eclipse27`) | Datasets (USDA FoodKeeper, Green-AI Hub bakery sales, GiveFood UK food banks, curated Chennai sites, synthetic Arrhenius set), surplus/demand/perishability models, NGO clustering, leakage audits. Docs: `docs/phase_a_*`, `docs/final_ml_verification_report.md`, `docs/remediation_report.md`. |
| B / B+: PAPS 2.0 | before 2026-11-21 | team | Fair allocation engine, baselines, ablation, sensitivity. Docs: `docs/paps_2_*`. |
| C: routing | before 2026-11-21 | team | PA-VRP, NN and Clarke-Wright baselines, OSRM road matrices for 17 GST Road sites. Docs: `docs/phase_c_*`. |
| D: integration | 2026-11-21 | team | End-to-end pipeline, 9 scenarios + 1 invalid, benchmarks, numerical audits, dual (shipment vs plan-level) accounting, mass conservation. Docs: `docs/phase_d_*`. Commits `483f86b`..`5b7a3ad`. |
| E: first frontend | 2026-11-21 | team | "Obsidian Telemetry" Next.js UI (`3d41888`), later fully replaced. |
| Paper | 2026-12-10 | team | IEEE ML manuscript and figures (`12c6949`), `paper/`. |
| Completion (PR #1) | 2026-12-16 | Claude Code, merged by owner | Data export, research flags, FastAPI + DB + auth + QR custody, full UI rebuild in the v3 design with maps, v2 experiments, Docker, CI, Playwright, docs. Merge `6d0f371`. |
| Production (PR #2) | 2026-12-16 | Claude Code, merged by owner | Driver fix, Vercel config, self sign-up with approval, admin user management, password rules, forced password change, fleet page, security headers, free-tier deployment (Vercel + Render + Neon), keep-awake job, deployment guide. Merge `d2e2580`. |
| Release audit | 2026-12-17 | Claude Code (pushed to `main` on owner's instruction) | Baseline determinism fix, privacy fix, constant-time QR compare, donor sign-up test, `requirements-research.txt`, five audit documents. `946f55c`..`dab2228`. |
| README polish, keep-awake retries, portfolio links | 2026-12-17/18 | another Claude session | `9d1a9af` README header and screenshots; `66b8ab1` keep-awake curl retries 6 times with 15 s delay and timeout 6 min; `88b56bc` portfolio links to `rajatpandey27.vercel.app`. |
| Migration package | 2026-12-20 | Claude Code | This `docs/handover/` folder and root `AGENTS.md`. |

## What was implemented in December 2026 (by commit)

* `12ba1c2` **Data export**: `scripts/export_frontend_data.py` converts audited CSVs to
  `lib/generated/*.json`, re-runs S1-S9 and aborts if they do not match the audit;
  `--check` mode for CI. `src/pipeline/display.py` generic labels;
  `src/pipeline/serialization.py` full plan JSON.
* `f0f6d4a` **Research flags**: `enforce_min_drop_size` (PAPS) and `enforce_shift_limit`
  (PA-VRP insertion), both default off; `tests/test_research_flags.py`.
* `f933e66` **API**: FastAPI, SQLAlchemy models, Alembic initial migration, JWT roles,
  pipeline runs, donations, sites, shipments, QR PNGs, custody chain, seed.
* `6d963a5` **Web rebuild**: showcase (9 pages), sign-in, dispatcher console (overview,
  donations, allocation, routes, partners, traceability, alerts), phone screens (donor,
  NGO, driver), Leaflet maps, QR generation and camera scanning, recorded-runs mode.
* `2f09294` **v2 experiments** (`results/v2/`): allocator x router matrix, flag effects,
  20-seed statistics with Wilcoxon tests, scalability, OR-Tools comparison;
  `docs/research_v2_findings.md`.
* `c53e8b4` Docker (`Dockerfile.api`, `Dockerfile.web`, compose with PostgreSQL 16), CI,
  Playwright, deploy configs (`render.yaml`, `railway.json`, `vercel.json`).
* `ede2e83` Documentation set (architecture, ER, sequences, use cases, API reference,
  setup, testing, user manual, limitations, change log).
* `f4df31e` / `dcd75a8` **Accounts**: `/auth/register`, `/auth/change-password`,
  `/auth/config`, `/users` management, password rules, login/register rate limits,
  bootstrap admin from `ADMIN_EMAIL`/`ADMIN_PASSWORD`, demo accounts off in production;
  sign-up page with map location picker, account page, admin Users and Fleet pages,
  security headers in `next.config.js`, second Alembic migration.
* `b5c5a5d`, `b7466e0` keep-awake workflow and `docs/deployment.md`.

## Bugs found and how they were fixed

| Problem | Cause | Fix |
|---|---|---|
| The 38 original tests errored in a fresh environment | scikit-learn 1.10 was installed; the pickled models need 1.9.1 | Pinned `scikit-learn==1.9.1` in `requirements.txt` and `api/requirements.txt` |
| Running the numerical audit script overwrote audited CSVs | `scripts/final_numerical_consistency_audit.py` writes into `results/phase_d/final_audit/` | Reverted with `git checkout`; wrote `scripts/verify_audit_reproduces.py`, which redirects those writes to a temp dir and compares |
| `tests/api` shadowed the `api` package | package name clash | Renamed to `tests/http_api` |
| Plain `pytest` in CI could not import `src`/`api` | no path config | `pytest.ini` with `pythonpath = .` |
| Custody hashes differed between Python and the browser | `12.0` serialised differently | Canonical JSON: integral floats to ints, others rounded to 6 dp (`api/custody.py`, `lib/custody.ts`) |
| Docker build failures | requirements COPY flattened paths; SQLAlchemy defaulted to psycopg2 | Copy requirement files to distinct names; rewrite `postgresql://` to `postgresql+psycopg://` in `api/db.py` |
| Next.js mis-resolved the `app/app` route in Docker | project directory was `/app` | Web image uses `WORKDIR /srv/web` (comment in `Dockerfile.web`) |
| Horizontal overflow on 7 pages at phone width | grid children without `min-width: 0` | CSS rules in `styles/globals.css` (`.grid > *, main {min-width:0}`, `overflow-wrap:anywhere`) |
| Driver page showed another van's route, scans got 403 | fallback picked the first route | Driver sees only their own van; dispatchers get a van picker (`86b1b7d`) |
| Vercel upload removed needed folders | unanchored patterns in `.vercelignore` matched `app/api`, `/results`, `/data` | Anchored patterns with a leading `/` |
| GitHub Actions variable could not be set from the agent | proxy refused the API call | Hard-coded default API URL in `keep-awake.yml` (`vars.API_URL` still overrides) |
| Baselines changed between runs (found in the audit) | nearest-neighbour ties broken by Python `set` order (`PYTHONHASHSEED`) | Tie-break by move type and request id (`946f55c`); regression test `tests/test_baseline_determinism.py`; deterministic rerun in `results/v2/deterministic_baselines/` and `results/v2/stats_deterministic/`. Committed audit files unchanged; Prop+NN now 1,110.88 vs committed 1,058.88 kg safe |
| Real NGO names shipped to the browser (found in the audit) | PAPS explanation strings in `recorded_runs.json` used research site names | Export replaces them with generic labels (`d3c9b1e`) |
| QR token compared with `!=` | — | `hmac.compare_digest` (`ed71bf4`) |
| Model retraining failed on a clean install | `xgboost` not in requirements | `requirements-research.txt` (`704db16`) |
| Keep-awake job failed while Render was waking (502) | single attempt | Retries added in `66b8ab1` (other session); it still fails often, see CURRENT_STATUS |

## Failed approaches and lessons learned

* **Do not run research scripts that write into `results/` directly.** Use temp-dir
  wrappers or write to `results/v2/<new>/`.
* **GitHub scheduled workflows are unreliable on quiet repositories.** Scheduled every
  10 minutes, the keep-awake job ran twice in its first 18 hours. Use an external uptime
  monitor if the API must stay warm.
* **Render did not auto-deploy on push** even though auto-deploy is set to "commit" and
  the branch is `main`. Vercel's GitHub integration does deploy. After pushes that change
  the API, deploy Render manually.
* **Headless tests cannot use a camera**; the QR manual-entry path posts the same request
  and is what the tests exercise.
* **The sandbox blocked OpenStreetMap tiles**, so screenshots made in the agent
  environment show grey map backgrounds.
* Test-script flakiness came from counting rows before data loaded, clicking the wrong
  row button, and Next.js's route announcer (`role=alert`); those were fixed in the tests,
  not by changing the product.
* The owner initially declined to create a Render account; after the options were
  explained they chose Render (free) for the API.
* Earlier statements made to the owner were wrong and have been corrected in the docs:
  "a GitHub Actions job keeps the API awake" and "every push to main redeploys the API".
  A plain-English Word guide given to the owner on 2026-12-16 (not in the repository)
  still contains those two statements.

## Important documents produced

`docs/FINAL_RELEASE_AUDIT.md` (verdict and findings), `docs/FINAL_TEST_RESULTS.md`
(commands and counts), `docs/KNOWN_LIMITATIONS.md` (explanations for examiners),
`docs/FINAL_DEMO_SCRIPT.md`, `docs/SUBMISSION_CHECKLIST.md`, `docs/deployment.md`,
`docs/CHANGES_claude_complete_project.md` (change log of PR #1/#2),
`docs/research_v2_findings.md`.
