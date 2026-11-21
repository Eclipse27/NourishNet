# NourishNet: Phase C Research & Repository Audit

**Phase:** Phase C — Geospatial Vehicle Routing, Perishable Food Logistics & Delivery Optimisation  
**Date:** 21 November 2026  
**Auditor / System Architect:** Senior Machine Learning Researcher & Logistics Systems Engineer  
**Institution:** SRM Institute of Science and Technology – BTech CSE Major Project  
**Target Publication:** IEEE Conference Proceedings (< 5 Pages)  
**Budget Consumed:** ₹0 (Zero-Cost / Open Source Python & Free OpenStreetMap OSRM Routing Service)  

---

## 1. Executive Summary & Purpose

Phase C extends Project NourishNet from predictive intelligence (Phase A) and fair multi-cycle food allocation (Phase B/B+) to **physical logistics and dynamic geospatial vehicle dispatch**. Before implementing the routing engine, this audit was conducted to:
1. Catalog existing reusable datasets, prediction models, and allocation structures.
2. Verify geospatial coordinate systems, node identities, and distance matrices.
3. Identify missing operational inputs (e.g., real fleet sizes, driver shifts, live GPS traces).
4. Establish transparent, defensible research assumptions without fabricating unobserved data.
5. Define the modular software architecture for `src/routing/`.

---

## 2. Inventory of Reusable Components from Phase A, B, and B+

| Subsystem / Phase | Reusable Asset | File Location | How Reused in Phase C |
| :--- | :--- | :--- | :--- |
| **Phase A (Predictive)** | Food Categories Taxonomy | `src/allocation/models.py` | Distinguishes perishability decay rates ($E_a$, baseline shelf lives). |
| **Phase A (Predictive)** | Dynamic Arrhenius Perishability | `data/synthetic/dynamic_perishability_kinetics.csv` | Provides kinetic decay boundaries for hot cooked meals vs. bakery vs. produce. |
| **Phase A (Predictive)** | FoodKeeper Static Baseline | `data/processed/foodkeeper_shelf_life_clean.csv` | Provides upper storage shelf-life limits for pantry and refrigerated items. |
| **Phase A (Predictive)** | Surplus Volatility Findings | `results/csv/final_surplus_metrics.csv` | Informs why routing must dynamically handle unexpected daily supply variations. |
| **Phase B (Allocation)** | PAPS 2.0 Fair Engine | `src/allocation/engine.py` | Supplies allocation pairs $(j, i, x_{ij})$ representing donor-to-recipient demand obligations. |
| **Phase B (Allocation)** | Allocation Interface API | `src/allocation/interface.py` | Direct programmatic interface connecting allocation output to vehicle routing inputs. |
| **Phase B (Allocation)** | Multi-Cycle State History | `results/csv/paps_2_fairness_metrics.csv` | Preserves recipient fulfillment equity across repeated dispatch epochs. |
| **Geospatial Reference** | Chennai 17-Node Network | `data/processed/chennai_rescue_nodes_clean.csv` | Ground-truth coordinates for 1 depot, 8 food donors, and 8 recipient welfare centers. |
| **Geospatial Reference** | Haversine Distance Matrix | `data/processed/chennai_rescue_distance_matrix.csv` | Baseline straight-line distance matrix for comparison against actual road network. |

---

## 3. Geographic Coordinate System & Verified Node Network

### 3.1 Geographic Coordinate System (CRS)
- **Input CRS:** Geographic WGS84 (`EPSG:4326`, Latitude and Longitude in decimal degrees).
- **Projected Metric Plane for Local Distances:** Universal Transverse Mercator (UTM Zone 44N, `EPSG:32644`), covering Chennai, Tamil Nadu, India, ensuring planar metric accuracy without latitude distortion.
- **Road Network Representation:** Acquired via OpenStreetMap (OSM) driving network covering the Southern Chennai metropolitan transit corridor (Latitude $12.70^\circ\text{N} - 13.01^\circ\text{N}$, Longitude $79.98^\circ\text{E} - 80.20^\circ\text{E}$).

### 3.2 Verified Chennai 17-Node Topology
The 17 physical locations established in Phase B represent realistic donor clusters and charity nodes along the Grand Southern Trunk (GST) Road corridor:

```
[North: St. Thomas Mount / Airport]
      │   REC_08: St. Thomas Mount Community Free Kitchen (13.0038, 80.1942)
      │   REC_05: Pallavaram Urban Migrant Shelter (12.9675, 80.1500)
      │   DON_08: Chromepet Event Banquet Pavilion (12.9516, 80.1408)
      │   REC_04: Tambaram Senior Citizens Home (12.9310, 80.1340)
      │   DON_05: Tambaram Convention Center (12.9249, 80.1280)
      │   REC_03: Udavum Karangal Community Center (12.9150, 80.1120)
      │   DON_07: Vandalur Restaurant Hub (12.8912, 80.0815)
      │   REC_02: Guduvanchery Child Welfare Mission (12.8470, 80.0650)
      │   DON_04: Guduvanchery Highway Diner (12.8435, 80.0612)
      │   DON_03: Potheri Grand Banquet Hall (12.8278, 80.0490)
      │   DON_01: SRM Tech Park Food Court (12.8242, 80.0458)
      │   DEPOT_01: SRM Central Logistics Depot (12.8230, 80.0442) [START/END HUB]
      │   DON_02: SRM Java Green Diners (12.8215, 80.0429)
      │   REC_07: Kattankulathur Village Relief (12.8180, 80.0380)
      │   DON_06: Maraimalai Nagar Industrial Canteen (12.7938, 80.0210)
      │   REC_06: Singaperumal Koil Rural Slum Board (12.7632, 80.0035)
      │   REC_01: Anbagam Rehabilitation Home, Chengalpattu (12.7001, 79.9864)
[South: Chengalpattu Outer Ring]
```

---

## 4. Operational Fleet & Vehicle Specifications

In accordance with strict research integrity, **real-world commercial fleet GPS tracks and live telemetry are not present in the open-source repository**. In standard operations, Indian food rescue foundations (such as Robin Hood Army or No Food Waste) deploy a mixed fleet of volunteer two-wheelers, light commercial vehicles (LCVs like Tata Ace), and temperature-controlled vans.

### Standardized Simulated Fleet Specifications:
| Vehicle Class | Payload Capacity ($C_v$) | Storage Modality | Average Velocity ($v_{\text{urban}}$) | Fixed Turnaround / Stop Buffer | Appropriate Mission Profile |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **Class A: Light Rescue Van** | $250.0\text{ kg}$ | Insulated Hot/Cold Boxes | $25.0\text{ km/h}$ | $15\text{ min} \approx 0.25\text{h}$ | Standard multi-stop corridor collection |
| **Class B: Medium Utility Van** | $500.0\text{ kg}$ | Refrigerated Compartment | $22.0\text{ km/h}$ | $20\text{ min} \approx 0.33\text{h}$ | Heavy banquet / convention center pickups |
| **Class C: Rapid Response Bike**| $50.0\text{ kg}$ | Thermal Backpack / Panniers | $30.0\text{ km/h}$ | $10\text{ min} \approx 0.17\text{h}$ | Ultra-perishable hot cooked food dispatch |

---

## 5. Missing Inputs and Transparent Research Assumptions

To maintain scientific defensibility, all assumptions are explicitly documented:
1. **Donor & NGO Operating Hours:** Real operating time-windows (e.g. kitchen cleanup at 14:00–15:30) are modeled as simulated operational windows $[e_i, l_i]$ relative to cycle start time $t=0$.
2. **Road Network Distances vs. Live Traffic:** Road distances and base travel times are acquired from OpenStreetMap (via OSRM). Real-time traffic congestion spikes (e.g. peak GST road delays) are evaluated via controlled scenario perturbations (Scenario 6: Disruption), rather than fabricating fake real-time sensor feeds.
3. **PAPS 2.0 Boundary:** PAPS determines the *allocation quantities* $x_{ij}$. The routing engine takes these pairings and determines the *physical vehicle trajectories*, stops sequence, and timing. If a route cannot deliver an allocated batch before its remaining shelf life expires, the routing engine records it as an **infeasible delivery**, quantifying the gap rather than silently altering PAPS outputs.

---

## 6. Proposed Phase C Modular Software Architecture

```
src/routing/
├── __init__.py                # Package exports
├── models.py                  # Dataclasses: Vehicle, RouteStop, Route, RoutingPlan
├── network.py                 # OpenStreetMap graph construction, NetworkX shortest paths
├── distance_matrix.py         # Road distance & duration matrix loaders & circuity calculations
├── constraints.py             # Capacity, precedence (pickup before delivery), time window, perishability checks
├── metrics.py                 # Routing efficiency, capacity utilization, expiry exposure, completion rates
├── perishability.py           # Arrhenius dynamic decay integration & safe delivery margin evaluation
├── baselines.py               # Baseline 1: Nearest Neighbour; Baseline 2: Clarke-Wright Savings
├── engine.py                  # Proposed Algorithm: Perishability-Aware Vehicle Routing Engine (PA-VRP)
└── interface.py               # Integrated pipeline bridging PAPS 2.0 allocations directly into PA-VRP
```

---

## 7. Audit Sign-Off

- **Phase A Preserved:** 100% intact.
- **Phase B/B+ Preserved:** 100% intact.
- **Readiness for Phase C Implementation:** Approved.

