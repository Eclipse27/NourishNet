# NourishNet: Publication Figure Selection Guide for IEEE Conference Paper

**Target Publication:** IEEE Conference Proceedings  
**Strict Constraint:** Strictly Fewer than 5 Pages (< 5 Pages, Two-Column IEEE Format)  
**Total Active Verified Figures Available:** 16 figures (All Verified 300.0 DPI)  
**Budgeted Visual Space in 4-Page Paper:** Maximum 4 to 5 figures (12–15% total page budget)  

---

## 1. Editorial Strategy for < 5-Page IEEE Constraint
In a strict 4-page IEEE conference paper, figure real-estate is precious. Each figure must:
1. Support a critical scientific claim in the narrative.
2. Be self-contained with informative axis labels, units, and clear legends.
3. Fit within a single column width ($3.5\text{ in} \approx 88.9\text{ mm}$) or a compact two-column banner ($7.16\text{ in} \approx 181.8\text{ mm}$).
4. Not duplicate tabular data already reported in summary tables.

---

## 2. Recommended Primary Figure Portfolio (Top 5 Selected)

The following 5 figures form the core narrative of the predictive research section:

| IEEE Figure # | Active Figure File | Visual Dimensions | Column Format | Core Scientific Claim Proven |
| :---: | :--- | :---: | :---: | :--- |
| **Fig. 1** | *(Architecture / Flowchart)* | Block Diagram | Single Column | Overall system flow: Surplus & Demand ML $\rightarrow$ Dynamic Perishability $\rightarrow$ PAPS 2.0 Fairness Scheduling $\rightarrow$ VRP Dispatch. |
| **Fig. 2** | `fig_demand_final_actual_vs_predicted.png` | $2970 \times 1320$ | Double Column (Top) | **Demand Predictability:** Recursive rolling 1-day pastry demand model achieves $R^2 = 0.8267$ across 5-month holdout, outperforming seasonal naive benchmark ($R^2 = 0.7507$). |
| **Fig. 3** | `fig_surplus_final_comparison.png` | $2670 \times 1320$ | Single Column | **Surplus Unpredictability:** Proves surplus cannot be predicted prior to baking ($R^2 = -0.0286$). Even after production orders are entered, $R^2 = 0.0966$, proving point surplus is noisy residual and justifying dynamic rescue dispatch. |
| **Fig. 4** | `fig_perishability_final_decay_curves.png` | $2468 \times 1320$ | Single Column | **Physical Thermal Sensitivity:** Demonstrates exponential Arrhenius degradation under transit heat; cooked meat and rice decay to $< 1.5\text{h}$ under 35°C ambient heat, whereas static tables assume multi-day stability. |
| **Fig. 5** | `fig_perishability_final_category_evaluation.png` | $2370 \times 1170$ | Single Column | **Generalization Boundary (LOCO):** Demonstrates that generic regression cannot extrapolate to unobserved food categories (Bakery MAE = 18.8h, Meat MAE = 7.7h), proving calibrated category profiles are mandatory. |

---

## 3. Detailed Scientific Rationale & Draft IEEE Captions

### Figure 2: Retail Customer Demand Forecasting Trajectory
- **File:** `results/figures/fig_demand_final_actual_vs_predicted.png`
- **Why Selected:** Serves as the primary success proof for the machine learning engine. It demonstrates that retail consumer demand follows clean weekly cycles that Random Forest ($R^2 = 0.8267$) and Ridge Regression ($R^2 = 0.8163$) capture smoothly across 1,284 unseen holdout store-days.
- **Draft IEEE Caption:**  
  > *Fig. 2. Out-of-time recursive rolling 1-day-ahead pastry demand forecast across a 5-month holdout window (July–November 2023, $N=1,284$). The proposed Random Forest model ($R^2 = 0.8267$, $\text{RMSE} = 0.3247$) consistently outperforms the Seasonal Naive baseline ($R^2 = 0.7507$, $\text{RMSE} = 0.3894$) without food-waste feature contamination.*

### Figure 3: Food Surplus Model Comparison (Pre-Production vs. Operational)
- **File:** `results/figures/fig_surplus_final_comparison.png`
- **Why Selected:** Crucial negative/weak result that provides the fundamental problem statement of food rescue. It proves that food waste is an unforecastable residual between scheduled baking and consumer demand, showing why static pre-allocation fails and dynamic reallocation (PAPS 2.0) is essential.
- **Draft IEEE Caption:**  
  > *Fig. 3. Comparison of out-of-time forecast error across Pre-Production (without `ordered`, $R^2 < 0$) and Operational Staging (with `ordered`, best GBDT $R^2 = 0.0966$, $\text{WAPE} = 85.58\%$). The residual nature of retail surplus demonstrates that point forecasts are noisy, motivating real-time reactive redistribution.*

### Figure 4: Simulated Arrhenius Perishability Decay Curves
- **File:** `results/figures/fig_perishability_final_decay_curves.png`
- **Why Selected:** Connects logistics to food biochemistry. It graphically demonstrates that cooked meals deteriorate non-linearly under ambient temperature exposure, providing the mathematical justification for NourishNet's perishability-aware priority score.
- **Draft IEEE Caption:**  
  > *Fig. 4. Simulated Arrhenius dynamic shelf-life decay curves across five major food categories under variable thermal transit conditions ($N=2,500$). Cooked meat and rice/curry exhibit acute thermal vulnerability ($E_a \ge 65\text{ kJ/mol}$), dropping safe consumption limits from 6 hours to under 1.5 hours in uninsulated transit.*

### Figure 5: Leave-One-Category-Out (LOCO) Generalization
- **File:** `results/figures/fig_perishability_final_category_evaluation.png`
- **Why Selected:** High-integrity scientific validation. It establishes the empirical limitations of machine learning in food science, demonstrating that models trained without category-specific activation energy or baseline duration suffer massive transfer errors (Bakery MAE = 18.8h).
- **Draft IEEE Caption:**  
  > *Fig. 5. Generalization error under Leave-One-Category-Out (LOCO) cross-validation. Zero-shot transfer to held-out food categories produces substantial prediction errors (e.g., 18.8h on bakery items), confirming that dynamic perishability estimation requires explicit food category classification.*

---

## 4. Secondary Figures (Preserved for Extended Thesis / Online Appendix)

The remaining 11 active figures are fully verified and retained for departmental major project reports, presentations, and extended journal versions:

1. `fig_surplus_final_feature_importance.png`: Feature importance bar chart for operational surplus (`ordered`: 22.9%, `unsold_lag_1`: 17.2%). (Substitute for Fig. 3 if tabular comparison is used).
2. `fig_surplus_final_actual_vs_predicted.png`: Parity scatter plot of surplus residuals.
3. `fig_demand_final_model_comparison.png`: RMSE and $R^2$ bar chart across all 5 demand algorithms.
4. `fig_demand_final_weekly_profile.png`: Day-of-week profile illustrating Friday/Saturday volume surges.
5. `fig_ngo_final_spatial_clusters.png`: British National Grid (EPSG:27700) spatial clustering of 1,025 welfare centers ($K=4$, Sil = 0.5012). Useful for the routing formulation section.
6. `fig_ngo_final_k_selection.png`: Metric silhouette score elbow curve across $K \in [2, 8]$.
7. `fig_ngo_final_network_distribution.png`: Welfare charity network distribution bar chart.
8. `fig_foodkeeper_final_storage_comparison.png`: Preservation mode median comparison (Pantry 365d, Refrigerated 7d, Frozen 270d).
9. `fig_foodkeeper_final_category_boxplots.png`: Category-wise refrigerated shelf-life boxplots illustrating extreme positive skewness.
10. `fig_perishability_final_model_comparison.png`: Algorithm comparison bar chart under $\pm 1.5^\circ\text{C}$ sensor uncertainty.
11. `fig_perishability_final_ood_evaluation.png`: Thermal extrapolation bar chart evaluating heatwave regimes ($> 30^\circ\text{C}$, RF MAE = 0.57h).

---

## 5. Layout Recommendations for IEEE Two-Column Format

- **Page 1:** Title, Abstract, Introduction, System Architecture block diagram (Fig. 1).
- **Page 2:** Related Work, Predictive Research Methodology, Demand Time Series (Fig. 2 spanning double column at top).
- **Page 3:** Surplus Volatility (Fig. 3 single column), Table I (Model Performance Metrics), Dynamic Arrhenius Perishability (Fig. 4 single column).
- **Page 4:** Perishability Generalization LOCO (Fig. 5 single column), PAPS 2.0 Dispatch Formulation, Experimental Conclusion, References (strictly under 5 pages).

