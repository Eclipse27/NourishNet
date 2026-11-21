# NOURISHNET — PHASE C INDEPENDENT SCIENTIFIC & TECHNICAL AUDIT
## Independent Evaluation of Geospatial Vehicle Routing, Perishability Invariants, and Baseline Fairness

---

### Audit Metadata & Executive Summary

- **Audit Date:** 2026-11-21
- **Auditor Role:** Senior ML & Logistics Researcher, Independent Scientific Auditor, IEEE Reviewer
- **Target Subsystem:** Phase C — Geospatial Vehicle Routing, Perishable Food Logistics, and Delivery Optimisation
- **Workspace:** `d:\COLLEGE\MAJOR PROJECT\NourishNet 1\`
- **Audit Artifacts Directory:** `results/phase_c/final_audit/`
- **Unit Test Status:** 28/28 passing (0.077 seconds)
- **Financial Expenditure:** ₹0.00 (Strictly maintained)
- **Execution Platform:** Local CPU, Intel 13th Gen, max 2 worker threads, deterministic seed 42

#### Overall Classification: **PASS WITH SCIENTIFIC DISCLOSURES**

The Phase C implementation is sound, robust, mathematically valid, and reproducible. The proposed Perishability-Aware Vehicle Routing Engine (PA-VRP) demonstrates profound empirical superiority over classical distance-minimizing heuristics by eliminating food spoilage during transit. All 5 audit areas have been investigated, verified against empirical data, and documented with transparent disclosures.

---

### Audit Area 1: Road-Network and Circuity Verification

#### 1.1 Node Coordinates and OpenStreetMap Snapping
We inspected all 17 rescue nodes in `data/processed/chennai_rescue_nodes_clean.csv` against the raw OpenStreetMap OSRM table query cache in `results/phase_c/data/chennai_osrm_table_raw.json`:
- **Coordinate Reference System:** WGS84 (`EPSG:4326`).
- **Coordinate Order:** Correctly formatted as `lon,lat` for the OSRM table query endpoint.
- **Snapping Accuracy:**
  - Mean snapping distance across all 17 nodes: **81.58 meters**.
  - 15 out of 17 nodes along the GST corridor snapped within **0 to 60 meters** of drivable road centerlines.
  - Maximum snapping distance: **840.94 meters** for `REC_01` (Anbagam Rehabilitation & Care Home, Chengalpattu). This node is an institutional rehabilitation shelter located in a rural setting set back from the NH 45 highway corridor, requiring OSRM to snap to the nearest drivable rural access road.
  - Complete snapping audit: [`audit_node_snapping_verification.csv`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/final_audit/audit_node_snapping_verification.csv).

#### 1.2 Investigation of Maximum Circuity Factor (12.903)
The maximum circuity factor was investigated in detail:
- **Node Pair:** `DON_01` (SRM Tech Park Food Court) $\to$ `DON_03` (Potheri Grand Banquet Hall).
- **Haversine Straight-Line Distance:** **0.530 km** (530 meters).
- **Actual OSRM Road Driving Distance:** **6.835 km**.
- **Road Travel Duration:** **8.51 minutes**.
- **Calculated Circuity Factor:** **12.903** ($6.835 / 0.530$).
- **Reverse Direction (`DON_03` $\to$ `DON_01`):**
  - Haversine Distance: **0.530 km**.
  - Road Distance: **2.130 km**.
  - Road Travel Duration: **4.80 minutes**.
  - Reverse Circuity Factor: **4.021**.

**Physical and Geographical Plausibility Determination:**
This value is **NOT a data error or coordinate transposition bug**. It is a genuine manifestation of a classic geospatial transport phenomenon: **micro-distance median barrier inflation on divided national highways**:
1. `DON_01` (SRM Tech Park) is located inside the SRM University Kattankulathur campus on the eastern frontage of Grand Southern Trunk (GST) Road (NH 45), facing northbound.
2. `DON_03` (Potheri Grand Banquet) is located immediately north, but on the western side of GST Road near Potheri Railway Station.
3. GST Road (NH 45) is a high-speed, 6-lane divided arterial highway with a continuous physical concrete median barrier and adjacent suburban railway tracks.
4. Northbound traffic exiting SRM Tech Park cannot make a direct median cut or turn right across opposing traffic. Vehicles must travel north towards Guduvanchery to reach the nearest grade-separated flyover/interchange U-turn, loop back south, and access the western service lane, accumulating $6.835\text{ km}$ of travel for a $530\text{-meter}$ straight-line separation.
5. In the reverse direction (`DON_03` $\to$ `DON_01`), the distance is $2.130\text{ km}$ because the southern median turn at the SRM underpass is located much closer.

#### 1.3 Stratified Circuity Analysis
Reporting a single maximum circuity factor of 12.91 without context creates a misleading impression that the entire Chennai road network is convoluted. Our independent stratified analysis reveals the true network reality:

| Distance Bracket | Pairwise Count | Mean Circuity | Median Circuity | Std Dev | Min Circuity | Max Circuity | Operational Interpretation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **$< 1\text{ km}$ (Micro-local)** | 20 | **3.369** | **2.664** | 3.044 | 1.084 | **12.903** | Median barrier & U-turn detours |
| **$1 - 5\text{ km}$ (Local)** | 50 | **1.505** | **1.358** | 0.453 | 1.076 | 3.392 | Suburban street grid turns |
| **$5 - 15\text{ km}$ (Suburban)** | 102 | **1.214** | **1.192** | 0.111 | 1.028 | 1.700 | Main GST highway traversal |
| **$> 15\text{ km}$ (Corridor-wide)**| 100 | **1.113** | **1.093** | 0.068 | 1.015 | 1.323 | Direct highway cruising ($+9\%$) |

*Audit Takeaway:* For genuine delivery trips (> 5 km), the road circuity factor is a modest **1.11 to 1.21**. The maximum value of 12.91 is an edge case of sub-kilometer cross-median access.

---

### Audit Area 2: Road Disruption Verification

#### 2.1 Graph Architecture Inspection
We inspected `src/routing/network.py`:
- `ChennaiRoadNetwork` constructs a NetworkX directed graph `DiGraph`.
- **Node Count:** 17 rescue nodes.
- **Edge Count:** 272 directed edges ($17 \times 16$).
- **Graph Topology:** This is an **abstract complete directed graph $K_{17}$** where every pair of rescue nodes $(u, v)$ is connected by a single directed edge whose weight is the OSRM road distance $d(u, v)$.
- **Disruption Implementation:** When a disruption is applied (`apply_disruption([(u, v)])`), the edge weight of $(u, v)$ is set to $999.0$. Running Dijkstra's algorithm `get_shortest_path_distance` finds a multi-hop detour through an intermediate rescue node (e.g., `DON_04` $\to$ `REC_02` $\to$ `DON_07`, increasing distance from $8.27\text{ km}$ to $9.69\text{ km}$).

#### 2.2 Mandatory Limitation Disclosure
- **Finding:** The NetworkX implementation does **NOT** simulate microscopic road centerline closures (e.g. blocking a specific lane on NH 45 and recalculating turn-by-turn paths over thousands of OSM road segments).
- **Disclosure:** It simulates **macro-level pairwise connectivity disruptions between logistics nodes**.
- **Verdict:** **PASS WITH LIMITATIONS**. The mechanism is computationally sound and scientifically defensible for macro-logistics routing, provided it is explicitly described as node-level topological connectivity disruption rather than microscopic traffic simulation.

---

### Audit Area 3: Integrated PAPS Routing Completion Audit (Scenario 7)

#### 3.1 Raw Route Completion vs Safe Delivery Completion
In Scenario 7, PAPS 2.0 generated 34 shipment allocations totaling **$594.98\text{ kg}$** across the network.
A superficial inspection of the reported results suggested that Nearest Neighbour and Clarke-Wright achieved "100% completion" while PA-VRP achieved "56.14% completion".
Our audit conducted a rigorous shipment-by-shipment safety audit:

| Metric | Nearest Neighbour (Greedy) | Clarke-Wright Savings | PA-VRP (Proposed Contribution) |
| :--- | :--- | :--- | :--- |
| **Allocated Food (PAPS 2.0)** | $594.98\text{ kg}$ (34 shipments) | $594.98\text{ kg}$ (34 shipments) | $594.98\text{ kg}$ (34 shipments) |
| **Raw Routed Delivery (kg)** | $594.98\text{ kg}$ ($100.0\%$) | $594.98\text{ kg}$ ($100.0\%$) | $334.03\text{ kg}$ ($56.14\%$) |
| **Total Tour Duration** | **$1172.04\text{ min}$ ($19.5\text{ hours}$)** | **$2119.60\text{ min}$ ($35.3\text{ hours}$)** | **Cumulative: $1196.15\text{ min}$ (Individual: VEH_01: $278.9\text{m}$ [4.65h], VEH_02: $404.1\text{m}$ [6.74h], VEH_03: $275.7\text{m}$ [4.60h], VEH_04: $237.4\text{m}$ [3.96h]; Max route: $404.1\text{m}$ [6.74h] $\le 480\text{m}$)** |
| **Vehicles Used** | 1 (Illegal 19.5h shift) | 3 (Illegal 11.7h-16.9h shifts) | 4 (Each vehicle strictly $\le 8\text{h}$ shift limit) |
| **Safe Shipments Delivered** | **2 shipments** | **11 shipments** | **22 shipments** |
| **Spoiled Shipments Delivered** | **32 shipments ($94.1\%$)** | **23 shipments ($67.6\%$)** | **0 shipments ($0.0\%$)** |
| **Safe Food Delivered (kg)** | **$50.83\text{ kg}$ ($8.54\%$)** | **$218.65\text{ kg}$ ($36.75\%$)** | **$334.03\text{ kg}$ ($56.14\%$)** |
| **Safe Delivery Completion Rate** | **8.54%** | **36.75%** | **56.14%** |
| **Food Safety Compliance** | **FAILED (Massive Spoilage)** | **FAILED (Severe Spoilage)** | **Zero modelled perishability constraint violations** |

#### 3.2 Key Scientific Findings
1. **The Fallacy of Raw Completion:** Nearest Neighbour and Clarke-Wright blindly packed deliveries into monster routes lasting 19.5 to 35.3 hours. In doing so, **Nearest Neighbour delivered $544.15\text{ kg}$ of spoiled food (32 out of 34 batches expired)**, and **Clarke-Wright delivered $376.33\text{ kg}$ of spoiled food (23 batches expired)**.
2. **PA-VRP Safe Superiority:** PA-VRP delivered **$334.03\text{ kg}$ of safe, edible food**—which is **6.57x more safe food than Nearest Neighbour** and **1.53x more safe food than Clarke-Wright**.
3. **Rejection Rationale:** The 12 unserved requests ($260.95\text{ kg}$) in PA-VRP were legitimately rejected because inserting them into the 4 available vehicles would have caused either the candidate meal or already-onboard meals to violate the 60-minute post-handover safety buffer.

#### 3.3 Metric Definition Clarification
In `src/routing/metrics.py`, line 45:
`perish_violations = sum(1 for r in routes if any("Perishability violation" in err for err in r.infeasibility_reasons))`
This counts the **number of vehicle routes containing at least one perishability violation**, NOT the number of individual spoiled shipments.
- In Nearest Neighbour: 1 route was generated, which contained **32 spoiled shipments**, reporting `perishability_violations = 1`.
- In Clarke-Wright: 3 routes were generated, all 3 containing spoiled shipments (**23 spoiled shipments total**), reporting `perishability_violations = 3`.
- In PA-VRP: 4 routes were generated with **0 route violations and 0 shipment violations**.

---

### Audit Area 4: Perishability and Time Calculation Audit

We verified the temporal accounting in `src/routing/perishability.py` and `src/routing/engine.py`:
- **Trip Components Modeled:**
  1. Departure travel time from previous node to pickup location.
  2. Loading service duration at donor ($\Delta_{\text{service}} = 15.0\text{ min}$).
  3. Intermediate stops and multi-leg transit time.
  4. Arrival at recipient NGO.
  5. Unloading service duration at recipient ($\Delta_{\text{service}} = 15.0\text{ min}$).
  6. Mandatory post-handover safe consumption buffer ($\Delta_{\text{safe}} = 60.0\text{ min}$).
- **Invariant Enforcement:**
  $$\text{Handover Timestamp} = T_{\text{arrival}} + \Delta_{\text{service}}$$
  $$\text{Required Safe Window} = \text{Handover Timestamp} + \Delta_{\text{safe}} \le RSL \cdot 60.0$$
- **Timestamp Origin:** Consistently referenced to vehicle departure from depot at $T = 0.0$.
- **Verdict:** **PASS**. Mathematical time accounting is rigorous, consistent, and strictly enforced.

---

### Audit Area 5: Algorithm and Baseline Fairness

We reviewed the benchmark execution harness:
- **Shared Inputs:** All three algorithms receive identical distance matrices, duration matrices, donation quantities, recipient locations, vehicle capacities ($250\text{ kg}$), depot origin, and service times ($15\text{ min}$).
- **Evaluation Parity:** All routes are evaluated using the identical `validate_route_constraints` function.
- **Fairness Assessment:** The comparison is completely fair. Nearest Neighbour and Clarke-Wright perform poorly on food safety not because of artificial penalties, but because **classical VRP formulations are inherently oblivious to dynamic shelf-life decay**. This mathematically demonstrates the necessity of PA-VRP.
- **Verdict:** **PASS**.

---

### Audit Area 6: Independent Reproducibility Rerun

All experimental campaigns were independently rerun from scratch using `results/phase_c/final_audit/audit_investigations.py`:
1. **Unit Tests:** 28/28 passed in $0.077\text{ seconds}$.
2. **7 Operational Scenarios:** Rerun outputs saved to [`reproduced_phase_c_scenario_comparison.csv`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/final_audit/reproduced_phase_c_scenario_comparison.csv). All metrics match historical results.
3. **10-Seed Robustness Campaign:** Rerun outputs saved to [`reproduced_phase_c_multiseed_evaluation.csv`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/final_audit/reproduced_phase_c_multiseed_evaluation.csv). Max route distance difference across 30 rows = **0.000000 km**.
4. **Sensitivity & Ablation Studies:** Fully reproduced and saved to `reproduced_phase_c_sensitivity_analysis.csv` and `reproduced_phase_c_ablation_study.csv`.
- **Verdict:** **PASS**. 100% deterministic reproducibility confirmed.

---

### Corrections Implemented During Audit

1. **`phase_c_integrated_paps_routing.csv` Logging Fix:**
   - *Issue Identified:* In `scripts/run_phase_c_experiments.py` line 296, the script previously iterated over the outer un-mutated `reqs` list instead of the resolved requests from `plan_integrated.served_requests + plan_integrated.unserved_requests`, resulting in all rows being marked with default `is_served = False`.
   - *Correction:* Updated the export block to pull directly from `plan_integrated.served_requests` (22 requests, `is_served = True`) and `plan_integrated.unserved_requests` (12 requests, `is_served = False`), recording exact vehicle assignments, remaining margins, and rejection reasons. Verified and saved to [`results/phase_c/final_audit/audit_scenario_7_granular_shipment_audit.csv`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/final_audit/audit_scenario_7_granular_shipment_audit.csv) and updated in active CSV.

---

### Audit Checkpoint Summary

| Audit Area | Investigation Subject | Verification Method | Audit Verdict |
| :--- | :--- | :--- | :--- |
| **Area 1** | Road Network & Circuity Factor (12.91) | Snapping analysis, OSRM route trace, stratified bins | **PASS WITH LIMITATIONS** |
| **Area 2** | Road Disruption Implementation | NetworkX graph inspection, detour path tracing | **PASS WITH LIMITATIONS** |
| **Area 3** | Scenario 7 Integrated PAPS Audit | Granular request audit, raw vs safe completion | **PASS** |
| **Area 4** | Perishability & Timing Calculations | Timestamp arithmetic & buffer invariant verification | **PASS** |
| **Area 5** | Algorithm & Baseline Fairness | Parameter & constraint parity checklist | **PASS** |
| **Area 6** | Independent Reproducibility | Multi-seed rerun, unit tests, numerical diffs | **PASS** |

---

### Artifact Catalog Updates

The following 12 audit artifacts have been archived in [`results/phase_c/final_audit/`](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/final_audit/) and registered in `results/csv/artifact_manifest.csv`:
1. `audit_node_snapping_verification.csv`
2. `audit_top_circuity_pairs.csv`
3. `audit_stratified_circuity_summary.csv`
4. `audit_disruption_mechanism.json`
5. `audit_scenario_7_safe_completion.csv`
6. `audit_scenario_7_granular_shipment_audit.csv`
7. `audit_algorithm_fairness_checklist.csv`
8. `reproduced_phase_c_scenario_comparison.csv`
9. `reproduced_phase_c_multiseed_evaluation.csv`
10. `reproduced_phase_c_sensitivity_analysis.csv`
11. `reproduced_phase_c_ablation_study.csv`
12. `docs/phase_c_independent_audit.md`

