# NourishNet: Machine Learning Modeling Methodology (Remediated)

**Institution:** SRM Institute of Science and Technology  
**Project:** NourishNet – An Intelligent, Perishability-Aware and Fairness-Driven Food Rescue and Redistribution System  
**Document Revision:** 2.0.0 (Post-Remediation)  
**Target Publication:** IEEE Conference Paper (< 5 Pages)  

---

## 1. Methodological Principles & Constraints
The modeling architecture of NourishNet is engineered to be computationally reproducible, mathematically rigorous, and zero-cost:
1. **CPU-First Execution:** All models are trained locally on CPU threads constrained to `n_jobs = 2` (or single-thread for gradient boosters), ensuring zero risk of GPU thermal saturation and preventing memory starvation on the 16 GB workstation.
2. **Strict Chronological Splitting:** For time series (Surplus and Demand), validation and test splits are formed strictly by advancing timeline cutoffs (`2023-07-01`). Training models never observe future calendar periods, future weather, or forward rolling windows.
3. **No Synthetic Target Imputation:** Unobserved historical records (such as pre-July 2022 surplus audits) are isolated from training splits rather than being filled with synthetic averages.
4. **Leakage Prohibition:** Transformers (scalers, one-hot encoders) are strictly fit on the training split `X_train` and applied out-of-fold to `X_test`. In demand forecasting, all waste-derived lag features (`unsold_lag_*`) are strictly excluded.
5. **Metric Spatial Geometry:** Geographic coordinates for welfare clustering are projected to planar metric coordinate reference systems (British National Grid EPSG:27700 for UK data) to prevent anisotropic degree distortion.

---

## 2. Feature Engineering & Temporal Alignment

### Time Series Lags
For store $s$ on day $t$, causal lags are generated strictly backward:
$$\text{sales\_lag\_1}_{s, t} = \text{sales}_{s, t-1}$$
$$\text{sales\_lag\_2}_{s, t} = \text{sales}_{s, t-2}$$
$$\text{sales\_lag\_7}_{s, t} = \text{sales}_{s, t-7}$$
$$\text{sales\_rolling\_7\_mean}_{s, t} = \frac{1}{7} \sum_{k=1}^7 \text{sales}_{s, t-k}$$

In **Experiment 1 (Surplus Prediction)**, past surplus lags are evaluated as operational inputs:
$$\text{unsold\_lag\_1}_{s, t} = \text{unsold}_{s, t-1}$$
$$\text{unsold\_lag\_7}_{s, t} = \text{unsold}_{s, t-7}$$
$$\text{unsold\_rolling\_7\_mean}_{s, t} = \frac{1}{7} \sum_{k=1}^7 \text{unsold}_{s, t-k}$$

In **Experiment 2 (Retail Demand Forecasting)**, all `unsold_*` lags are **STRICTLY EXCLUDED** to maintain causal validity and eliminate target leakage.

### Exogenous Meteorological & Calendar Features
- **Calendar:** Day of week (`day_of_week_num` $\in [0, 6]$), Month (`month` $\in [1, 12]$), Weekend indicator (`is_weekend` $\in \{0, 1\}$), State Holiday, School Holiday, Special Celebration Day.
- **Meteorological:** Maximum temperature ($T_{\text{max}}$), Minimum temperature ($T_{\text{min}}$), 24h Mean temperature ($T_{\text{mean}}$), Sunshine duration in minutes ($S$), Cumulative rainfall in mm ($P$).
- **Store Fixed Effects:** One-hot encoded store binary indicators (`store_0` through `store_8`).

### Dynamic Perishability Observable Feature Set (Exp 5)
- **Sensor Temperatures:** Noisy observed ambient temperature ($T_{\text{ambient}} + \delta$) and effective microclimate temperature ($T_{\text{effective}} + \delta$), where sensor measurement uncertainty $\delta \sim \mathcal{U}(-1.5^\circ\text{C}, +1.5^\circ\text{C})$.
- **Elapsed Duration:** Elapsed time post-preparation ($t \in [0.5, 8.0]$ hours).
- **Categoricals:** Food category dummy indicators (Rice/Curry, Dairy/Paneer, Bakery, Fresh Produce, Meat/Biryani) and Storage container dummy indicators (Insulated Container, Refrigerated Carrier).
- **Strict Exclusion:** `initial_rsl_hours` is **STRICTLY EXCLUDED** from input features to prevent trivial closed-form equation memorization.

---

## 3. Evaluation Metrics Formulation

1. **Mean Absolute Error (MAE):**
   $$\text{MAE} = \frac{1}{N} \sum_{i=1}^N |y_i - \hat{y}_i|$$
2. **Root Mean Squared Error (RMSE):**
   $$\text{RMSE} = \sqrt{\frac{1}{N} \sum_{i=1}^N (y_i - \hat{y}_i)^2}$$
3. **Coefficient of Determination ($R^2$):**
   $$R^2 = 1 - \frac{\sum_{i=1}^N (y_i - \hat{y}_i)^2}{\sum_{i=1}^N (y_i - \bar{y})^2}$$
4. **Weighted Absolute Percentage Error (WAPE):**
   $$\text{WAPE} = \frac{\sum_{i=1}^N |y_i - \hat{y}_i|}{\sum_{i=1}^N |y_i|} \times 100\%$$
   *Note on WAPE vs. MAPE:* Standard MAPE is unstable on Z-score standardized variables that cross zero. WAPE aggregates absolute errors across total volume, providing a robust scale-independent percentage metric.
5. **Metric Silhouette Score:** Evaluated on projected Cartesian distance matrices in kilometers:
   $$s(i) = \frac{b(i) - a(i)}{\max(a(i), b(i))}$$

---

## 4. Candidate Algorithms and Hyperparameters

| Model Identifier | Core Mechanism | Hyperparameter Configuration | Rationale / Strengths |
| :--- | :--- | :--- | :--- |
| **Ridge Regression** | L2-Regularized Linear Model | `alpha = 1.0`, `solver = 'auto'` | Robust linear baseline; avoids collinearity in dense dummy features. |
| **Seasonal Naive** | Rule-Based Time Series | $y_t = y_{t-7}$ (same day last week) | Ground-truth benchmark for retail pastry demand. |
| **Random Forest** | Bootstrap Aggregated Decision Trees | `n_estimators = 100`, `max_depth = 10–12`, `max_features = 'sqrt'`, `n_jobs = 2`, `seed = 42` | Captures non-linear store-weather interactions without overfitting. |
| **Extra Trees** | Extremely Randomized Trees | `n_estimators = 100`, `max_depth = 10`, `max_features = 'sqrt'`, `n_jobs = 2`, `seed = 42` | Highly randomized splits reducing variance on volatile surplus targets. |
| **Gradient Boosting** | Sequential Residual Boosting | `n_estimators = 100`, `max_depth = 4–5`, `learning_rate = 0.08`, `seed = 42` | Minimizes shrinkage-regularized MSE on tabular features. |
| **XGBoost** | Second-Order Gradient Boosting | `n_estimators = 100`, `max_depth = 4–5`, `learning_rate = 0.08`, `n_jobs = 2`, `seed = 42` | Fast histogram-based tree boosting with explicit leaf regularization. |

---

## 5. Experimental Partitioning & Validation Architecture

```
Timeline: August 2021 ──────────────────────── July 2023 ───────────── November 2023
                        [    TRAIN SET    ]               [    TEST SET    ]
Surplus (N=3,226):      2022-07-05 to 2023-06-30          2023-07-01 to 2023-11-30
                        N_train = 2,013 (62.4%)           N_test = 1,213 (37.6%)
Demand  (N=5,142):      2021-08-02 to 2023-06-30          2023-07-01 to 2023-11-30
                        N_train = 3,858 (75.0%)           N_test = 1,284 (25.0%)
```

### Specialized Generalization Protocols (Exp 5):
1. **Leave-One-Category-Out (LOCO):** 5-fold cross-evaluation holding out each food category completely during training and testing exclusively on the held-out category to evaluate zero-shot domain transfer.
2. **Thermal Regime Extrapolation:** Split on ambient temperature threshold ($T \le 30^\circ\text{C}$ vs $T > 30^\circ\text{C}$) to test extrapolation under extreme heatwave microclimates.
