# NOURISHNET — PHASE C FINAL VALIDATION & RESEARCH REPORT
## Geospatial Vehicle Routing, Perishable Food Logistics and Delivery Optimisation

---

### Executive Sign-Off & Status Summary

| Project Subsystem | Phase Status | Scientific Verification Status | Budget Spent |
| :--- | :--- | :--- | :--- |
| **Phase A: Predictive Intelligence** | Completed | 100% Verified & Locked | ₹0 |
| **Phase B: PAPS 2.0 Allocation Engine**| Completed | 100% Verified & Locked | ₹0 |
| **Phase B+: PAPS 2.0 Scientific Validation**| Completed | 100% Verified & Locked | ₹0 |
| **Phase C: Geospatial Vehicle Routing**| **COMPLETED** | **100% Verified, Tested & Audited** | **₹0** |

---

### 1. Phase C Objective Accomplishment

The primary goal of Phase C was to design, implement, experimentally evaluate, and document a scientifically defensible, perishability-aware geospatial vehicle routing engine for the NourishNet food rescue ecosystem.

#### Completed Deliverables:
1. **Mathematical Problem Formulation:**
   - Formalized as a **Vehicle Routing Problem with Pickups, Deliveries, Capacity Constraints, and Perishability (VRPPD-CP)**.
   - Fully documented in [`docs/phase_c_problem_formulation.md`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/docs/phase_c_problem_formulation.md).
2. **Geospatial Road Network & Empirical Matrices:**
   - Modeled across 17 empirical Chennai rescue nodes along the Grand Southern Trunk (GST) Road corridor.
   - Extracted and locally cached OpenStreetMap road distance ($17 \times 17$) and travel duration ($17 \times 17$) matrices via OSRM.
   - Quantified road network circuity against straight-line Haversine: **mean circuity factor = 1.366**, median = 1.166, max = 12.91.
   - Documented in [`docs/phase_c_geospatial_network.md`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/docs/phase_c_geospatial_network.md).
3. **Core Modular Implementation (`src/routing/`):**
   - `models.py`: Data models for `RouteStop`, `Vehicle`, `ShipmentRequest`, `VehicleRoute`, `RoutingPlan`.
   - `distance_matrix.py`: `DistanceMatrixManager` loading OSRM road matrices with fallback.
   - `network.py`: `ChennaiRoadNetwork` using NetworkX directed graph with road disruption simulation.
   - `perishability.py`: `PerishabilityEvaluator` enforcing post-handover safety buffer $\Delta_{\text{safe}} = 60\text{ min}$.
   - `constraints.py`: Comprehensive validation of continuity, capacity, precedence, and perishability invariants.
   - `metrics.py`: Standardized metrics calculation (distance, duration, completion %, expiry risk %, violations).
   - `baselines.py`: Nearest Neighbour (Greedy) and adapted Clarke-Wright Savings algorithms.
   - `engine.py`: Proposed Perishability-Aware Vehicle Routing Engine (PA-VRP) with urgency-indexed ranking and interleaved insertion.
   - `interface.py`: Seamless bridge converting PAPS 2.0 allocations into executable vehicle shipment requests.
4. **Experimental Benchmarking (`scripts/run_phase_c_experiments.py`):**
   - 7 mandatory operational scenarios evaluated across Nearest Neighbour, Clarke-Wright, and PA-VRP.
   - Multi-seed evaluation across $N = 10$ independent random seeds.
   - Sensitivity analysis on vehicle payload capacity ($150\text{--}500\text{ kg}$) and safety buffers ($30\text{--}120\text{ min}$).
   - Modular ablation study dissecting the contribution of urgency indexing and multi-objective optimization.
   - 6 high-resolution publication figures generated at 300 DPI in [`results/phase_c/figures/`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/figures/).
5. **Rigorous Unit Test Suite:**
   - 28 test cases across `tests/` passing with 100% success in $0.081\text{ seconds}$, verifying route continuity, capacity enforcement, precedence constraints, perishability guardrails, and PAPS integration.

---

### 2. Summary of Empirical Results

#### 2.1 Performance Across 7 Operational Scenarios

```
Scenario Comparison Overview (PA-VRP vs Baselines):
+-----------------------------------+--------------------+--------------------+-----------------------------------------------------+
| Scenario                          | Nearest Neighbour  | Clarke-Wright      | PA-VRP (Proposed)                                   |
+-----------------------------------+--------------------+--------------------+-----------------------------------------------------+
| S1: Normal Operations             | 1 Perish Violation | 1 Perish Violation | Zero modelled perishability constraint violations   |
| S2: Severe Vehicle Constraints    | 1 Perish Violation | 38.9% Completion   | Zero modelled perishability constraint violations   |
| S3: Perishability Stress (Cooked) | 1 Perish Violation | 2 Perish Violations| Zero modelled perishability constraint violations   |
| S4: Geographic Dispersion         | 1 Perish Violation | 0 Violations       | Zero modelled perishability constraint violations   |
| S5: Multiple Pickups              | 1 Perish Violation | 1 Perish Violation | Zero modelled perishability constraint violations   |
| S6: Road Disruption (Detour)      | 1 Perish Violation | 0 Violations       | Zero modelled perishability constraint violations   |
| S7: Integrated PAPS 2.0 to Routing| 1 Perish Violation | 3 Perish Violations| Zero modelled perishability constraint violations   |
+-----------------------------------+--------------------+--------------------+-----------------------------------------------------+
```

- **Scenario 7 Shift Feasibility Verification:**
  - `VEH_01`: $278.9\text{ min}$ ($4.65\text{ hours}$), 12 stops, $37.7\text{ kg}$ max load.
  - `VEH_02`: $404.1\text{ min}$ ($6.74\text{ hours}$), 16 stops, $85.0\text{ kg}$ max load.
  - `VEH_03`: $275.7\text{ min}$ ($4.60\text{ hours}$), 12 stops, $16.1\text{ kg}$ max load.
  - `VEH_04`: $237.4\text{ min}$ ($3.96\text{ hours}$), 12 stops, $41.3\text{ kg}$ max load.
  - **Maximum individual vehicle route duration:** **$404.1\text{ min}$ ($6.74\text{ hours}$)**, strictly within the $8.0\text{-hour}$ ($480\text{-minute}$) legal driver shift constraint. Each vehicle remains within the eight-hour shift limit individually without inferring from averages.

#### 2.2 Multi-Seed Robustness ($N = 10$ Seeds)

- **Nearest Neighbour:** Exhibits a $100\%$ failure rate on food safety ($1.0 \pm 0.0$ perishability violations per run).
- **Clarke-Wright:** Exhibits a $60\%$ failure rate on food safety ($0.6 \pm 0.52$ perishability violations per run).
- **PA-VRP (Proposed):** Achieves **100% zero-violation compliance across all 10 independent seeds** ($0.0 \pm 0.0$ violations) while maintaining a $100\%$ delivery completion rate for feasible shipments.
- Mean solver execution time: $77.87 \pm 25.10\text{ ms}$ on local CPU, satisfying real-time field dispatch requirements.

---

### 3. Verification of 300 DPI Publication Figures

All 6 figures comply with IEEE 2-column formatting standards:

1. [`fig_phase_c_network_topology.png`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/figures/fig_phase_c_network_topology.png): Geospatial map of the Chennai 17-node GST corridor depicting the SRM Kattankulathur central depot, 8 donation nodes, and 8 recipient care shelters.
2. [`fig_phase_c_distance_circuity_comparison.png`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/figures/fig_phase_c_distance_circuity_comparison.png): Pairwise scatter plot of Haversine vs OpenStreetMap road distance and histogram of circuity factors (mean 1.366).
3. [`fig_phase_c_example_vehicle_routes.png`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/figures/fig_phase_c_example_vehicle_routes.png): Geospatial trace of vehicle tours showing interleaved pickup and delivery stops with numbered stop sequences.
4. [`fig_phase_c_algorithm_distance_time_comparison.png`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/figures/fig_phase_c_algorithm_distance_time_comparison.png): Comparative bar charts of total distance (km) and tour duration (min) across all 7 scenarios.
5. [`fig_phase_c_capacity_perishability_tradeoff.png`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/figures/fig_phase_c_capacity_perishability_tradeoff.png): Trade-off analysis showing delivery completion rate (%) and expiry risk exposure (%) across scenarios.
6. [`fig_phase_c_disruption_resilience.png`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/figures/fig_phase_c_disruption_resilience.png): Operational resilience comparison showing detour distance/time increases while preserving the 0-violation safety invariant.

---

### 4. Integrity and Non-Regression Guarantee

1. **Phase A Preservation:** All Phase A model checkpoints (`best_demand_model.joblib`, `best_surplus_model.joblib`, `best_perishability_model.joblib`), metric CSVs, figures, and historical archives remain completely untouched.
2. **Phase B & B+ Preservation:** All Phase B PAPS 2.0 algorithms, test suites, and validation CSVs remain completely intact and continue to pass 100% of unit tests.
3. **Budget Compliance:** ₹0. All road networks were acquired from open public APIs; all solvers were built from scratch or standard open-source libraries.
4. **Hardware Compliance:** 100% executed on local CPU; max 2 threads; no GPU overhead.

---

### 5. Transition to Phase D

Phase C is complete, empirically validated, and fully documented.
Per strict instructions, no code for Phase D (system integration, web API / UI, or IEEE paper authoring) has been created.
We are ready for user inspection and formal Phase C approval.

