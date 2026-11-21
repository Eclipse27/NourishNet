# NourishNet Research Protocol & Scientific Integrity Charter

## 1. Institutional Context & Project Identity
- **Project Title:** An Intelligent, Perishability-Aware and Fairness-Driven Food Rescue and Redistribution System
- **Short Name:** NourishNet
- **Institution:** SRM Institute of Science and Technology
- **Project Type:** BTech CSE Major Project
- **Target Venue:** IEEE (Strictly < 5 pages, two-column IEEE conference/transaction format)
- **Target Deadline:** November 30, 2026
- **Budgetary Constraint:** Strictly ₹0 (Open Source, Open Access, Local Execution)

---

## 2. Research Vision & Core Objectives
NourishNet solves the socio-technical challenge of food rescue by orchestrating a predictive, perishability-aware, and fairness-constrained pipeline:
1. **Surplus Generation Forecasting:** Predicting daily donor food surplus (volume, food category, preparation time) using historical patterns and calendar features.
2. **NGO Demand Estimation:** Forecasting nutritional and volumetric demand across registered recipient welfare centers.
3. **Dynamic Perishability Estimation:** Modeling remaining shelf-life (RSL) as a function of food classification, storage condition, ambient temperature, and post-preparation elapsed time.
4. **PAPS 2.0 (Priority & Perishability-Aware Sharing):** Allocating surplus to recipient centers maximizing fairness (measured via Gini coefficient, max-min fairness, and deprivation indices) while strictly bounding spoil risk.
5. **Perishability-Constrained Multi-Vehicle Routing:** Solving vehicle routes with tight perishability decay deadlines, travel time variability, and payload capacity.
6. **QR-Based Verification & Traceability:** Physical validation protocol ensuring donation integrity from donor handover to NGO reception.

---

## 3. Hardware & Execution Protocol
Development must respect the local hardware constraints of the development workstation:
- **Processor:** Multi-core CPU
- **RAM:** 16 GB DDR5
- **GPU:** NVIDIA GeForce RTX 4050 Laptop GPU (6 GB VRAM)
- **Storage:** ~476 GB NVMe SSD
- **Operating System:** Windows 11

### Mandatory Execution Rules
1. **CPU-First Paradigm:** All exploratory data analysis, data pre-processing, baseline modeling (Linear, Ridge, Decision Trees, Random Forests) are executed on CPU.
2. **Worker Concurrency Limit:** Restrict concurrency to `max_workers = 2` or `n_jobs = 2`. Avoid `n_jobs = -1` to prevent thermal throttling and memory exhaustion.
3. **Model Training Discipline:** Train one model family at a time. No uncontrolled hyperparameter grid searches; use coarse-to-fine Bayesian or randomized search with bounded iterations (≤ 25 iterations).
4. **GPU Justification:** GPU acceleration is only permissible if neural or iterative gradient boosting tasks exceed 10 minutes on CPU with measured profiling evidence.
5. **Framework Hygiene:** Lightweight libraries first (`numpy`, `pandas`, `scikit-learn`, `scipy`). No heavy frameworks (`torch`, `tensorflow`) without justified experimental necessity.
6. **Seed Preservation:** All pseudo-random processes (splitting, cross-validation, initializations, bootstraps) must explicitly pass `random_state = 42`.

---

## 4. Scientific Integrity & Anti-Fabrication Rules
In strict compliance with IEEE ethical guidelines and institutional major project guidelines:
1. **No Data Fabrication:** Never simulate or invent empirical performance metrics, accuracy values, or target labels.
2. **Truth in Sensor/Telemetry Representation:** If thermal or freshness values are derived from kinetic decay models or literature formulas, they must be explicitly identified as *decay kinetics models* or *synthetic simulations*—never reported as "real physical IoT sensor telemetry" unless physical hardware was actively logged.
3. **Preservation of Raw Data:** `data/raw/` is read-only and immutable. Original datasets must maintain checksums (SHA-256) and source metadata.
4. **Target Leakage Prohibition:** 
   - All feature scalers, encoders, and imputation transformers must be fit solely on the training splits (`X_train`) and applied out-of-fold to validation (`X_val`) and test sets (`X_test`).
   - Temporal splits must strictly respect causality (no future leakage in time series forecasting).
5. **Explicit Separation of Data Types:**
   - `data/raw/`: Authenticated real-world datasets from open repositories, governments, or published research.
   - `data/synthetic/`: Documented algorithmic datasets generated under controlled experimental distributions, with explicit generation code and justification.
   - Cross-evaluation between real and synthetic data must be explicitly reported.
6. **Reproducibility Guarantee:** Every figure, table, and metric appearing in the final IEEE paper must be auto-generatable via a single invocation script reading saved checkpoints in `results/csv/` and `models/`.

---

## 5. Experimental Lifecycle & Metrics
For each modeling and evaluation task, the following protocols apply:

### A. Food Surplus Prediction
- **Input Features:** Donor type (restaurant, banquet hall, corporate cafeteria), meal category, day of week, seasonal/event indicator, ambient temperature, donor capacity.
- **Target Variables:** Surplus quantity (kg or meal units), food category distribution.
- **Evaluation Metrics:** MAE (Mean Absolute Error), RMSE (Root Mean Squared Error), MAPE (Mean Absolute Percentage Error), $R^2$ score.
- **Baselines:** Naive Historical Mean, Ridge Regression, Random Forest Regressor, Gradient Boosting.

### B. NGO Demand Forecasting
- **Input Features:** Recipient capacity, demographic served, day of week, lag-7 demand, lead time, local calendar events.
- **Target Variables:** Daily required meals / volume (kg).
- **Evaluation Metrics:** MAE, RMSE, WAPE (Weighted Absolute Percentage Error).
- **Baselines:** Rolling Average, ARIMA/Exponential Smoothing, ElasticNet, Gradient Boosting.

### C. Dynamic Perishability Modeling
- **Input Features:** Food category (cooked meal, dairy, bakery, produce), initial temperature, ambient temperature history, elapsed hours post-preparation.
- **Target Variables:** Remaining Shelf Life (RSL in hours), Perishability Risk Index $P(t) \in [0, 1]$.
- **Kinetic Validation:** Zero-order and first-order Arrhenius degradation kinetics from empirical food science literature.

### D. Fairness-Aware Allocation (PAPS 2.0)
- **Objective:** Match available surplus $S_i$ with RSL $\tau_i$ to recipient NGOs $R_j$ with demand $D_j$ and urgency priority $w_j$.
- **Fairness Metrics:** Gini Index of satisfaction ratio ($D_{allocated} / D_{requested}$), Jain's Fairness Index, Max-Min Deprivation gap.
- **Efficiency Metrics:** Total spoilage rate (%), total rescued kilograms, unfulfilled demand ratio (%).

### E. Perishability-Aware Routing
- **Objective:** Optimize vehicle dispatch routes such that arrival time $t_{arrive} < \tau_i$ for all picked-up rescue bundles.
- **Metrics:** Total travel distance (km), total rescue travel time (min), perishability deadline violation rate (must be 0%).

