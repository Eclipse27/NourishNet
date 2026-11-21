# NourishNet: Research Artifact Cleanup Report

**Date:** 21 November 2026  
**Auditor / Engineer:** Senior Machine Learning Research Auditor & Research Reviewer  
**Institution:** SRM Institute of Science and Technology  
**Project:** NourishNet – Intelligent Food Rescue & Redistribution System  
**Archive Reference:** `archive/pre_final_verification/`  
**Manifest Reference:** `results/csv/artifact_manifest.csv`  

---

## 1. Executive Summary of Cleanup Operations
In accordance with mandatory research integrity requirements, Project NourishNet underwent a comprehensive research artifact consolidation and directory cleanup:
1. **Zero Data Loss / Complete Historical Preservation:** Before deleting or replacing any artifact, a full historical snapshot was compiled into `archive/pre_final_verification/` (77 files, 26.02 MB). Historical evidence, pre-remediation experimental outputs, and intermediate documentation are permanently preserved.
2. **Elimination of Obsolete Artifacts:** Redundant subdirectories (`results/figures/demand/`, `results/figures/eda/`, `results/figures/perishability/`, `results/figures/surplus/`, `results/csv/demand/`, `results/csv/clustering/`, `results/csv/perishability/`, `results/csv/surplus/`) and unverified preliminary exploratory charts were removed from active results.
3. **Standardized Active Artifact Namespace:** All active figures, CSVs, tables, and models were standardized with unambiguous descriptive prefixes (`fig_<subsystem>_final_<descriptor>.png`, `final_<subsystem>_metrics.csv`).
4. **Publication Verification:** All 16 active publication figures were verified to be formatted at **300.0 DPI** publication resolution.

---

## 2. Quantitative Cleanup Audit Metrics

| Metric Category | Count | Verification Status |
| :--- | :---: | :--- |
| **Historical Artifacts Archived** | **77 files** | Preserved in `archive/pre_final_verification/` (26.02 MB) |
| **Pre-Remediation Snapshots Archived** | **45 files** | Preserved in `experiments/archive_pre_remediation/` |
| **Obsolete Active Artifacts Removed** | **32 files** | Cleaned from active `results/figures/` and `results/csv/` |
| **Final Active Verified Figures** | **16 figures** | Standardized, 300.0 DPI, verified against latest code |
| **Final Active Publication Tables** | **4 tables** | Storage bounds & category breakdowns in `results/tables/` |
| **Final Active Metric & Verification CSVs** | **10 files** | Clean flat layout in `results/csv/` |
| **Current Validated Model Checkpoints** | **3 models** | Saved in `results/models/` and `models/` |
| **Artifacts Unverified / Missing** | **0 files** | 100% of active artifacts verified from source scripts |

---

## 3. Directory Layout Before vs. After Cleanup

```
BEFORE CLEANUP (Cluttered & Hierarchical):
results/
├── csv/
│   ├── audit_*.csv (5 files - obsolete column audits)
│   ├── clustering/ (4 files)
│   ├── demand/ (4 files)
│   ├── perishability/ (3 files)
│   └── surplus/ (5 files)
├── figures/
│   ├── fig1_*.png to fig7_*.png (7 uncalibrated EDA figures)
│   ├── demand/ (5 figures)
│   ├── eda/ (4 figures)
│   ├── perishability/ (4 figures)
│   └── surplus/ (6 figures)
├── tables/
│   └── (2 un-prefixed CSVs)
└── models/
    └── (nested by subsystem)

AFTER CLEANUP (Clean, Flat, Standardized, Fully Verified):
results/
├── csv/
│   ├── artifact_manifest.csv
│   ├── final_demand_metrics.csv
│   ├── final_demand_predictions.csv
│   ├── final_foodkeeper_summary.csv
│   ├── final_ml_verification_matrix.csv
│   ├── final_ngo_clustering_metrics.csv
│   ├── final_perishability_metrics.csv
│   ├── final_perishability_predictions.csv
│   ├── final_surplus_metrics.csv
│   └── final_surplus_predictions.csv
├── figures/ (All 300.0 DPI)
│   ├── fig_demand_final_actual_vs_predicted.png
│   ├── fig_demand_final_model_comparison.png
│   ├── fig_demand_final_weekly_profile.png
│   ├── fig_foodkeeper_final_category_boxplots.png
│   ├── fig_foodkeeper_final_storage_comparison.png
│   ├── fig_ngo_final_k_selection.png
│   ├── fig_ngo_final_network_distribution.png
│   ├── fig_ngo_final_spatial_clusters.png
│   ├── fig_perishability_final_actual_vs_predicted.png
│   ├── fig_perishability_final_category_evaluation.png
│   ├── fig_perishability_final_decay_curves.png
│   ├── fig_perishability_final_model_comparison.png
│   ├── fig_perishability_final_ood_evaluation.png
│   ├── fig_surplus_final_actual_vs_predicted.png
│   ├── fig_surplus_final_comparison.png
│   └── fig_surplus_final_feature_importance.png
├── tables/
│   ├── final_foodkeeper_category_summary.csv
│   └── final_foodkeeper_storage_comparison.csv
└── models/
    ├── best_demand_model.joblib
    ├── best_perishability_model.joblib
    └── best_surplus_model.joblib
```

---

## 4. Final Active Artifact Inventory

### Figures (`results/figures/`):
1. `fig_surplus_final_comparison.png`: Pre-Production vs. Operational RMSE & $R^2$ model comparison.
2. `fig_surplus_final_feature_importance.png`: Feature importances in operational surplus prediction (`ordered`: 22.94%, `unsold_lag_1`: 17.17%).
3. `fig_surplus_final_actual_vs_predicted.png`: Out-of-time surplus residual parity scatter.
4. `fig_demand_final_actual_vs_predicted.png`: Rolling 1-day-ahead recursive pastry demand trajectory over 5-month holdout ($R^2 = 0.8267$).
5. `fig_demand_final_model_comparison.png`: Out-of-time demand RMSE and $R^2$ across Ridge, RF, GBDT, XGBoost, and Seasonal Naive.
6. `fig_demand_final_weekly_profile.png`: Day-of-week demand profile and forecast MAE.
7. `fig_ngo_final_spatial_clusters.png`: British National Grid (**EPSG:27700**) metric clustering ($K=4$, Metric Sil = 0.5012).
8. `fig_ngo_final_k_selection.png`: Metric silhouette score vs. cluster count $K \in [2, 8]$.
9. `fig_ngo_final_network_distribution.png`: Welfare charity network distribution (Independent, Trussell Trust, IFAN).
10. `fig_foodkeeper_final_storage_comparison.png`: Median preservation duration by storage mode (Pantry 365d, Refrigerated 7d, Frozen 270d).
11. `fig_foodkeeper_final_category_boxplots.png`: Refrigerated shelf-life distributions across major food categories.
12. `fig_perishability_final_model_comparison.png`: Primary in-distribution RMSE with $\pm 1.5^\circ\text{C}$ sensor noise.
13. `fig_perishability_final_decay_curves.png`: Simulated Arrhenius chemical decay trajectories across 5 food groups.
14. `fig_perishability_final_actual_vs_predicted.png`: Arrhenius RSL parity plot ($R^2 = 0.9990$, MAE = 9.4 min).
15. `fig_perishability_final_category_evaluation.png`: Leave-One-Category-Out (LOCO) generalization error across held-out categories.
16. `fig_perishability_final_ood_evaluation.png`: Thermal extrapolation generalization under unseen heatwave conditions ($> 30^\circ\text{C}$).

---

## 5. Deletion & Retention Integrity Sign-Off
- **Strict Deletion Rule Checked:** No single-copy artifact was deleted. All superseded files reside in `archive/pre_final_verification/`.
- **Raw Data Unmodified:** `data/raw/` (all 6 source datasets) remain 100% pristine and unmodified.
- **Processed Data Unmodified:** Clean CSVs in `data/processed/` remain intact.
- **Manifest Synchronized:** Every item is tracked in `results/csv/artifact_manifest.csv`.

