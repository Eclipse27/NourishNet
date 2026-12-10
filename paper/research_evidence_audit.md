# NourishNet Paper — Research Evidence Audit

**Audit Date:** 10 December 2026  
**Audited Deliverables:** `paper/paper.md`, `paper/paper.tex`, `paper/figures/*.png`, `paper/references/references.bib`  
**Audit Objective:** Verify 100% numeric traceability, zero stale/superseded metrics, verified academic citations, and strict scientific honesty.

---

## 1. Metric Traceability Matrix

| Manuscript Claim / Table | Reported Value(s) | Exact Source Artifact in Repository | Verification Status |
| :--- | :--- | :--- | :---: |
| **Green-AI Hub Records & Nulls** | 5,142 rows; 18 cols; 3,226 valid `unsold`; 1,916 missing (37.26%) | `docs/dataset_audit.md`, `src/models/surplus/train_surplus_models.py` | VERIFIED |
| **Chronological Cutoff** | Cutoff `2023-07-01`; Surplus Train 2,013 (`2022-07-05`–`2023-06-30`), Test 1,213; Demand Train 3,858 (`2021-08-02`–`2023-06-30`), Test 1,284 | `src/features/build_features.py`, `results/csv/final_surplus_metrics.csv`, `results/csv/final_demand_metrics.csv` | VERIFIED |
| **Exp 1: Pre-Prod Surplus (RF)** | MAE 0.5947, RMSE 0.7426, $R^2$ -0.0286, WAPE 94.85% | `results/csv/final_surplus_metrics.csv` (row 3) | VERIFIED |
| **Exp 1: Operational Surplus (GBDT)** | MAE 0.5366, RMSE 0.6959, $R^2$ 0.0966 (NOT 0.6942), WAPE 85.58% | `results/csv/final_surplus_metrics.csv` (row 9) | VERIFIED |
| **Exp 1: Surplus Residual Corr. & FI** | Pearson $r=0.9963$; `ordered` 22.94%, `unsold_lag_1` 17.17% | `docs/final_ml_verification_report.md` (lines 56–58), `archive/pre_final_verification/csv/surplus/feature_importance_surplus.csv` | VERIFIED |
| **Exp 2: Demand Leakage Purge** | Purged `unsold_lag_1`, `unsold_lag_7`, `unsold_rolling_7_mean`; 33 features | `models/demand/best_demand_features.json`, `src/models/demand/train_demand_models.py` (lines 61–62) | VERIFIED |
| **Exp 2: Demand (Random Forest)** | MAE 0.2625, RMSE 0.3247, $R^2$ 0.8267, WAPE 35.29% ($N_{\text{test}}=1,284$) | `results/csv/final_demand_metrics.csv` (row 4) | VERIFIED |
| **Exp 2: Demand (Ridge & Naive)** | Ridge $R^2$ 0.8163 (RMSE 0.3343); Seasonal Naive $R^2$ 0.7507 (RMSE 0.3894) | `results/csv/final_demand_metrics.csv` (rows 2–3) | VERIFIED |
| **Exp 2: Demand Feature Importances** | `sales_lag_1` 18.81%, `sales_lag_7` 17.01%, `sales_rolling_7_mean` 14.51%, `sales_lag_2` 9.33%, `day_of_week_num` 9.22% | Direct inspection of `models/demand/best_demand_model.joblib` & `archive/pre_final_verification/csv/demand/feature_importance_demand.csv` | VERIFIED |
| **Exp 3: GiveFood UK Clustering** | 1,025 UK charities, 22 cols, EPSG:27700, $K=4$, Sil 0.5012, ARI 1.0000 across 5 seeds; cluster sizes 342, 152, 352, 179 | `results/csv/final_ngo_clustering_metrics.csv`, `src/data/ngo_and_shelflife_analysis.py` | VERIFIED |
| **Exp 4: USDA FoodKeeper** | 661 items, 7 cols; Refrigerated median 7.0d (IQR 16.0d, mean 53.96d), Pantry median 365.0d (IQR 610.0d), Frozen median 270.0d (IQR 240.0d) | `results/csv/final_foodkeeper_summary.csv`, `docs/dataset_audit.md` | VERIFIED |
| **Exp 5: Primary Synthetic Arrhenius** | 2,500 profiles; 9 features (`initial_rsl_hours` excluded); $\pm 1.5\,^\circ\text{C}$ noise; RF $R^2$ 0.9990, MAE 0.1573h, RMSE 0.2463h ($N_{\text{test}}=500$) | `results/csv/final_perishability_metrics.csv`, `results/csv/final_perishability_predictions.csv`, `models/perishability/best_perishability_features.json` | VERIFIED |
| **Exp 5: LOCO Evaluation** | Produce 1.4597h ($N=529$), Dairy 4.1823h ($N=506$), Rice/Curry 6.6920h ($N=486$), Meat 7.7360h ($N=466$), Bakery 18.7645h ($N=513$) | `archive/pre_final_verification/csv/perishability/loco_perishability_generalization.csv` | VERIFIED |
| **Exp 5: Heatwave OOD ($>30\,^\circ\text{C}$)** | $N_{\text{train}}=1,491$, $N_{\text{test}}=1,009$; RF MAE 0.5722h ($3.64\times$ ID), Ridge MAE 1.0087h, XGBoost MAE 0.6124h | `archive/pre_final_verification/csv/perishability/thermal_extrapolation_perishability.csv` | VERIFIED |

---

## 2. Figure Traceability & Visual Audit

Why regenerated 300-DPI figures in `paper/figures/` were produced from the original frozen CSVs and checkpoints rather than copying `results/figures/` verbatim:
- Existing figures in `results/figures/` contained internal section prefixes (`Fig. 2.2:`, `Fig. 3.1:`, `Fig. 5.4:`) conflicting with IEEE `Fig. 1`–`Fig. 7` captions.
- In `results/figures/fig_perishability_final_actual_vs_predicted.png`, the original script (`src/models/perishability/train_perishability_models.py` line 299) accidentally printed the final loop variable `mae` (XGBoost = `0.24h`) instead of Random Forest's true `0.1573h`. Regenerating `fig05_perishability_prediction.png` directly from `results/csv/final_perishability_predictions.csv` corrected this label to `MAE=0.1573 h` while plotting the exact same 500 holdout points.
- All 7 images in `paper/figures/` were generated solely by `scripts/generate_paper_figures.py` reading frozen artifacts (`results/csv/*`, `models/demand/best_demand_model.joblib`, `data/processed/foodbank_welfare_centers_clean.csv`, `archive/pre_final_verification/csv/perishability/*`) at 300 DPI without altering any frozen results.

---

## 3. Checklist Verification (Phase 8)

- [x] Every reported metric matches original CSV/joblib artifacts (no superseded pre-remediation numbers).
- [x] Surplus prediction $R^2$ is reported accurately as `0.0966` (Operational GBDT), never `0.6942`.
- [x] Demand prediction reflects the clean 33-feature leakage-free model ($R^2 = 0.8267$).
- [x] GiveFood dataset is explicitly disclosed as 1,025 UK charities, not Chennai NGO ground truth.
- [x] Perishability benchmark is explicitly labeled as synthetic Arrhenius simulation; no real-world microbial safety claims are made.
- [x] All 17 BibTeX references (`[1]`–`[17]`) were verified against web/publisher metadata (DOIs, volumes, years, pages) and match 1-to-1 with in-text citations.
- [x] Every image referenced in `paper/paper.md` and `paper/paper.tex` exists in `paper/figures/` and was visually inspected.
- [ ] Rendered PDF 5-page compliance: LaTeX compiler (`pdflatex`/`bibtex`) is unavailable in this environment; noted transparently as pending external PDF compilation.

