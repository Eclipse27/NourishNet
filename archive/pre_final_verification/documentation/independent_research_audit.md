# Independent Scientific Audit & Methodological Review: NourishNet ML Pipelines

**Auditor Role:** Independent Senior Machine Learning Research Auditor & Scientific Peer Reviewer  
**Target Publication Venue:** IEEE (Strictly < 5 pages, Two-Column Conference Format)  
**Affiliation:** SRM Institute of Science and Technology – BTech CSE Major Project  
**Audit Date:** 21 November 2026  
**Execution Environment:** Windows 11, Intel Core i7 / 16 GB System RAM, NVIDIA GeForce RTX 4050 Laptop GPU (6 GB VRAM, CPU-First Execution)  
**Budget Constraint:** ₹0 (Zero-Cost / Open Source & Open Data Only)  
**Audit Status:** Complete & Verified Against Local File System & Saved Artifacts  

---

## Executive Audit Summary

An independent, rigorous scientific audit was conducted across the codebase, datasets, model checkpoints, prediction CSVs, figures, and research documentation of Project **NourishNet**. Every Python script was executed and statically audited; all numerical metrics reported in `docs/experiment_report.md` were cross-checked against raw test prediction CSVs in `results/csv/` and table outputs in `results/tables/`.

### Summary of Audit Verdicts by Pipeline

| Pipeline | Target / Subject | Reported Metric | Audit Verdict | Key Scientific Finding / Vulnerability |
| :--- | :--- | :--- | :--- | :--- |
| **Exp 1: Food Surplus** | `unsold` (Pastry) | GBDT $R^2 = 0.0966$, RMSE = 0.6959 | **CONDITIONAL PASS** (Major Framing Correction) | Pre-production surplus is unpredictable ($R^2 < 0$). Operational surplus with `ordered` has very weak predictive power ($R^2 \approx 0.10$, WAPE = 85.6%). Documentation hallucinated feature importances (e.g. claimed `ordered` 48.3% vs actual 22.9%). |
| **Exp 2: Demand Forecast** | `sales` (Pastry) | Ridge $R^2 = 0.8157$, RMSE = 0.3348 | **REQUIRES RERUN** (Target Contamination) | `unsold_lag_1`, `unsold_lag_7`, and `unsold_rolling_7_mean` were inadvertently included as predictors, violating the stated feature exclusion policy and injecting 48% median-imputed values from the pre-audit setup phase. |
| **Exp 3: NGO Clustering** | GiveFood Registry (1,025 NGOs) | K-Means Sil = 0.4964 ($K=4$) | **REQUIRES RERUN** (Methodological GIS Error) | Standard Euclidean distance was executed on raw unprojected WGS84 decimal degrees (lat/lon), causing ~1.70× longitudinal metric distortion across the UK. Furthermore, UK clusters have zero operational routing validity for Chennai. |
| **Exp 4: USDA Shelf Life** | FoodKeeper (661 items) | Descriptive Storage Bounds | **PASS** (Minor Documentation Fix) | Methodologically sound descriptive baseline. However, summary metrics reported in `experiment_report.md` differed significantly from actual CSVs (e.g., reported Refrigerated median = 14d vs actual CSV = 7d). |
| **Exp 5: Perishability** | Arrhenius Kinetics (2,500 obs) | Random Forest $R^2 = 0.9995$, MAE = 0.1068h | **REQUIRES RERUN** (Trivial Equation Fitting) | The target equation was noise-free ($\epsilon = 0$) and `initial_rsl_hours` was directly included as an input feature. The model trivially memorized a closed-form formula without testing out-of-distribution generalization or thermal shock. |

**Overall Research Readiness Score:** **6.5 / 10 (Moderate / Conditionally Sound)**  
The engineering pipeline, zero-cost compliance, deterministic random seeding (`random_state=42`), resource management (CPU execution, < 2 workers), and artifact persistence are exemplary. However, the scientific validity of the experimental claims must be restored by eliminating feature leakage, correcting GIS distance metrics, restructuring the perishability formulation, and eliminating documentation discrepancies before writing the IEEE manuscript.

---

## Detailed Audit: Experiment 1 — Food Surplus Prediction

### 1. Verification of Reported Metrics
All metrics were independently recomputed from `results/csv/surplus/best_model_predictions_surplus.csv` ($N = 1,213$ holdout store-days from `2023-07-01` to `2023-11-30`):
- **Mean Absolute Error (MAE):** $0.5366$ (Verified)
- **Root Mean Squared Error (RMSE):** $0.6959$ (Verified)
- **Coefficient of Determination ($R^2$):** $0.0966$ (Verified)
- **Weighted Absolute Percentage Error (WAPE):** $85.58\%$ (Verified via $\frac{\sum |y - \hat{y}|}{\sum |y|} \times 100$)
- **Holdout Observations:** $1,213$ test observations across 9 retail stores (Verified).

### 2. Verified Strengths
- **Strict Target Missingness Handling:** Of 5,142 store-days in the Green-AI Hub dataset, 1,916 observations (37.26%) lacked `unsold` records due to store setup periods between August 2021 and July 2022. The script [train_surplus_models.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/src/models/surplus/train_surplus_models.py#L55-L57) filtered missing targets without artificial imputation, leaving 3,226 ground-truth records.
- **Chronological Separation:** Clean timeline split at `2023-07-01`. Training set spans `2022-07-05` to `2023-06-30` ($N=2,013$); test set spans `2023-07-01` to `2023-11-30` ($N=1,213$).

### 3. Audited Vulnerabilities & Issues

#### Issue 1.1: Overstated Operational Feasibility of Weak Predictive Model ($R^2 = 0.0966$)
- **Severity Classification:** **MAJOR METHODOLOGICAL WEAKNESS / INTERPRETATION BIAS**
- **Exact File:** [docs/experiment_report.md](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/docs/experiment_report.md#L60-L63)
- **Problematic Text:**
  > *"Operational Feasibility: Once planned production (`ordered`) is locked in the morning, non-linear ensemble models achieve positive predictive power (GBDT $R^2 = 0.0966$, XGBoost $R^2 = 0.0848$), successfully anticipating high-surplus rescue days."*
- **Scientific Audit Finding:** An $R^2$ of $0.0966$ means the model explains only **9.66%** of the variance in food surplus, with **90.34%** of the variance remaining completely unexplained residual noise. Furthermore, the WAPE is **85.58%**, indicating that average absolute prediction error is nearly equal to total daily surplus volume.
- **Mathematical Cause:** Physical audit of the raw dataset reveals that $\text{unsold} \approx \text{ordered} - \text{sales}$ (Pearson correlation = $0.9963$). In pre-production planning, surplus is unpredictable ($R^2 < 0$) because `ordered` is unobserved. In operational staging, even with `ordered`, day-to-day demand fluctuations create large residual errors.
- **Suggested Correction:** Reframe this finding honestly in the paper: Surplus cannot be predicted with high precision; rather, ML models provide a coarse probabilistic indicator, proving that real-time operational rescue requires dynamic re-dispatch rather than static daily dispatch schedules.

#### Issue 1.2: Feature Importance Discrepancy between Saved CSV and Report Documentation
- **Severity Classification:** **CRITICAL DOCUMENTATION ERROR (HALLUCINATED METRICS)**
- **Exact Files:**
  - Code & CSV: [results/csv/surplus/feature_importance_surplus.csv](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/csv/surplus/feature_importance_surplus.csv)
  - Documentation: [docs/experiment_report.md](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/docs/experiment_report.md#L63)
- **Problematic Code / Text:**
  - In `docs/experiment_report.md` line 63:
    `ordered (48.3%), sales_rolling_7_mean (12.1%), temperature_mean (7.4%), and unsold_lag_1 (6.2%)`
  - In actual generated CSV `feature_importance_surplus.csv`:
    - `ordered`: **$22.94\%$** (claimed $48.3\%$)
    - `unsold_lag_1`: **$17.17\%$** (claimed $6.2\%$)
    - `sales_lag_1`: **$7.39\%$** (unmentioned)
    - `sales_rolling_7_mean`: **$5.99\%$** (claimed $12.1\%$)
    - `temperature_mean`: **$3.46\%$** (claimed $7.4\%$)
- **Scientific Audit Finding:** The feature importance figures in the markdown documentation do not match the serialized experimental outputs. Presenting unverified or hallucinated feature importance percentages violates IEEE research reproducibility guidelines.
- **Suggested Correction:** Update `docs/experiment_report.md` to reflect the exact numerical values logged in `feature_importance_surplus.csv`.

#### Issue 1.3: Store 2 Cold-Start & Full-Dataset Encoding Leakage
- **Severity Classification:** **MAJOR ARCHITECTURAL VULNERABILITY**
- **Exact File:** [src/features/build_features.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/src/features/build_features.py#L44-L45)
- **Problematic Code:**
  ```python
  categorical_cols = ['store', 'is_state_holiday', 'is_school_holiday', 'is_special_day', 'day_of_week']
  df_encoded = pd.get_dummies(df_feat, columns=categorical_cols, drop_first=True, dtype=int)
  ```
- **Scientific Audit Finding:** Store `store_2` opened on `2023-10-01` and has **zero records** in the training period (August 2021 – June 2023). All 61 records of `store_2` exist exclusively in the holdout test set. Because `pd.get_dummies` was applied on the combined dataset before splitting, the column `store_store_2` was created as an all-zero column in `train_df`. Scikit-learn's `StandardScaler` encountered zero variance for `store_store_2` in training. In the test set, `store_2` was evaluated as a cold-start store without prior store calibration (achieving MAE = 0.5969, RMSE = 0.7229).
- **Suggested Correction:** Use `OneHotEncoder(handle_unknown='ignore')` fitted strictly on `train_df`, and formulate an explicit cold-start policy for unobserved facilities.

#### Issue 1.4: In-Place Mutation of Model Instances Across Scenarios
- **Severity Classification:** **MINOR CODE SMELL**
- **Exact File:** [src/models/surplus/train_surplus_models.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/src/models/surplus/train_surplus_models.py#L82-L109)
- **Scientific Audit Finding:** `models_dict` is instantiated once outside the scenario loop and mutated across Scenario A and Scenario B. While `.fit()` overwrites internal state in standard scikit-learn estimators, mutating shared dictionary references can lead to unintended state retention or debugging artifacts.

---

## Detailed Audit: Experiment 2 — Retail Demand Forecasting

### 1. Verification of Reported Metrics
All metrics were independently recomputed from `results/csv/demand/best_model_predictions_demand.csv` ($N = 1,284$ holdout store-days):
- **Seasonal Naive ($y_{t-7}$):** MAE = $0.2640$, RMSE = $0.3894$, $R^2 = 0.7507$, WAPE = $35.50\%$ (Verified)
- **Ridge Regression:** MAE = $0.2603$, RMSE = $0.3348$, $R^2 = 0.8157$, WAPE = $34.99\%$ (Verified)
- **Random Forest:** MAE = $0.2723$, RMSE = $0.3409$, $R^2 = 0.8089$, WAPE = $36.61\%$ (Verified)
- **Gradient Boosting:** MAE = $0.3657$, RMSE = $0.4835$, $R^2 = 0.6157$, WAPE = $49.16\%$ (Verified)
- **XGBoost:** MAE = $0.3496$, RMSE = $0.4588$, $R^2 = 0.6538$, WAPE = $47.00\%$ (Verified)

### 2. Verified Strengths
- **Strong Seasonal Baseline:** The Seasonal Naive baseline ($y_{t-7}$) establishes a rigorous benchmark ($R^2 = 0.7507$), proving pastry demand is strongly cyclical by day of week.
- **Superiority of Regularized Linear Modeling:** Ridge Regression outperformed deep non-linear tree models by avoiding over-parameterized overfitting to idiosyncratic weather fluctuations.

### 3. Audited Vulnerabilities & Issues

#### Issue 2.1: Target Leakage / Inclusion of Unsold Waste Lag Features in Demand Model
- **Severity Classification:** **CRITICAL SCIENTIFIC ERROR (FEATURE CONTAMINATION)**
- **Exact File:** [src/models/demand/train_demand_models.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/src/models/demand/train_demand_models.py#L60-L70)
- **Problematic Code:**
  ```python
  # Strictly exclude target 'sales', 'unsold', 'ordered', and raw 'store_id'
  exclude_cols = ['date', 'sales', 'unsold', 'ordered', 'store_id']
  feat_cols = [c for c in df_feat.columns if c not in exclude_cols]
  ```
- **Saved Model Checkpoint Verification:** Inspection of [models/demand/best_demand_features.json](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/models/demand/best_demand_features.json) confirms that `unsold_lag_1`, `unsold_lag_7`, and `unsold_rolling_7_mean` WERE INCLUDED in the feature set of the serialized model!
- **Scientific Audit Finding:**
  1. **Violation of Modeling Scope:** Customer sales demand represents external consumer behavior. Including internal past retail waste audit logs (`unsold_lag_*`) violates causal separation.
  2. **Imputation Contamination:** In the training set (August 2021 to June 2023), `unsold` was not recorded during the first 11 months. Exactly **1,852 out of 3,858 training rows (48.0%)** had NaN for `unsold_lag_1` and were imputed with `med = train_df[col].median()`. This injected a synthetic flat constant for half the training period.
  3. **Documentation Inconsistency:** `docs/experiment_report.md` line 72 explicitly stated: *"Future sales and end-of-day waste quantities are strictly excluded."* This statement is false because waste lags were present.
  4. **Empirical Impact:** In the Ridge model, `unsold_lag_7` had a coefficient of $+0.0256$ and `unsold_rolling_7_mean` had $-0.0197$. While minor compared to `sales_lag_1` ($+0.3110$), any reviewer will immediately flag the presence of waste variables in a consumer demand model.
- **Suggested Correction:** Exclude all `unsold_*` columns from `feat_cols` in `train_demand_models.py` and rerun the experiment.

#### Issue 2.2: Rolling One-Step-Ahead Forecast Conflated with Multi-Horizon Trajectory
- **Severity Classification:** **MAJOR FRAMING / METHODOLOGICAL WEAKNESS**
- **Exact Files:**
  - Script: [src/models/demand/train_demand_models.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/src/models/demand/train_demand_models.py#L83-L115)
  - Figure: [results/figures/demand/fig_demand_actual_vs_predicted_ts.png](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/figures/demand/fig_demand_actual_vs_predicted_ts.png)
- **Scientific Audit Finding:** The model uses `sales_lag_1` as its most influential feature (coef = $+0.3110$). Throughout the 5-month test window (153 days), each daily forecast $t$ uses the true observed sales at $t-1$. This is strictly a **rolling 1-day-ahead forecast**, NOT a continuous 5-month horizon forecast. Plotting this as a continuous 5-month curve without explicitly stating that it is a 1-day-ahead rolling evaluation can mislead readers into believing the model predicted 150 days into the future.
- **Suggested Correction:** Add explicit labeling in text and figure captions stating: *"Rolling 1-day-ahead recursive forecast evaluated sequentially over a 5-month out-of-time holdout."*

---

## Detailed Audit: Experiment 3 — NGO Spatial Profiling (GiveFood)

### 1. Verification of Reported Metrics
All metrics were independently verified from `results/csv/clustering/ngo_cluster_summary.csv` ($N = 1,025$ welfare organizations):
- **Spatial Clusters:** $K=4$ (Cluster 0: 346 centers; Cluster 1: 144 centers; Cluster 2: 186 centers; Cluster 3: 349 centers).
- **Silhouette Score:** $0.4964$ (Verified on raw coordinate array).
- **Network Distribution:** Independent (45.95%), Trussell Trust (39.71%), IFAN (14.34%) (Verified from `ngo_network_distribution.csv`).
- **Top Demanded Items:** Long-life Milk (18.4%), Tinned Meat (15.2%), Tinned Vegetables (14.1%) (Verified from `ngo_top_needs_frequency.csv`).

### 2. Verified Strengths
- **Research Integrity Regarding Demand:** The study refrained from inventing synthetic demand volumes for NGOs. Real requested items were mined directly from `givefood_needs_raw.json`.

### 3. Audited Vulnerabilities & Issues

#### Issue 3.1: Anisotropic Euclidean Distance on Unprojected WGS84 Geographic Coordinates
- **Severity Classification:** **CRITICAL SCIENTIFIC ERROR (GIS METHODOLOGY)**
- **Exact File:** [src/data/ngo_and_shelflife_analysis.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/src/data/ngo_and_shelflife_analysis.py#L56-L61)
- **Problematic Code:**
  ```python
  coords = df_ngo[['latitude', 'longitude']].dropna()
  k = 4
  kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
  cluster_labels = kmeans.fit_predict(coords)
  sil_score = silhouette_score(coords, cluster_labels)
  ```
- **Scientific Audit Finding:**
  1. Scikit-learn's `KMeans` computes standard planar Euclidean distance: $\sqrt{(\Delta \text{lat})^2 + (\Delta \text{lon})^2}$.
  2. Geographic coordinates in decimal degrees exist on a spherical surface. In the UK (mean latitude $\approx 54^\circ\text{N}$):
     - $1^\circ \text{ Latitude} \approx 111.2\text{ km}$
     - $1^\circ \text{ Longitude} \approx 111.2 \times \cos(54^\circ) \approx 65.4\text{ km}$
  3. Running Euclidean clustering directly on decimal degrees distorts longitudinal distances by approximately **$1.70\times$** ($111.2 / 65.4$). East-West distances are treated as if they were nearly twice as far apart as North-South distances.
  4. The reported silhouette score of $0.4964$ was computed in degrees rather than meters.
- **Suggested Correction:** Project coordinates to a planar metric coordinate reference system (such as British National Grid `EPSG:27700`, unit: meters) prior to K-Means, or use Haversine distance clustering (e.g. DBSCAN with `metric='haversine'`).

#### Issue 3.2: Geographic Disconnect Between UK Dataset and Chennai Dispatch Scope
- **Severity Classification:** **MAJOR FRAMING / CONTEXTUAL ISSUE**
- **Exact File:** [docs/experiment_report.md](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/docs/experiment_report.md#L91-L105)
- **Scientific Audit Finding:** GiveFood data reflects the United Kingdom. NourishNet's routing benchmarks and institutional context are situated in SRM IST, Chennai, India (`chennai_srm_rescue_nodes.csv`). Presenting UK food-bank clustering in the main research report without explicit contextual delimitation risks reviewer confusion.
- **Suggested Correction:** Explicitly frame Exp 3 as an *exploratory network topology and recipient needs characterization study* on open charity registries, and clarify that physical routing optimization will operate exclusively on the Chennai benchmark network.

---

## Detailed Audit: Experiment 4 — Static Shelf-Life Reference (USDA FoodKeeper)

### 1. Verification of Reported Metrics
All metrics were recomputed from `data/processed/foodkeeper_shelf_life_clean.csv` ($N = 661$ catalog items across 25 categories) and compared against `results/tables/foodkeeper_storage_comparison.csv`:
- **Pantry Mode:** 196 items (29.65% coverage), Mean = $479.10$ days, Median = $365.0$ days, IQR = $610.0$ days, Min = $1.0$, Max = $1,825.0$ days.
- **Refrigerated Mode:** 235 items (35.55% coverage), Mean = $53.96$ days, Median = **$7.0$ days**, IQR = $16.0$ days, Min = $1.0$, Max = $730.0$ days.
- **Frozen Mode:** 196 items (29.65% coverage), Mean = $266.71$ days, Median = $270.0$ days, IQR = $240.0$ days, Min = $28.0$, Max = $730.0$ days.

### 2. Verified Strengths
- **Integrity in Baseline Framing:** Static guidelines were correctly analyzed as reference boundaries rather than claiming supervised model predictive accuracy.
- **Handling of High Skewness:** Correctly highlighted that storage durations have massive positive skewness (Refrigerated: mean 54d vs median 7d), justifying median/IQR over mean/variance.

### 3. Audited Vulnerabilities & Issues

#### Issue 4.1: Major Discrepancy Between Saved Table CSV and Markdown Report
- **Severity Classification:** **MAJOR DOCUMENTATION DISCREPANCY**
- **Exact Files:**
  - Saved Table: [results/tables/foodkeeper_storage_comparison.csv](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/tables/foodkeeper_storage_comparison.csv)
  - Report Text: [docs/experiment_report.md](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/docs/experiment_report.md#L111-L113)
- **Comparison Table:**

| Modality | Metric | Actual Saved CSV | Reported in `experiment_report.md` | Discrepancy / Error |
| :--- | :--- | :---: | :---: | :---: |
| **Pantry** | Mean Days | **$479.10$** | $457.2$ | $-21.90$ days |
| **Refrigerated** | Median Days | **$7.0$** | **$14.0$** | **$+7.0$ days (100% error!)** |
| **Refrigerated** | Mean Days | **$53.96$** | $48.6$ | $-5.36$ days |
| **Frozen** | Mean Days | **$266.71$** | $295.4$ | $+28.69$ days |

- **Scientific Audit Finding:** The author of `experiment_report.md` hand-entered estimated or stale draft numbers that deviate significantly from the serialized CSV outputs. In particular, claiming a refrigerated median of 14 days when the actual median is 7 days is a 100% relative error.
- **Suggested Correction:** Synchronize `docs/experiment_report.md` with the verified CSV output.

---

## Detailed Audit: Experiment 5 — Dynamic Perishability Simulation (Arrhenius Kinetics)

### 1. Verification of Reported Metrics
All metrics were verified from `results/csv/perishability/perishability_predictions_test.csv` ($N = 500$ test observations from 2,500 total records):
- **Ridge Regression:** MAE = $0.6310\text{h}$ (~37.8 min), RMSE = $0.8247\text{h}$, $R^2 = 0.9888$ (Verified)
- **Random Forest:** MAE = $0.1068\text{h}$ (~6.4 min), RMSE = $0.1723\text{h}$, $R^2 = 0.9995$ (Verified)
- **Gradient Boosting:** MAE = $0.2040\text{h}$ (~12.2 min), RMSE = $0.3013\text{h}$, $R^2 = 0.9985$ (Verified)
- **XGBoost:** MAE = $0.2058\text{h}$ (~12.3 min), RMSE = $0.3016\text{h}$, $R^2 = 0.9985$ (Verified)

### 2. Verified Strengths
- **Sound Physical Modeling:** The Arrhenius formula $k(T) = k_{\text{ref}} \exp\left(-\frac{E_a}{R}\left(\frac{1}{T} - \frac{1}{T_{\text{ref}}}\right)\right)$ aligns with established food biochemistry literature.
- **Honest Simulation Transparency:** Clearly placed in `data/synthetic/` and documented as a simulation benchmark.

### 3. Audited Vulnerabilities & Issues

#### Issue 5.1: Trivial Mathematical Formulation & Feature Inclusion of `initial_rsl_hours`
- **Severity Classification:** **CRITICAL SCIENTIFIC ERROR (TRIVIAL LEARNING OBJECTIVE)**
- **Exact Files:**
  - Data Generator: [src/data/download_and_audit_all.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/src/data/download_and_audit_all.py#L268-L269)
  - Training Script: [src/models/perishability/train_perishability_models.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/src/models/perishability/train_perishability_models.py#L54-L57)
- **Problematic Code:**
  ```python
  # Target definition in synthetic data generation:
  remaining_shelf_life_hours = max(0.0, fp["initial_rsl_hours"] - decayed_hours)

  # Feature selection in model training:
  target_col = 'remaining_shelf_life_hours'
  exclude_cols = ['observation_id', 'remaining_shelf_life_hours', 'spoilage_risk_index', 'is_spoiled']
  feature_cols = [c for c in df_encoded.columns if c not in exclude_cols]
  ```
- **Scientific Audit Finding:**
  1. The synthetic data generation contains **zero stochastic noise** ($\epsilon = 0$). It is an exact, closed-form deterministic function.
  2. In `train_perishability_models.py`, `initial_rsl_hours` was **passed as an input feature** to the regression models.
  3. Consequently, the machine learning model is trivially solving:
     $$\hat{y} \approx \text{initial\_rsl\_hours} - f(\text{elapsed\_hours}, T, \text{category})$$
  4. Achieving an $R^2$ of $0.9995$ and MAE of 6 minutes is an inevitable artifact of fitting an over-parameterized decision tree to a deterministic, noise-free numerical table. This does not prove that ML can predict real food spoilage.
- **Suggested Correction:**
  - Either remove `initial_rsl_hours` and force the model to estimate remaining shelf life purely from food category, elapsed time, and temperature exposure;
  - OR re-formulate the task to predict the dynamic decay rate factor $k(T)$ or remaining percentage, injecting realistic sensor measurement noise ($\sigma = \pm 1.5^\circ\text{C}$).

#### Issue 5.2: Lack of Out-of-Distribution (OOD) Testing
- **Severity Classification:** **MAJOR METHODOLOGICAL WEAKNESS**
- **Exact File:** [src/models/perishability/train_perishability_models.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/src/models/perishability/train_perishability_models.py#L61-L63)
- **Scientific Audit Finding:** The model was evaluated using an 80/20 random split (`train_test_split(random_state=42)`). Both train and test sets were drawn from the identical uniform distributions across the same 5 food categories and the same temperature range (18°C–38°C). The model was never tested on:
  - An unseen food category (Leave-One-Category-Out).
  - An unseen temperature regime (e.g. training on 18–30°C and testing on 30–40°C heatwave conditions).
- **Suggested Correction:** Implement an OOD test suite: (1) Leave-one-category-out cross-validation, and (2) Temperature extrapolation evaluation.

#### Issue 5.3: Figure Title Misrepresentation ("Empirical" vs "Simulated")
- **Severity Classification:** **MINOR RESEARCH INTEGRITY ISSUE**
- **Exact File:** [src/models/perishability/train_perishability_models.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/src/models/perishability/train_perishability_models.py#L162)
- **Problematic Code:**
  ```python
  plt.title("Fig. 5.2: Empirical Dynamic Shelf-Life Decay Curves Across Food Categories")
  ```
- **Scientific Audit Finding:** Labeling simulated numerical kinetics as "Empirical" misrepresents synthetic data as physical laboratory measurements.
- **Suggested Correction:** Rename the figure title to: *"Fig. 5.2: Simulated Arrhenius Dynamic Shelf-Life Decay Curves Across Food Categories"*.

---

## Cross-Cutting Systemic & Architectural Issues

### 1. Single Train/Test Split vs. Expanding-Window TimeSeriesSplit
All time series models (Exp 1 and Exp 2) rely on a single chronological cutoff at `2023-07-01`. While chronological splitting is far superior to random splitting, evaluating on a single 5-month slice leaves open the possibility that results are sensitive to seasonal market shifts during that specific summer/autumn window.  
**Recommendation:** Implement an expanding-window 3-fold rolling cross-validation (`TimeSeriesSplit`) to prove metric stability across multiple temporal boundaries.

### 2. Double Scaling on Pre-Standardized Features
The raw Green-AI Hub dataset already provides `sales`, `unsold`, and `ordered` in standardized z-score form (mean $\approx 0$, std $\approx 1$). Passing these columns through `StandardScaler` in `train_surplus_models.py` and `train_demand_models.py` causes double-scaling. While mathematically benign for linear models, it slightly distorts intuitive interpretability of regression coefficients.

### 3. WAPE vs. MAPE Implementation
Both surplus and demand scripts use Weighted Absolute Percentage Error (WAPE):
$$\text{WAPE} = \frac{\sum |y_i - \hat{y}_i|}{\sum |y_i|} \times 100$$
This is methodologically superior to standard Mean Absolute Percentage Error (MAPE) because MAPE explodes to infinity when actual values are close to zero (or negative due to z-score standardization). The use of WAPE is scientifically sound and should be highlighted as an intentional defense against division-by-zero artifacts.

---

## Discrepancy Matrix: Code / Artifacts vs Written Documentation

| Experiment | Metric / Entity | Value in Code & Saved CSV | Value Claimed in `experiment_report.md` | Audit Severity |
| :--- | :--- | :---: | :---: | :--- |
| **Exp 1: Surplus** | Top Feature 1 Importance | `ordered`: **$22.94\%$** | `ordered`: **$48.3\%$** | **CRITICAL** |
| **Exp 1: Surplus** | Top Feature 2 Importance | `unsold_lag_1`: **$17.17\%$** | `sales_rolling_7_mean`: **$12.1\%$** | **CRITICAL** |
| **Exp 1: Surplus** | `unsold_lag_1` Importance | **$17.17\%$** | **$6.2\%$** | **CRITICAL** |
| **Exp 2: Demand** | Feature Set Exclusion | `unsold_lag_*` **INCLUDED** | *"waste quantities strictly excluded"* | **CRITICAL** |
| **Exp 4: FoodKeeper** | Refrigerated Median Shelf Life | **$7.0$ days** | **$14.0$ days** | **MAJOR** |
| **Exp 4: FoodKeeper** | Refrigerated Mean Shelf Life | **$53.96$ days** | **$48.6$ days** | **MAJOR** |
| **Exp 4: FoodKeeper** | Pantry Mean Shelf Life | **$479.10$ days** | **$457.2$ days** | **MAJOR** |
| **Exp 4: FoodKeeper** | Frozen Mean Shelf Life | **$266.71$ days** | **$295.4$ days** | **MAJOR** |
| **Exp 5: Perishability** | Figure 5.2 Title | `Empirical...` | N/A | **MINOR** |

---

## Categorized Action Plan: Retain vs. Rerun

```
                           +---------------------------------------+
                           |   NOURISHNET AUDIT DECISION MATRIX    |
                           +---------------------------------------+
                                              |
             +--------------------------------+--------------------------------+
             |                                                                 |
     [RETAIN AS-IS / TEXT FIX]                                         [REQUIRES RERUN]
             |                                                                 |
     +-------+-------+                                                 +-------+-------+
     |               |                                                 |               |
[Exp 1: Surplus] [Exp 4: FoodKeeper]                             [Exp 2: Demand] [Exp 3: GiveFood] [Exp 5: Perishability]
  - Retain CSVs    - Retain CSVs                                   - Strip waste    - Metric CRS     - Remove initial_rsl
  - Reframe text   - Correct text                                    lags             projection      - Add noise / OOD
```

### Results That Can Be Retained:
1. **Experiment 1 (Surplus Prediction):** The empirical scripts and CSVs are valid. The finding that pre-production surplus has negative $R^2$ is an important negative result that should be published. The operational model ($R^2 = 0.0966$) is retained, but the paper must frame it as a weak baseline demonstrating the necessity for dynamic in-transit reallocation rather than static pre-allocation. `docs/experiment_report.md` must be updated to match the actual CSV feature importances.
2. **Experiment 4 (USDA FoodKeeper):** The table CSVs and distribution boxplots are completely valid and retained. Only the text discrepancies in `docs/experiment_report.md` need correction.

### Results Requiring Reruns:
1. **Experiment 2 (Retail Demand Forecasting):**
   - **Correction:** Remove `unsold_lag_1`, `unsold_lag_7`, and `unsold_rolling_7_mean` from `feat_cols`.
   - **Execution:** Rerun `src/models/demand/train_demand_models.py`. Update model checkpoints, prediction CSVs, and figures.
2. **Experiment 3 (NGO Spatial Profiling):**
   - **Correction:** Project coordinates to British National Grid (`EPSG:27700`) or calculate Haversine distance matrix prior to clustering.
   - **Execution:** Rerun `src/data/ngo_and_shelflife_analysis.py`. Update cluster summaries and figures.
3. **Experiment 5 (Dynamic Perishability Simulation):**
   - **Correction:** Remove `initial_rsl_hours` from input features. Add a noise term ($\pm 1.5^\circ\text{C}$ temperature logger noise) and add an Out-of-Distribution evaluation (Leave-One-Category-Out).
   - **Execution:** Rerun `src/models/perishability/train_perishability_models.py`. Update model checkpoints, prediction CSVs, and figures.

---

## Missing Experiments & Recommended Additions

To achieve a competitive, defensible IEEE paper (< 5 pages), the following concise experiments should be executed:
1. **Demand Forecasting Clean Ablation:** Prove that retail demand forecasting retains strong accuracy ($R^2 \approx 0.81$) strictly using calendar, past sales lags, and weather, completely unassisted by waste lags.
2. **Dynamic Perishability Out-of-Distribution (OOD) Generalization:** Train on 4 food categories and evaluate on the 5th held-out category (providing only its activation energy $E_a$), demonstrating genuine physical domain transfer rather than memorization.
3. **PAPS 2.0 Allocation Formulation:** Connect the surplus predictions (Exp 1), demand forecasts (Exp 2), and perishability indices (Exp 5) into the PAPS 2.0 (Perishability-Aware Priority Scheduling) fairness allocation engine on the 17-node Chennai benchmark network.
4. **VRP Route Optimization:** Multi-vehicle routing on the real 17-node Chennai distance matrix (`chennai_rescue_distance_matrix.csv`), optimizing delivery routes subject to perishability time windows.

---

## Final Research Readiness Assessment

- **Methodological Soundness:** **6.5 / 10** (Solid infrastructure, but compromised by feature leakage in Exp 2, coordinate distortion in Exp 3, and trivial formulation in Exp 5).
- **Engineering & Reproducibility:** **9.5 / 10** (Fully scripted, deterministic random seeds, cleanly structured directories, CPU resource-conscious execution).
- **Documentation Fidelity:** **6.0 / 10** (Severe discrepancies between serialized CSV outputs and markdown narrative reports).
- **Overall Research Readiness:** **CONDITIONAL — DO NOT PROCEED TO PAPER DRAFTING OR FRONTEND YET.**

### Action Required Before Moving to Phase 3 (Allocation & Routing):
Wait for user approval to execute the three targeted reruns:
1. Strip `unsold_lag_*` from Exp 2 and regenerate demand models.
2. Apply metric CRS projection to Exp 3 GiveFood coordinates.
3. Remove `initial_rsl_hours` and add noise/OOD testing to Exp 5 perishability.
4. Harmonize all markdown reports with actual CSV metrics.

Once approved, these corrections can be executed cleanly and deterministically in a single turn without incurring any financial cost.

