# NourishNet: Comprehensive Data Dictionary

**Project Title:** An Intelligent, Perishability-Aware and Fairness-Driven Food Rescue and Redistribution System  
**Institution:** SRM Institute of Science and Technology  
**Document Revision:** 1.0.0 (Foundation Phase)  
**Target Venue:** IEEE Major Project Publication  

---

## Overview
This document specifies the exact schema, semantic definitions, physical units, permissible ranges, and analytical roles for all features across the NourishNet data infrastructure. All datasets are stored in `data/raw/` (immutable raw files), `data/processed/` (cleaned and feature-engineered research files), and `data/synthetic/` (explicitly documented experimental kinetics).

---

## 1. Commercial Food Surplus & Waste Dataset
- **Processed File:** `data/processed/commercial_food_surplus_clean.csv`
- **Source:** Green-AI Hub Mittelstand / BMWi Commercial Food Waste Initiative
- **Granularity:** Daily store-level time series
- **Observations:** 5,142 rows × 18 columns

| Column Name | Data Type | Units / Encoding | Permissible Range | Analytical Role | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `date` | datetime64 | YYYY-MM-DD | 2021-08-02 to 2023-11-30 | Time Index | Observation date of food sales and surplus generation. |
| `store` | string | Categorical (`store_0`–`store_8`) | 9 unique strings | Group / Donor Key | Unique identifier of the retail donor establishment. |
| `is_state_holiday` | string | Categorical | `normal_day`, `holiday` | Feature | Regional state holiday flag indicating potential demand shift. |
| `is_school_holiday`| string | Categorical | `normal_day`, `school_holiday`| Feature | School vacation indicator influencing foot traffic. |
| `is_special_day` | string | Categorical | `normal_day`, `special_day` | Feature | Event or calendar celebration marker. |
| `temperature_max` | float64 | Degrees Celsius (°C) | -5.0 to 38.5 | Feature | Daily peak outdoor ambient temperature. |
| `temperature_min` | float64 | Degrees Celsius (°C) | -12.0 to 26.0 | Feature | Daily minimum outdoor ambient temperature. |
| `temperature_mean`| float64 | Degrees Celsius (°C) | -8.5 to 31.2 | Feature | 24-hour mean outdoor ambient temperature. |
| `sunshine_sum` | int64 | Minutes | 0 to 960 | Feature | Total cumulative sunshine duration per day. |
| `precipitation_sum`| float64 | Millimeters (mm) | 0.0 to 85.0 | Feature | Total daily rainfall / precipitation. |
| `sales` | float64 | Normalized volume | -2.5 to 5.5 | **Target / Feature** | Standardized volume sold (primary food demand indicator). |
| `unsold` | float64 | Normalized volume | -2.0 to 4.8 | **Target (Surplus)** | Standardized volume unsold (**Direct Food Rescue Target**). |
| `ordered` | float64 | Normalized volume | -2.2 to 5.0 | Feature | Planned batch production quantity. |
| `day_of_week` | string | String name | Monday to Sunday | Feature | Day of the week. |
| `day_of_week_num` | int32 | Integer index | 0 (Monday) to 6 (Sunday) | Feature | Cyclical day index for harmonic feature engineering. |
| `month` | int32 | Integer index | 1 to 12 | Feature | Calendar month representing annual seasonality. |
| `year` | int32 | Calendar Year | 2021, 2022, 2023 | Metadata | Longitudinal trend indicator. |
| `is_weekend` | int64 | Binary flag | {0, 1} | Feature | Flag indicating Saturday/Sunday operational patterns. |

---

## 2. USDA FoodKeeper Perishability Reference Database
- **Processed File:** `data/processed/foodkeeper_shelf_life_clean.csv`
- **Source:** USDA FSIS / FoodSafety.gov / Cornell University
- **Granularity:** Product-level reference lookup
- **Observations:** 661 rows × 7 columns

| Column Name | Data Type | Units / Encoding | Permissible Range | Analytical Role | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `item_name` | string | Text name | 473 unique strings | Product Key | Specific commercial or prepared food item name. |
| `category_id` | int64 | Integer identifier | 1 to 25 | Category Key | Taxonomic food category identifier. |
| `category_name` | string | Text descriptor | 25 categories | Feature | High-level food group (e.g., Dairy, Bakery, Meat, Produce). |
| `pantry_shelf_life_days` | float64 | Days | 1.0 to 1,095.0 | Reference / Target | Safe shelf-life in dry ambient storage (~20°C–22°C). |
| `refrigerate_shelf_life_days` | float64 | Days | 1.0 to 365.0 | Reference / Target | Safe shelf-life under standard refrigeration (~4°C). |
| `freeze_shelf_life_days` | float64 | Days | 30.0 to 730.0 | Reference / Target | Safe preservation duration in deep freezer (~ -18°C). |
| `description` | string | Free-form text | 284 unique strings | Metadata | Food state specifications (e.g., opened, unopened, fresh). |

---

## 3. GiveFood Emergency Welfare & NGO Directory
- **Processed File:** `data/processed/foodbank_welfare_centers_clean.csv`
- **Source:** Give Food UK Open Charity Registry
- **Granularity:** Organization-level recipient entity
- **Observations:** 1,025 rows × 22 columns

| Column Name | Data Type | Units / Encoding | Permissible Range | Analytical Role | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `name` | string | Organization name | 1,025 unique names | Recipient ID | Legal name of registered food relief charity or shelter. |
| `slug` | string | URL slug | 1,025 unique slugs | System Key | Canonical slug used in API calls and matching. |
| `country` | string | Country name | England, Scotland, Wales, etc. | Metadata | Geographic jurisdiction. |
| `district` | string | Administrative district | 349 districts | Feature | Urban administrative region. |
| `network` | string | Charity affiliation | `Independent`, `Trussell Trust`, `IFAN` | Feature / Cluster | Organizational network indicating operational capacity. |
| `latt_long` | string | "lat,lon" string | Geographic coordinates | Metadata | Unparsed raw coordinate string. |
| `latitude` | float64 | Decimal degrees | 50.0° to 59.0° N | Spatial Feature | WGS84 latitude coordinate. |
| `longitude` | float64 | Decimal degrees | -8.0° to 1.8° E | Spatial Feature | WGS84 longitude coordinate. |
| `charity_number` | string | Registration ID | Official numeric/string ID | Metadata | Government charity commission registration code. |
| `is_closed` | bool | Boolean flag | False | Filter Key | Operational status indicator (closed entities pruned). |

---

## 4. Chennai & SRM Kattankulathur Rescue Network
- **Processed Files:** `data/processed/chennai_rescue_nodes_clean.csv` & `chennai_rescue_distance_matrix.csv`
- **Source:** NourishNet Ground-Truth Geospatial Survey (SRM IST & Chennai Metropolitan Region)
- **Granularity:** Operational rescue node
- **Observations:** 17 physical locations (1 Depot, 8 Donors, 8 Recipients) + 17×17 Distance Matrix

| Column Name | Data Type | Units / Encoding | Permissible Range | Analytical Role | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `node_id` | string | Alphanumeric key | `DEPOT_01`, `DON_01`–`08`, `REC_01`–`08` | Primary Node Key | Unique identifier for the routing and allocation graph. |
| `name` | string | Facility name | 17 physical locations | Metadata | Real-world designation (e.g., SRM Tech Park Food Court). |
| `node_type` | string | Categorical | `depot`, `donor`, `recipient` | Topology Role | Role in the vehicle dispatch graph. |
| `lat` | float64 | Decimal degrees | 12.7001° to 13.0038° N | Spatial Feature | WGS84 latitude in Chennai metropolitan corridor. |
| `lon` | float64 | Decimal degrees | 79.9864° to 80.1942° E | Spatial Feature | WGS84 longitude in Chennai metropolitan corridor. |
| `capacity_kg` | int64 | Kilograms (kg) | 110 to 2,500 kg | Constraint | Physical batch capacity / maximum holding volume. |
| `priority_weight`| float64 | Unitless scalar | 1.0 to 2.0 | **PAPS 2.0 Weight** | Fairness priority scalar (higher = vulnerable community). |
| `zone` | string | Urban zone name | SRM Campus, Tambaram, etc. | Feature | Geographic sub-cluster for regional dispatch bounds. |

---

## 5. Dynamic Arrhenius Perishability Kinetics (Documented Synthetic Resource)
- **Processed File:** `data/synthetic/dynamic_perishability_kinetics.csv`
- **Source:** Algorithmic simulation based on empirical Arrhenius degradation constants (Labuza et al.)
- **Granularity:** Simulated food batch state under ambient heat profiles
- **Observations:** 2,500 observations × 10 columns

| Column Name | Data Type | Units / Encoding | Permissible Range | Analytical Role | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `observation_id`| string | Alphanumeric | `PERISH_0000`–`2499` | Primary Key | Unique simulation episode identifier. |
| `food_category` | string | 5 categories | Rice/Curry, Dairy, Bakery, Produce, Meat | Feature | Food matrix determining baseline activation energy $E_a$. |
| `ambient_temp_c` | float64 | Degrees Celsius (°C) | 18.0° to 38.0° | Feature | Real-world ambient weather temperature in Chennai. |
| `storage_type` | string | Categorical | `Ambient`, `Insulated`, `Refrigerated` | Feature | Containment modality during transit or holding. |
| `effective_temp_c`| float64 | Degrees Celsius (°C) | 4.0° to 38.0° | Feature | Microclimate temperature reaching the food surface. |
| `elapsed_hours` | float64 | Hours | 0.5 to 8.0 | Feature | Time passed since food preparation / donor dispatch. |
| `initial_rsl_hours`| float64 | Hours | 5.0 to 24.0 | Baseline Constraint | Safe consumption window at standard reference temperature. |
| `remaining_shelf_life_hours`| float64 | Hours | 0.0 to 24.0 | **Primary Target** | Estimated safe remaining shelf-life (**RSL**). |
| `spoilage_risk_index`| float64 | Normalized ratio | 0.0 to 1.0 | **Secondary Target**| Continuous probability/risk index of bacterial spoilage. |
| `is_spoiled` | int64 | Binary indicator | {0, 1} | Classification Target| Hard boundary flag indicating $\text{RSL} = 0$. |

---

## 6. Target Leakage Prevention & Scaling Guidelines
1. **Target Splitting:** Features `unsold` (surplus) and `remaining_shelf_life_hours` (perishability) must be isolated prior to standard scaling or imputation.
2. **Temporal Independence:** Time-series cross-validation on `commercial_food_surplus_clean.csv` must utilize `TimeSeriesSplit(n_splits=5)` or rolling forward-chaining splits. Never shuffle temporal records across training and test folds.
3. **Imputation Safety:** Missing values in `unsold` represent unmeasured operational periods and must not be imputed with mean/median during supervised model evaluation; evaluations must strictly reflect observed ground truth.

