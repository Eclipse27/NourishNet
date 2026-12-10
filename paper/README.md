# NourishNet IEEE Machine Learning Research Paper

This directory contains the complete, publication-ready IEEE conference manuscript and supporting experimental evidence for the **NourishNet** machine learning research study (Phase A and audited ML findings).

---

## 1. Research Scope

This manuscript focuses strictly on the **machine learning methodology, experimental validation, leakage prevention, and domain-transfer limitations** of NourishNet:
1. **Food Surplus Prediction (`unsold`)** — Green-AI Hub commercial bakery dataset ($N = 3,226$ valid records).
2. **Retail Demand Forecasting (`sales`)** — Leakage-remediated 33-feature autoregressive evaluation ($N = 5,142$).
3. **NGO Spatial Profiling** — GiveFood UK charity network ($N = 1,025$) projected to metric British National Grid (`EPSG:27700`).
4. **Static Storage Baselines** — USDA FoodKeeper descriptive guidance ($N = 661$ items across 25 categories).
5. **Dynamic Perishability Simulation** — Synthetic Arrhenius kinetics ($N = 2,500$) with $\pm 1.5\,^\circ\text{C}$ sensor noise, excluded `initial_rsl_hours`, Leave-One-Category-Out (LOCO) validation, and heatwave out-of-distribution (OOD $>30\,^\circ\text{C}$) evaluation.

Frontend engineering, application APIs, UI layouts, and downstream optimization details are excluded from the manuscript to preserve strict ML research focus.

---

## 2. Directory & Paper Structure

```text
paper/
├── paper.md                     # Complete finished IEEE-structured Markdown manuscript
├── paper.tex                    # Complete IEEEtran two-column LaTeX source matching paper.md
├── README.md                    # Documentation, figure inventory & reproducibility guide
├── research_evidence_audit.md   # Line-by-line traceability of metrics & figures to frozen artifacts
├── figures/                     # 7 publication-grade 300-DPI PNG figures
│   ├── fig01_research_workflow.png
│   ├── fig02_demand_prediction.png
│   ├── fig03_demand_feature_importance.png
│   ├── fig04_ngo_spatial_clustering.png
│   ├── fig05_perishability_prediction.png
│   ├── fig06_loco_generalisation.png
│   └── fig07_heatwave_ood_evaluation.png
└── references/
    └── references.bib           # 17 verified BibTeX references with DOIs/URLs
```

---

## 3. Figure Inventory (All 300 DPI)

| Figure | File | Dimensions | Source Evidence | Role in Paper |
| :--- | :--- | :---: | :--- | :--- |
| **Fig. 1** | `figures/fig01_research_workflow.png` | 1966 × 551 | Methodology illustration | 5-stage pipeline & leakage-prevention guardrails |
| **Fig. 2** | `figures/fig02_demand_prediction.png` | 2111 × 718 | `results/csv/final_demand_predictions.csv`, `final_demand_metrics.csv` | Out-of-time demand trajectory ($R^2=0.8267$) vs Seasonal Naive |
| **Fig. 3** | `figures/fig03_demand_feature_importance.png` | 1003 × 658 | `models/demand/best_demand_model.joblib` | Top 10 Gini feature importances (0 `unsold_*` features) |
| **Fig. 4** | `figures/fig04_ngo_spatial_clustering.png` | 1106 × 808 | `data/processed/foodbank_welfare_centers_clean.csv` | Metric $K=4$ BNG (`EPSG:27700`) clustering of UK charities |
| **Fig. 5** | `figures/fig05_perishability_prediction.png` | 2117 × 718 | `results/csv/final_perishability_predictions.csv` + Arrhenius formula | Primary RF parity ($0.1573\text{ h}$) & 35 °C thermal decay |
| **Fig. 6** | `figures/fig06_loco_generalisation.png` | 1003 × 628 | `archive/pre_final_verification/csv/perishability/loco_perishability_generalization.csv` | 5-category LOCO MAE ($1.46\text{--}18.76\text{ h}$) |
| **Fig. 7** | `figures/fig07_heatwave_ood_evaluation.png` | 1003 × 628 | `final_perishability_metrics.csv` & `thermal_extrapolation_perishability.csv` | In-distribution vs OOD heatwave ($>30\,^\circ\text{C}$) error growth ($3.64\times$) |

---

## 4. Dataset Sources

- **Green-AI Hub Commercial Food Waste Dataset:** MIT License (`data/processed/commercial_food_surplus_clean.csv`, 5,142 store-days).
- **GiveFood UK Charity Registry:** Open Access (`data/processed/foodbank_welfare_centers_clean.csv`, 1,025 UK charities).
- **USDA FSIS FoodKeeper Catalog:** US Public Domain (`data/processed/foodkeeper_shelf_life_clean.csv`, 661 items).
- **Synthetic Arrhenius Kinetics Dataset:** Biophysical simulation resource (`data/synthetic/dynamic_perishability_kinetics.csv`, 2,500 profiles).

---

## 5. Reproduction Instructions

All figures and metrics in the paper derive deterministically (random seed `42`) from the frozen Phase A CSVs and checkpoints:

```powershell
# 1. Regenerate the 7 paper figures directly from frozen CSVs and checkpoints
.venv\Scripts\python.exe scripts/generate_paper_figures.py

# 2. Verify backend research unit tests (without modifying frozen research code)
.venv\Scripts\python.exe -m unittest discover -s tests
```

*(Full Phase A training scripts reside in `src/models/surplus/train_surplus_models.py`, `src/models/demand/train_demand_models.py`, `src/models/perishability/train_perishability_models.py`, and `src/data/ngo_and_shelflife_analysis.py`.)*

---

## 6. Key Scientific Limitations

1. Operational surplus forecasting yields weak explanatory power ($R^2 = 0.0966$, $\text{WAPE} = 85.58\%$).
2. Demand and surplus data reflect German commercial bakery retail, not real Chennai charitable shelter demand.
3. GiveFood clustering characterizes UK food banks, not Chennai operational NGOs.
4. Dynamic perishability metrics come from a synthetic Arrhenius simulation benchmark and do not constitute laboratory microbial plating or real-world food safety validation.

---

## 7. IEEE Five-Page Compliance Status

- **Target Limit:** Strictly $\le 5$ pages in IEEE two-column `IEEEtran` conference format.
- **Word & Space Budget:** `paper.md` / `paper.tex` prose is tightly controlled (2,247 prose/list words; 3,683 total Markdown tokens including tables, captions, equations, and 17 references) with compact figures sized for single- and double-column widths.
- **Compilation Status:** `pdflatex` / `xelatex` / `bibtex` are **not installed** in the local Windows environment, so **the exact rendered PDF page count has not yet been independently verified via LaTeX compilation**. Compiling `paper/paper.tex` with `pdflatex` + `bibtex` (e.g., via TeX Live or Overleaf) is required to confirm final page rendering prior to camera-ready submission.

