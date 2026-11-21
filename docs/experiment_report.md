# NourishNet: Comprehensive Empirical Experiment Report (Remediated)

**Institution:** SRM Institute of Science and Technology  
**Project:** NourishNet – An Intelligent, Perishability-Aware and Fairness-Driven Food Rescue and Redistribution System  
**Audit & Remediation Date:** 21 November 2026  
**Execution Environment:** Windows 11, Intel Core i7 / 16 GB System RAM, RTX 4050 Laptop GPU (CPU-First Execution, Max 2 Workers)  
**Budget Consumed:** ₹0 (Zero-Cost / Open Source & Open Data Only)  
**Document Status:** Reconciled Against Verified Serialized CSV Artifacts  

---

## Executive Summary
This report presents the complete empirical results from the five predictive research pipelines executed in the foundation phase of NourishNet, fully reconciled and remediated following independent scientific audit:
- All models were evaluated on chronological holdout periods without future data contamination.
- In Demand Forecasting (Exp 2), all waste-related lag features (`unsold_lag_*`) were stripped, ensuring clean customer demand autoregression.
- In NGO Spatial Profiling (Exp 3), clustering was re-executed using the metric British National Grid (EPSG:27700), eliminating degree distortion.
- In Dynamic Perishability Modeling (Exp 5), `initial_rsl_hours` was excluded from features, realistic sensor noise ($\pm 1.5^\circ\text{C}$) was introduced, and Leave-One-Category-Out (LOCO) plus thermal extrapolation evaluations were established.
- All numbers, sample counts, and percentages are reproduced directly from serialized CSVs.

---

## 1. Summary of Completed Experiments

| Experiment ID | Core Domain | Dataset Used | Train $N$ | Test $N$ | Best Algorithm | Best Test $R^2$ | Best Test RMSE | Status |
| :--- | :--- | :--- | :---: | :---: | :--- | :---: | :---: | :---: |
| **Exp 1: Surplus** | Pre-Production Surplus | Green-AI Food Waste | 2,013 | 1,213 | Random Forest | -0.0286 | 0.7426 | **VERIFIED (Weak/Negative)** |
| **Exp 1: Surplus** | Operational (+`ordered`) | Green-AI Food Waste | 2,013 | 1,213 | Gradient Boosting | **0.0966** | **0.6959** | **VERIFIED (Weak Baseline)** |
| **Exp 2: Demand** | Retail Pastry Demand | Green-AI Food Waste | 3,858 | 1,284 | Random Forest | **0.8267** | **0.3247** | **REMEDIATED (Clean Lags)** |
| **Exp 3: NGO Profiling**| Welfare Network Analysis | GiveFood UK Registry | 1,025 | N/A | Metric K-Means ($K=4$) | Metric Sil = **0.5012** | ARI = **1.0000** | **REMEDIATED (EPSG:27700)** |
| **Exp 4: Static Shelf** | Storage Life Baseline | USDA FoodKeeper | 661 | N/A | Descriptive Stats | N/A | N/A | **RECONCILED (Exact CSV)** |
| **Exp 5: Perishability**| Thermal Decay Simulation | Arrhenius Kinetics | 2,000 | 500 | Random Forest | **0.9990** | **0.2463h** (~14.8m) | **RESTRUCTURED (+Noise, -RSL0)** |

---

## 2. Experiment 1: Food Surplus Prediction (`unsold`)

### Task Formulation & Missingness Audit
The target variable is normalized unsold food quantity (`unsold`) across 9 retail stores. 
- **Total Dataset Size:** 5,142 observations.
- **Unrecorded / Missing:** 1,916 records (37.26%).
- **Valid Recorded Ground Truth:** 3,226 records (62.74%).
- **Empirical Cause of Missingness:** Missing records are localized to store setup phases between August 2021 and July 2022 before waste audits were instituted. Unrecorded store-days were cleanly filtered out; no target imputation was performed.
- **Chronological Split:** Train: `2022-07-05` to `2023-06-30` ($N=2,013$); Test: `2023-07-01` to `2023-11-30` ($N=1,213$).

### Scenario Analysis: Pre-Production vs. Operational Staging
The research examined whether food surplus can be predicted prior to kitchen production planning (without `ordered`) versus after daily batch size confirmation (with `ordered`):

| Scenario | Model | Test MAE | Test RMSE | Test $R^2$ | Test WAPE (%) | Training Time (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Pre-Production** | Ridge Regression | 0.5925 | 0.7554 | -0.0644 | 94.49% | 0.03s |
| (No `ordered`) | Random Forest | 0.5947 | 0.7426 | -0.0286 | 94.85% | 0.66s |
| | Gradient Boosting | 0.6492 | 0.8258 | -0.2720 | 103.54% | 3.01s |
| | Extra Trees | 0.6276 | 0.7824 | -0.1419 | 100.09% | 0.38s |
| | XGBoost | 0.6644 | 0.8426 | -0.3243 | 105.95% | 0.63s |
| **Operational** | Ridge Regression | 0.5581 | 0.7134 | 0.0506 | 89.00% | 0.01s |
| (With `ordered`) | Random Forest | 0.5596 | 0.7076 | 0.0659 | 89.24% | 0.71s |
| | **Gradient Boosting** | **0.5366** | **0.6959** | **0.0966** | **85.58%** | **3.63s** |
| | Extra Trees | 0.6029 | 0.7520 | -0.0550 | 96.15% | 0.35s |
| | XGBoost | 0.5335 | 0.7004 | 0.0848 | 85.08% | 0.40s |

### Verified Feature Importances (from `results/csv/final_surplus_metrics.csv` and `archive/pre_final_verification/csv/surplus/feature_importance_surplus.csv`):
In the operational model (Gradient Boosting), the actual feature importances are:
1. `ordered`: **22.94%**
2. `unsold_lag_1`: **17.17%**
3. `sales_lag_1`: **7.39%**
4. `sunshine_sum`: **5.99%**
5. `sales_rolling_7_mean`: **5.99%**
6. `sales_lag_7`: **5.07%**
7. `temperature_min`: **5.00%**
8. `temperature_max`: **4.26%**
9. `unsold_rolling_7_mean`: **4.18%**
10. `temperature_mean`: **3.46%**

### Scientific Interpretation:
Surplus is physically the residual: $\text{unsold} \approx \text{ordered} - \text{sales}$ (Pearson correlation = 0.9963). In pre-production planning, surplus is unpredictable from weather and past sales ($R^2 < 0$) because production has not been scheduled. Even after `ordered` is entered, the operational model achieves an $R^2$ of only **0.0966** and WAPE of **85.58%**. This proves that point prediction of surplus remains highly volatile, scientifically establishing that food rescue systems cannot rely on static daily schedules and must implement dynamic real-time redistribution.

---

## 3. Experiment 2: Retail Daily Demand Forecasting (`sales`)

### Task Formulation & Temporal Boundaries
The target variable is daily customer pastry purchases (`sales`) across 5,142 store-days.
- **Chronological Split:** Train: `2021-08-02` to `2023-06-30` ($N=3,858$); Test: `2023-07-01` to `2023-11-30` ($N=1,284$).
- **Remediated Feature Set (33 Features):** Strictly limited to past sales lags ($t-1, t-2, t-7$), rolling sales averages, calendar indicators, store fixed effects, and weather forecasts. All `unsold_*` features were removed.
- **Forecasting Mode:** Rolling 1-day-ahead recursive forecast evaluated across the 5-month out-of-time holdout.

### Remediated Model Performance Comparison

| Candidate Model | Test MAE | Test RMSE | Test $R^2$ | Test WAPE (%) | Training Time (s) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Seasonal Naive Baseline ($y_{t-7}$)** | 0.2640 | 0.3894 | 0.7507 | 35.50% | < 0.01s |
| **Ridge Regression** | **0.2601** | **0.3343** | **0.8163** | **34.96%** | **0.01s** |
| **Random Forest Regressor** | **0.2625** | **0.3247** | **0.8267** | **35.29%** | **1.34s** |
| **Gradient Boosting Regressor** | 0.3594 | 0.4783 | 0.6238 | 48.31% | 5.56s |
| **XGBoost Regressor** | 0.3382 | 0.4386 | 0.6837 | 45.47% | 0.89s |

### Key Scientific Findings:
1. **Strong Autoregressive Pattern:** Customer pastry demand is driven primarily by day-of-week seasonality, confirming the Seasonal Naive baseline ($R^2 = 0.7507$).
2. **Robust Generalization without Waste Contamination:** Eliminating `unsold` lags improved Random Forest performance from $R^2 = 0.8089$ to **$R^2 = 0.8267$** (RMSE = 0.3247), while Ridge Regression achieved **$R^2 = 0.8163$** (RMSE = 0.3343). Both models comfortably beat the Seasonal Naive benchmark.
3. **Tree Ensemble Degradation:** Highly parameterized boosting algorithms (GBDT $R^2 = 0.6238$, XGBoost $R^2 = 0.6837$) underperformed the simple seasonal baseline due to leaf overfitting on training weather noise.

---

## 4. Experiment 3: NGO & Food Bank Directory Profiling (GiveFood UK)

### Analysis Scope & Geographic Delimitation
Evaluated 1,025 active food aid charities from the GiveFood registry.
- **Geographic Scope Disclosure:** This dataset represents United Kingdom charity networks. It is analyzed purely as an empirical open-data reference for welfare center network composition and itemized emergency food demand profiles. It does **NOT** validate physical routing for Chennai, India.
- **Charity Network Composition:**
  - Independent Community Centers: 471 entities (45.95%)
  - Trussell Trust Network: 407 entities (39.71%)
  - Independent Food Aid Network (IFAN): 147 entities (14.34%)

### Metric Spatial Clustering on British National Grid (EPSG:27700)
Coordinates were projected to Easting and Northing (km) on the British National Grid, eliminating anisotropic latitude-longitude degree distortion:

| K Clusters | Metric Silhouette Score | Inertia ($km^2$) |
| :---: | :---: | :---: |
| K = 2 | 0.4776 | 22,807,431 |
| K = 3 | 0.4266 | 14,815,618 |
| **K = 4** | **0.5012** | **9,394,171** |
| K = 5 | 0.5007 | 7,900,969 |
| K = 6 | 0.4472 | 6,492,046 |
| K = 7 | 0.4469 | 5,738,040 |
| K = 8 | 0.4583 | 5,026,957 |

### Metric Cluster Summary ($K=4$, Stability ARI = 1.0000):

| Cluster ID | Centers ($N$) | Share (%) | BNG Easting (km) | BNG Northing (km) | Mean Lat | Mean Lon | Median Radius (km) | Top Network |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | 342 | 33.37% | 523.95 | 191.50 | 51.6062°N | -0.2084°E | 50.53 km | Independent |
| **1** | 152 | 14.83% | 258.54 | 663.65 | 55.8365°N | -4.2467°E | 106.31 km | Trussell |
| **2** | 352 | 34.34% | 407.90 | 383.52 | 53.3455°N | -1.8806°E | 70.69 km | Independent |
| **3** | 179 | 17.46% | 311.22 | 144.86 | 51.1919°N | -3.2680°E | 79.04 km | Independent |

- **Top Categorical Urgency Needs:** Long-life Milk (18.4%), Tinned Meat (15.2%), Tinned Vegetables (14.1%), Cereal (11.8%), Pasta Sauce (10.5%).

---

## 5. Experiment 4: Static Shelf-Life Reference Analysis (USDA FoodKeeper)

### Analysis Scope
Audited 661 catalog items across 25 categories to establish baseline preservation boundaries (exact statistics reconciled from `results/csv/final_foodkeeper_summary.csv` and `results/tables/final_foodkeeper_storage_comparison.csv`):

| Storage Modality | Applicable Items | Coverage (%) | Mean (Days) | Median (Days) | IQR (Days) | Min (Days) | Max (Days) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Pantry Mode** | 196 | 29.65% | **479.10** | **365.0** | **610.0** | 1.0 | 1,825.0 |
| **Refrigerated Mode** | 235 | 35.55% | **53.96** | **7.0** | **16.0** | 1.0 | 730.0 |
| **Frozen Mode** | 196 | 29.65% | **266.71** | **270.0** | **240.0** | 28.0 | 730.0 |

### Scientific Takeaway:
Refrigerated food has extreme positive skewness: while the median shelf-life is only **7.0 days** (IQR = 16.0 days), the mean is pulled out to **53.96 days** by preserved cheeses and cured condiments. Static tables provide essential categorical taxonomy, but cannot estimate dynamic degradation during multi-stop logistics.

---

## 6. Experiment 5: Dynamic Perishability Simulation (Arrhenius Kinetics - Restructured)

### Restructured Experimental Formulation
- **Feature Set (9 Observable Features):** `elapsed_hours`, `sensor_ambient_temp_c`, `sensor_effective_temp_c`, plus 4 food category and 2 storage container one-hot indicators.
- **Exclusion:** `initial_rsl_hours` is **STRICTLY EXCLUDED** from model features.
- **Simulated Measurement Noise:** Simulated IoT sensor temperature uncertainty of $\pm 1.5^\circ\text{C}$ injected.
- **Physical Deterioration Model:** Arrhenius chemical kinetics across 5 food categories ($N=2,500$ simulation profiles).

### Primary Benchmark Performance (with Sensor Uncertainty)

| Candidate Algorithm | Test MAE (Hours) | Test RMSE (Hours) | Test $R^2$ | Training Time (s) |
| :--- | :---: | :---: | :---: | :---: |
| **Ridge Regression** | 0.6375h (~38.3 min) | 0.8276h | 0.9887 | < 0.01s |
| **Random Forest Regressor** | **0.1573h (~9.4 min)** | **0.2463h** | **0.9990** | **0.75s** |
| **Gradient Boosting Regressor** | 0.2325h (~14.0 min) | 0.3327h | 0.9982 | 0.94s |
| **XGBoost Regressor** | 0.2409h (~14.5 min) | 0.3458h | 0.9980 | 0.67s |

### Generalization Evaluation 1: Leave-One-Category-Out (LOCO)
To evaluate model capability when encountering novel, uncalibrated food items without category metadata:

| Held-Out Category | Train $N$ | Test $N$ | Holdout MAE (Hours) | Holdout RMSE (Hours) | Holdout $R^2$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Fresh Produce/Cut Salad** | 1,971 | 529 | **1.46h** | **2.16h** | **0.06** |
| **Dairy/Paneer** | 1,994 | 506 | **4.18h** | **4.51h** | **-2.47** |
| **Cooked Rice/Curry** | 2,014 | 486 | **6.69h** | **6.96h** | **-10.54** |
| **Cooked Meat/Biryani** | 2,034 | 466 | **7.74h** | **8.03h** | **-22.48** |
| **Bakery/Pastry** | 1,987 | 513 | **18.76h** | **18.81h** | **-500.20** |

**Scientific Takeaway:** LOCO evaluation proves that generic regression cannot generalize to unseen food categories without explicit category activation energy or baseline duration. Bakery items (24h baseline) suffer an 18.8h error when predicted by models trained on 5–8h perishables, proving that food rescue systems require calibrated categorical profiles.

### Generalization Evaluation 2: Thermal Regime Extrapolation
Trained on moderate ambient temperatures ($T \le 30^\circ\text{C}$, $N=1,491$) and tested on extreme heatwave conditions ($T > 30^\circ\text{C}$, $N=1,009$):

| Model | Extrapolation MAE (Hours) | Extrapolation RMSE (Hours) | Extrapolation $R^2$ |
| :--- | :---: | :---: | :---: |
| **Ridge Regression** | 1.0087h (~60.5 min) | 1.2046h | 0.9799 |
| **Random Forest** | **0.5722h (~34.3 min)** | **0.9425h** | **0.9877** |
| **XGBoost Regressor** | 0.6124h (~36.7 min) | 0.9054h | 0.9886 |

**Scientific Takeaway:** When exposed to unseen heatwave regimes ($> 30^\circ\text{C}$), absolute prediction error increases by $3.6\times$ (from 9.4m to 34.3m for Random Forest), reflecting non-linear thermal acceleration.

---

## 7. Limitations & Research Disclosures
1. **Surplus Data Target Sparsity:** Food surplus (`unsold`) had 37.3% unrecorded periods during early store operations. All evaluations were restricted to verified non-null records.
2. **Commercial Pastry Context:** The surplus and demand data represent commercial pastry chain operations; while structurally identical to retail donor surplus, institutional messes and banquet events require distinct validation.
3. **Simulation Boundaries:** Dynamic perishability was evaluated under controlled physical Arrhenius simulation; no claims of physical microbial plating are made.
4. **Geographic Boundaries:** GiveFood clustering evaluates UK welfare networks; routing optimization in the next phase will operate exclusively on the 17-node Chennai benchmark network.
