# NourishNet: Target Variable Definitions and Temporal Boundaries (Remediated)

**Institution:** SRM Institute of Science and Technology  
**Project:** NourishNet – An Intelligent, Perishability-Aware and Fairness-Driven Food Rescue and Redistribution System  
**Document Revision:** 2.0.0 (Post-Remediation)  
**Target Publication:** IEEE Conference Paper (< 5 Pages)  

---

## 1. Overview of Experimental Targets
In strict compliance with IEEE research integrity guidelines, every prediction target in NourishNet has a mathematically sound definition, an unambiguous physical unit, and an enforced temporal availability boundary. No post-event or future information is permitted to leak into pre-event forecasts.

---

## 2. Target 1: Food Surplus (`unsold`)
* **Primary Subsystem:** Food Rescue Dispatch & Surplus Overproduction Prediction (Experiment 1)
* **Dataset:** Green-AI Hub Commercial Food Waste Dataset (`data/processed/commercial_food_surplus_clean.csv`)
* **Mathematical Definition:** 
  $$y_{\text{surplus}, t} = \text{Standardized Unsold Units left at store closing on day } t$$
* **Physical Nature & Units:** Standardized (Z-score normalized) volume of unsold food products (pastries/baked items) at store closing. In physical terms, it represents food that was prepared/ordered but not purchased by customers, thereby entering the food rescue/waste stream.
* **Temporal Observation Point:** Measured at the end of the business day ($t_{\text{close}}$) during inventory reconciliation.
* **Intended Prediction Time:** 
  - **Scenario A (Pre-Production Advance Planning):** Morning or evening prior to batch baking ($t-1$ or $t_{\text{morning}}$). Predictor set is strictly constrained to historical lags ($t-1, t-7$), calendar attributes, and 24-hour meteorological forecasts. Planned production `ordered` is **NOT** available.
  - **Scenario B (Operational Staging):** Mid-morning ($t_{\text{bake}}$) after the store manager has entered the daily baking order (`ordered`), but prior to retail customer sales. `ordered` is included as a valid operational predictor.
* **Prohibited Leakage Predictors:** Actual realized sales on day $t$ (`sales_t`) cannot be used as an input feature under either scenario.
* **Missingness Properties:** Total records: 5,142. Valid observations: 3,226 (62.74%). Missing observations: 1,916 (37.26%). Missingness is structural (monitoring was not instituted until July 2022). Missing records are excluded from supervised evaluation to prevent synthetic target hallucination.

---

## 3. Target 2: Retail Daily Demand (`sales`)
* **Primary Subsystem:** Retail Pastry Demand Forecasting (Experiment 2)
* **Dataset:** Green-AI Hub Commercial Food Waste Dataset (`data/processed/commercial_food_surplus_clean.csv`)
* **Mathematical Definition:**
  $$y_{\text{demand}, t} = \text{Standardized Sales Volume realized across day } t$$
* **Physical Nature & Units:** Standardized (Z-score normalized) aggregate customer purchases across the business day.
* **Distinction Note:** This target represents **commercial retail customer demand**, **NOT NGO/welfare recipient demand**. It serves as the baseline for food production planning to minimize initial overproduction.
* **Temporal Observation Point:** Realized continuously throughout day $t$ and finalized at closing.
* **Intended Prediction Time:** Day $t-1$ (24-hour lead time) for supply chain replenishment. Evaluated in rolling 1-day-ahead recursive mode.
* **Valid Predictor Set:** Past sales lags ($t-1, t-2, t-7$), 7-day rolling sales mean, calendar variables, store fixed effects, weather forecast.
* **Prohibited Leakage Predictors:** Future sales ($t+1$), same-day end-of-day surplus (`unsold_t`), and all historical waste lags (`unsold_lag_*`).
* **Missingness Properties:** 0 missing values across all 5,142 store-day records (100% complete).

---

## 4. Target 3: Dynamic Remaining Shelf Life (`remaining_shelf_life_hours`)
* **Primary Subsystem:** Dynamic Perishability Estimation (Experiment 5)
* **Dataset:** Arrhenius Spoilage Kinetics Benchmark (`data/synthetic/dynamic_perishability_kinetics.csv`)
* **Mathematical Definition:**
  $$\text{RSL}(t, T) = \max \left(0, \text{RSL}_0 - \int_0^t k(T(\tau)) d\tau \right)$$
  Where reaction rate follows Arrhenius chemical kinetics:
  $$k(T) = k_{\text{ref}} \exp \left( -\frac{E_a}{R} \left( \frac{1}{T} - \frac{1}{T_{\text{ref}}} \right) \right)$$
* **Physical Nature & Units:** Continuous duration in hours ($h \in [0, 24]$) before food microflora reaches unacceptable bacterial spoilage thresholds under ambient temperature exposure.
* **Secondary Target:** `spoilage_risk_index` $\in [0, 1]$, representing cumulative degradation fraction.
* **Intended Prediction Time:** At food donor handover and continuously during vehicle transit.
* **Valid Predictor Set:** `food_category`, `sensor_ambient_temp_c` ($T \pm 1.5^\circ\text{C}$ noise), `storage_type` (Ambient, Insulated, Refrigerated), `sensor_effective_temp_c` ($T \pm 1.5^\circ\text{C}$ noise), `elapsed_hours`.
* **Prohibited Feature:** `initial_rsl_hours` is **STRICTLY PROHIBITED** as a model feature to prevent trivial closed-form equation memorization.
* **Experimental Integrity Disclosure:** This target is generated via a controlled biophysical numerical simulation. It is used to evaluate machine learning regression fidelity against non-linear thermal decay laws. It is **NOT** claimed as real-world physical IoT biosensor telemetry.

---

## 5. Summary Matrix of Target Operational Boundaries

| Target Variable | Physical Unit | Domain | Prediction Lead Time | Prohibited Features | Missingness Handling |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `unsold` | Normalized Units | Commercial Surplus | Pre-Day or Morning | `sales_t`, Future Lags | Drop unrecorded early store-days (no imputation) |
| `sales` | Normalized Units | Retail Demand | 24 Hours Advance (Rolling 1-Day) | `unsold_t`, `unsold_lag_*`, Future Lags | Complete (0 nulls) |
| `remaining_shelf_life_hours` | Hours ($h$) | Perishability | Handover & In-Transit | `initial_rsl_hours`, Future transit temps | Complete (2,500 simulation profiles) |
