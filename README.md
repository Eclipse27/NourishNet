# NourishNet: Intelligent, Perishability-Aware & Fairness-Driven Food Rescue & Redistribution System

**Institution:** SRM Institute of Science and Technology  
**Project Type:** BTech CSE Major Project  
**Target Publication:** IEEE (Strictly < 5 pages)  
**Research Horizon:** November 2026  
**Budget:** ₹0 (Zero-Cost / Open Source & Open Data)  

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

