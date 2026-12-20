# NourishNet: project master context

Written 2026-12-20 as part of a migration from Claude Code to another coding agent.
Everything here was checked against the repository at `main` = `88b56bc` and the live
services on that date, unless marked otherwise. Start reading at
`docs/handover/HANDOVER.md`.

## 1. What the project is

**Title:** NourishNet: An Intelligent, Perishability-Aware and Fairness-Driven Food Rescue
and Redistribution System.

**Type:** BTech CSE major project, SRM Institute of Science and Technology (Chennai,
India). **Authors:** Dr. P. Balaji Srikaanth (guide), S Rajat Pandey, Achintya Dwivedi.
**Repository:** `github.com/Eclipse27/NourishNet` (GitHub owner `Eclipse27`, default
branch `main`). **Live website:** https://nourishnet-delta.vercel.app. **Live API:**
https://nourishnet-api-ahsj.onrender.com (OpenAPI at `/docs`).

It has two halves that share one codebase:

1. **A research pipeline** (Python, `src/`): predicts how long donated food stays safe,
   allocates food fairly among NGOs (PAPS 2.0), plans van routes that never deliver
   food too close to spoiling (PA-VRP), and verifies the plan. Its results are audited
   CSVs under `results/` and an IEEE-style manuscript under `paper/`.
2. **A working web product** built on that pipeline: a FastAPI backend with PostgreSQL,
   accounts and roles, live pipeline runs, QR-code hand-offs and a SHA-256 hash-chained
   custody log; and a Next.js website with a public research showcase, a dispatcher
   console and phone screens for donors, NGOs and drivers.

## 2. Problem statement

Restaurants, canteens, caterers and banquet halls throw away surplus cooked food while
nearby shelters, children's homes and elderly homes are short of food. Rescuing it is
hard because (a) cooked food spoils within hours, faster in heat, so slow delivery makes
it unsafe; (b) naive sharing is unfair (first-come-first-served or highest-priority-first
starve some NGOs); (c) donors and NGOs need a trustworthy record of who handed what to
whom and when.

## 3. Objectives

* Estimate remaining shelf life (RSL) of donated food from category, temperature and
  time since cooking.
* Allocate food across NGOs fairly while respecting eligibility, dietary rules, demand,
  storage capacity and spoilage (PAPS 2.0).
* Route vans so every delivery arrives with at least a **60-minute safety buffer**,
  with 15-minute service stops and an 8-hour shift (PA-VRP).
* Verify plans automatically (mass conservation, capacity, precedence, buffer, shift).
* Record every hand-off in a tamper-evident custody chain with QR codes.
* Present it as a usable, honest, production-style website that costs nothing to run.

## 4. The four-stage pipeline (short version)

| Stage | Code | What it does |
|---|---|---|
| 1 Prediction | `src/models/`, `src/pipeline/prediction_service.py` | Random Forest shelf-life model trained on a synthetic Arrhenius dataset (MAE 0.1573 h, R² 0.999 in distribution). Demand model (RF R² 0.8267). Surplus model is weak (best R² 0.0966), so live runs use donor-declared quantities. |
| 2 Allocation | `src/allocation/engine.py` | **PAPS 2.0** (Priority-Aware Proportional Selection): filter ineligible NGOs (with reason codes), weight W = priority^α · (1−F)^γ · (1+β·S) · e^(−κ·d/RSL) (defaults α=1.0, γ=1.5, β=0.5, κ=0.25, ε=0.05), proportional split, clamp to demand and storage, redistribute residue; shortest-RSL donations first. |
| 3 Routing | `src/routing/engine.py` | **PA-VRP**: urgency U = (1/RSL)·(1+dist/25); sort by urgency; try every pickup/delivery insertion; simulate with real OSRM road times; accept only if every on-board item still arrives with ≥60 min RSL; otherwise hold the food back. Baselines in `src/routing/baselines.py` (Nearest Neighbour, Clarke-Wright). |
| 4 Verification + custody | `src/pipeline/orchestrator.py`, `api/custody.py`, `lib/custody.ts` | Invariant checks; custody events chained by SHA-256 with canonical JSON identical in Python and TypeScript. |

Network: 17 real locations on the GST Road corridor, south Chennai (1 depot, 8 donors
D01-D08, 8 NGOs N01-N08), OSRM road distance/time matrices in
`results/phase_c/matrices/`. Capacities and priority weights are assumed.

## 5. Headline audited result (do not change these numbers)

Phase D, scenarios S1-S9, `results/phase_d/final_audit/reconciled_benchmark_summary.csv`:

| Pipeline | Shipment-safe kg | Past 60-min margin kg | Held back kg | Plan-level safe kg | Mean Jain |
|---|---:|---:|---:|---:|---:|
| **Proposed (PAPS 2.0 + PA-VRP)** | **1,867.94** | **0.00** | 472.08 | 1,867.94 | **0.9738** |
| FCFS + Nearest Neighbour | 1,855.00 | 415.00 | 70.00 | 1,050.00 | 0.8665 |
| HPF + Clarke-Wright | 1,830.00 | 360.00 | 150.00 | 480.00 | 0.8644 |
| Proportional + NN | 1,058.88 | 1,281.13 | 0.00 | 0.00 | 0.9984 |

Scenario 1 alone: 291.09 kg safe, J 0.9974, 25 safe shipments, 143.89 kg held back.
This exact S1 result is reproduced by every live pipeline run of scenario 1 (tests and
production).

## 6. Requirements and constraints (binding)

These came from the owner's original instructions and later messages. They still apply.

**Research integrity**
* Never modify or delete audited research outputs: `results/` (except new folders under
  `results/v2/`), `data/raw/`, `data/processed/`, `models/`, `paper/`, `notebooks/`,
  `experiments/`, `archive/`. Read them; do not change them. New results go into a NEW
  folder (convention: `results/v2/<name>/`).
* Do not change PAPS 2.0, PA-VRP or the prediction algorithms to improve metrics.
  Research changes must be opt-in flags that default to the audited behaviour (see
  `enforce_min_drop_size`, `enforce_shift_limit`).
* Every number shown in the UI must come from code or audited CSVs (via
  `scripts/export_frontend_data.py`). No invented figures. Replayed data must be labelled
  "recorded run".
* Do not hide or exaggerate limitations (`docs/KNOWN_LIMITATIONS.md`).

**Privacy / naming**
* Demo and UI data use generic names. Real NGO names (e.g. the one in the research site
  table for REC_03) and real institutional emails (e.g. `srmist.edu.in`) must not appear
  in the UI, the API seed data or anything shipped to the browser. The research CSVs in
  `data/` keep their original names (research data). Generic labels live in
  `src/pipeline/display.py`.
* The owner's personal email and personal data must never be sent to external services.

**Engineering**
* Do not break existing tests (currently 71 pytest + 6 Playwright, all passing).
* No secrets in the repository. Use `.env.example` with placeholder values.
* No paid services or paid APIs; must stay free for 6-7 months from mid-December 2026.
* Preserve the visual design and the NourishNet logo (`public/branding/`).
* Small, logical commits; never force-push or rewrite history.

**Design** ("v3 Engineering"): IBM Plex Sans/Mono, background `#F6F6F3`, teal `#0F766E`
for safe, orange `#E8590C` / `#B8460A` for urgency, section labels "§ NN", figure captions
"Fig. N —", no emoji. Tokens in `styles/globals.css` and `tailwind.config.js`.

## 7. Important decisions and why

| Decision | Reason |
|---|---|
| Keep research code and the product in one repo; the API imports `src/` directly | The live product must run exactly the audited algorithms; a live run of S1 reproduces the CSV. |
| FastAPI + SQLAlchemy 2 + Alembic; PostgreSQL in production, SQLite for local dev/tests | Python matches the research stack; Alembic gives safe schema upgrades; SQLite keeps tests self-contained. |
| psycopg 3 with explicit `postgresql+psycopg://` URL rewriting (`api/db.py`) | SQLAlchemy defaulted to psycopg2, which is not installed. |
| PBKDF2-SHA256 (240,000 iterations, stdlib) for passwords; HS256 JWT (PyJWT) | No native-extension dependency; adequate for the scale. |
| JWT stored in an httpOnly, Secure, SameSite=Lax cookie `nn_token`; browser calls go through the Next.js proxy route `app/api/nn/[...path]` | Keeps the token out of JavaScript; one origin for the browser. |
| Same `JWT_SECRET` on Vercel and Render | The web middleware verifies the JWT (with `jose`) to guard pages by role. |
| Language-neutral canonical JSON for hashes (integral floats -> ints, round to 6 dp) | Python and JavaScript produced different hashes for floats like `12.0`. |
| Recorded-runs "research view" (cookies `nn_mode`, `nn_role`) | The public can explore audited runs without accounts or the API. It is not authentication and exposes only public data. |
| Self sign-up only for donor/NGO, pending until a dispatcher/admin approves; staff created by admin with a forced password change | Production-like account handling without an email service. |
| Demo accounts off in production (`APP_ENV=production`) | The owner asked for a real product, not a demo. |
| Free hosting: Vercel Hobby (web), Render free web service in Docker, Singapore (API), Neon free PostgreSQL 16, Singapore (DB) | Zero cost; Render chosen by the owner over Railway/Fly. |
| Research flags (`enforce_min_drop_size`, `enforce_shift_limit`) default off | Audited numbers and the original 38 tests must not change. The live dispatcher screen enables the shift flag by default. |
| Nearest-neighbour baseline tie-break by request id (2026-12-17) | Baselines depended on `PYTHONHASHSEED`. Committed audit files were left unchanged; the deterministic rerun is in `results/v2/deterministic_baselines/`. |
| `docs/` explanations in plain, honest language | The owner presents this to professors and wants nothing overstated. |

## 8. Current status in one paragraph

Feature-complete and deployed. Release audit verdict: **READY WITH LIMITATIONS**
(`docs/FINAL_RELEASE_AUDIT.md`). All automated checks pass (71 pytest, 6 Playwright,
lint, types, build, audit reproduction, export check, Docker builds, CI). Production
passed 31/31 functional checks on 2026-12-17. Open operational issues: the free Render
API sleeps when idle (cold start up to about a minute; the GitHub keep-awake job is
throttled and often fails while Render wakes); Render does not auto-deploy on push
(Vercel does); review-account passwords should be changed; camera QR scanning has not
been tested on a real phone. Details in `CURRENT_STATUS.md`.
