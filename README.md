# NourishNet: Intelligent, Perishability-Aware & Fairness-Driven Food Rescue & Redistribution System

<div align="center">

**Rescue surplus food, predict who needs it, and deliver it before it spoils, fairly.**

[![Live demo](https://img.shields.io/badge/Live-nourishnet--delta.vercel.app-000?logo=vercel&logoColor=white)](https://nourishnet-delta.vercel.app)
[![CI](https://github.com/Eclipse27/nourishnet/actions/workflows/ci.yml/badge.svg)](https://github.com/Eclipse27/nourishnet/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-FastAPI-3776AB?logo=python&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-14-000?logo=nextdotjs&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Docker-4169E1?logo=postgresql&logoColor=white)
![Tests](https://img.shields.io/badge/tests-71%20pytest%20%2B%206%20e2e-brightgreen)

<img src="docs/screenshots/07-app-overview-live-run.png" width="820" alt="NourishNet dispatcher app: live run overview">

| 0 kg | 1,867.9 kg | 0.974 | 9 |
|:---:|:---:|:---:|:---:|
| delivered past the freshness margin | food delivered | mean Jain fairness | audited scenarios |

</div>

### Screens

<table>
<tr>
<td width="50%"><img src="docs/screenshots/08-app-allocation-matrix.png" alt="Allocation matrix"><br><sub><b>Allocation matrix</b>: PAPS 2.0 scores every donor-NGO pair</sub></td>
<td width="50%"><img src="docs/screenshots/09-app-routes.png" alt="Routes"><br><sub><b>Routes</b>: multi-vehicle routing under perishability time windows</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/10-app-traceability.png" alt="Traceability"><br><sub><b>Traceability</b>: QR hand-offs and the custody chain</sub></td>
<td><img src="docs/screenshots/03-results.png" alt="Results"><br><sub><b>Results</b>: audited numbers, straight from the result CSVs</sub></td>
</tr>
</table>

<p align="center">
  <img src="docs/screenshots/13-mobile-donor.png" width="24%" alt="Donor mobile screen">
  <img src="docs/screenshots/14-mobile-ngo.png" width="24%" alt="NGO mobile screen">
  <img src="docs/screenshots/12-mobile-driver.png" width="24%" alt="Driver mobile screen">
  <br><sub>Donor, NGO and driver mobile screens</sub>
</p>


**Institution:** SRM Institute of Science and Technology  
**Project Type:** BTech CSE Major Project  
**Research Horizon:** November 2026  

---

## 1. Project Overview
NourishNet is an intelligent food rescue and redistribution framework addressing food loss and hunger simultaneously. It integrates:
1. **Food Surplus Prediction:** Predicting donor-level surplus availability.
2. **NGO Demand Forecasting:** Multi-horizon demand estimation across community partners.
3. **Dynamic Perishability Estimation:** Real-time decay and remaining shelf-life (RSL) tracking.
4. **Fairness-Driven Allocation (PAPS 2.0):** Priority and Perishability-Aware Sharing algorithm ensuring equitable food distribution.
5. **Multi-Vehicle Route Optimization:** Operational routing under strict perishability time windows.
6. **QR-Based Traceability & Scientific Verification:** End-to-end verification and reproducible empirical evaluation.

---


## Quick start

```bash
# Full stack (PostgreSQL + API + web) — http://localhost:3000
cp .env.example .env            # set JWT_SECRET, POSTGRES_PASSWORD, DEMO_PASSWORD
docker compose up --build

# Or without Docker
pip install -r requirements.txt -r api/requirements.txt
uvicorn api.main:app --port 8000                 # SQLite dev DB, seeded demo data
npm ci && NOURISHNET_API_URL=http://localhost:8000 npm run dev
```

Locally, sign in with a demo account (see `docs/user_manual.md`) or choose **Open
research view** to explore the audited Phase D runs read-only without the API. The
production site (https://nourishnet-delta.vercel.app) has demo accounts switched off.

**Release status:** see `docs/FINAL_RELEASE_AUDIT.md` (verdict, verified features,
open issues), `docs/FINAL_TEST_RESULTS.md`, `docs/KNOWN_LIMITATIONS.md`,
`docs/FINAL_DEMO_SCRIPT.md` and `docs/SUBMISSION_CHECKLIST.md`.

| What | Where |
|---|---|
| Research pipeline (prediction, PAPS 2.0, PA-VRP, verification) | `src/` |
| HTTP API (FastAPI, SQLAlchemy/Alembic, JWT roles, QR hand-offs, custody chain) | `api/` |
| Web app (Next.js 14: showcase, dispatcher app, donor/NGO/driver mobile screens) | `app/`, `components/`, `lib/` |
| Data shown in the web app, exported from audited CSVs | `lib/generated/` via `scripts/export_frontend_data.py` |
| New experiments (allocator x router, multi-seed stats, scalability, OR-Tools, flags) | `results/v2/`, `docs/research_v2_findings.md` |
| Tests | `tests/` (pytest: research + API), `e2e/` (Playwright) |
| Docs | `docs/FINAL_RELEASE_AUDIT.md`, `docs/KNOWN_LIMITATIONS.md`, `docs/architecture.md`, `er_diagram.md`, `sequence_diagrams.md`, `use_cases.md`, `api_reference.md`, `setup_guide.md`, `testing_report.md`, `user_manual.md`, `limitations_and_future_work.md`, `CHANGES_claude_complete_project.md` |

Headline audited result (Phase D, 9 scenarios, `results/phase_d/csv/phase_d_summary_metrics.csv`):
1,867.94 kg delivered with every stop clearing the 60-minute margin, 0 kg past margin,
472.08 kg held back, mean Jain fairness 0.9738. See the Limitations page for what this
does and does not show.

---

## 2. Directory Architecture
```
NourishNet/
├── data/
│   ├── raw/             <- Original, immutable raw datasets
│   ├── processed/       <- Cleaned, transformed, feature-engineered datasets
│   ├── external/        <- External references, benchmarks, geodata
│   └── synthetic/       <- Documented, rigorous synthetic experimental data
├── notebooks/           <- Exploratory data analysis & validation notebooks
├── src/
│   ├── data/            <- Data ingestion, cleaning, validation scripts
│   ├── features/        <- Feature engineering pipelines
│   ├── models/          <- Predictive models (Surplus, Demand, Perishability)
│   ├── evaluation/      <- Scientific metrics (RMSE, MAE, Gini index, fairness)
│   ├── allocation/      <- PAPS 2.0 fairness-driven allocation engine
│   ├── routing/         <- Geospatial multi-vehicle routing solver
│   └── visualization/   <- Publication-grade figures & plot generators
├── models/
│   ├── surplus/         <- Model weights & pipeline artifacts for surplus
│   ├── demand/          <- Model weights & pipeline artifacts for demand
│   └── perishability/   <- Perishability & shelf-life estimators
├── experiments/
│   ├── configurations/  <- Reproducible YAML/JSON experiment definitions
│   └── logs/            <- Training logs and resource utilization traces
├── results/
│   ├── csv/             <- Quantitative result sheets and ablation results
│   ├── tables/          <- Formatted LaTeX/IEEE publication tables
│   └── figures/         <- High-resolution EPS/PNG figures (300 DPI)
├── diagrams/            <- System architecture and algorithmic flowcharts
├── paper/
│   ├── figures/         <- Camera-ready paper figures
│   ├── tables/          <- IEEE formatted paper tables
│   └── references/      <- BibTeX references and citation data
└── docs/                <- Research protocol, data dictionary, audit reports
```

---

## 3. Hardware & Execution Protocol
- **Target Hardware:** Lenovo LOQ (16GB RAM, 6GB RTX 4050 Laptop GPU, AMD/Intel CPU, Windows).
- **CPU-First Machine Learning:** Baseline models executed on CPU (`max_workers=2`).
- **Resource Constraints:** No `n_jobs=-1`, memory-safe chunking, disciplined seed preservation (`SEED=42`).
- **Zero-Cost Constraint:** Only open-access data, standard open-source tools, and local execution.


---

## 4. Verification

```bash
pytest                                         # 71 tests: research, flags, determinism, API
python scripts/verify_audit_reproduces.py      # audit re-run without touching results/
python scripts/export_frontend_data.py --check # web data matches audited CSVs
npm run lint && npm run build && npx playwright test --trace off   # 6 e2e tests
```

Retraining the Stage 1 models or running the OR-Tools benchmark also needs
`pip install -r requirements-research.txt` (adds xgboost and ortools).

CI runs all of the above (`.github/workflows/ci.yml`). Details: `docs/testing_report.md`.

---

<div align="center">

Built by **Rajat Pandey** and **Achintya Dwivedi**, guided by **Dr. P. Balaji Srikaanth** · SRM Institute of Science and Technology

[Case study](https://portfolio-xi-liart-19.vercel.app/projects/nourishnet) · [Portfolio](https://portfolio-xi-liart-19.vercel.app)

</div>
