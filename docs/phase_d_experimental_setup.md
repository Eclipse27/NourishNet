# NOURISHNET — PHASE D: EXPERIMENTAL SETUP
## Comprehensive Specification of 10 Operational Scenarios, Baselines, and Hardware Constraints

---

### Executive Summary

Phase D evaluates the end-to-end integrated NourishNet pipeline across 10 diverse operational scenarios designed to stress-test capacity limits, severe food scarcity, high supply abundance, extreme perishability under thermal heat, donor-recipient geographic dispersion, and dynamic road network disruptions.

---

### 1. Hardware and Reproducibility Constraints

- **Platform:** Windows 11 Enterprise (64-bit).
- **Python Environment:** Python 3.13.12 (Isolated `.venv`).
- **CPU Resource Limits:** Strictly CPU-first execution, maximum 2 worker processes.
- **Random Seed:** Fixed deterministically at `42` (`random.seed(42)`, `np.random.seed(42)`).
- **Financial Budget:** Exactly ₹0. No paid APIs, cloud services, or closed infrastructure.

---

### 2. Chennai 17-Node Geospatial Network Topology

All experiments operate on verified real-world coordinates along the Grand Southern Trunk (GST) Road logistics corridor in Chennai, Tamil Nadu, India:

| Node ID | Node Name | Type | Latitude | Longitude | Capacity (kg) | Priority Weight |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`DEPOT_01`** | SRM Kattankulathur Central Logistics Depot | Depot | 12.8230 | 80.0442 | 2,500 kg | 1.0 |
| **`DON_01`** | SRM Tech Park Food Court & Cafeteria | Donor | 12.8230 | 80.0442 | 250 kg | 1.0 |
| **`DON_02`** | SRM Java Green & Campus Diners | Donor | 12.8210 | 80.0410 | 180 kg | 1.0 |
| **`DON_03`** | Potheri Grand Banquet & Buffet Hall | Donor | 12.8250 | 80.0380 | 350 kg | 1.0 |
| **`DON_04`** | Guduvanchery Highway Diner & Caterers | Donor | 12.8450 | 80.0600 | 220 kg | 1.0 |
| **`DON_05`** | Tambaram Convention Center & Dining | Donor | 12.9240 | 80.1280 | 450 kg | 1.0 |
| **`DON_06`** | Maraimalai Nagar Industrial Canteen A | Donor | 12.7950 | 80.0200 | 300 kg | 1.0 |
| **`DON_07`** | Vandalur Restaurant Cluster Hub | Donor | 12.8900 | 80.0800 | 190 kg | 1.0 |
| **`DON_08`** | Chromepet Event Banquet Pavilion | Donor | 12.9510 | 80.1410 | 400 kg | 1.0 |
| **`REC_01`** | Anbagam Rehabilitation & Care Home | Recipient | 12.8400 | 80.0500 | 150 kg | 1.8 |
| **`REC_02`** | Guduvanchery Child Welfare Mission Shelter | Recipient | 12.8500 | 80.0650 | 120 kg | 1.9 |
| **`REC_03`** | Udavum Karangal Community Service Center | Recipient | 12.9200 | 80.1200 | 220 kg | 2.0 |
| **`REC_04`** | Tambaram Senior Citizens Home & Care | Recipient | 12.9300 | 80.1350 | 110 kg | 1.7 |
| **`REC_05`** | Pallavaram Urban Migrant Support Shelter | Recipient | 12.9680 | 80.1500 | 260 kg | 1.9 |
| **`REC_06`** | Singaperumal Koil Rural Slum Welfare Board | Recipient | 12.7650 | 80.0010 | 180 kg | 1.6 |
| **`REC_07`** | Kattankulathur Village Relief Society | Recipient | 12.8180 | 80.0350 | 140 kg | 1.5 |
| **`REC_08`** | St. Thomas Mount Community Free Kitchen | Recipient | 13.0030 | 80.1980 | 320 kg | 2.0 |

---

### 3. Specification of 10 Operational Scenarios

```mermaid
flowchart TD
    subgraph CoreScenarios["Core Operational Regimes"]
        S1["Scenario 1: Normal Operations<br/>(Balanced GST corridor, 4 vans)"]
        S2["Scenario 2: Severe Scarcity<br/>(85kg supply vs 480kg demand)"]
        S3["Scenario 3: Abundant Supply<br/>(1,050kg supply vs 470kg demand)"]
        S4["Scenario 4: High-Priority Demand<br/>(w=2.0 priority shelters vs w=1.1)"]
    end

    subgraph StressScenarios["Physical Stress & Edge Regimes"]
        S5["Scenario 5: Perishable Cooked Meals<br/>(34°C ambient heat, short RSL)"]
        S6["Scenario 6: Storage Bottleneck<br/>(NGO storage capped at 25-35kg)"]
        S7["Scenario 7: Vehicle Capacity Limits<br/>(Constrained fleet payload)"]
        S8["Scenario 8: Geographic Dispersion<br/>(Cross-zone corridor > 25km)"]
        S9["Scenario 9: Road Disruption<br/>(GST road segment severed, detours)"]
        S10["Scenario 10: Corrupt / Invalid Data<br/>(Negative quantities, bounds errors)"]
    end
```

1. **Scenario 1 (Normal Operations):** 6 Donors, 6 NGOs, standard 4-vehicle fleet (250 kg capacity each). Tests baseline operational dispatch.
2. **Scenario 2 (Severe Food Scarcity):** Total supply 85 kg vs total demand 480 kg across 6 charities. Tests PAPS 2.0 equitable deficit sharing.
3. **Scenario 3 (Abundant Food Supply):** All 8 donors providing 1,050 kg vs NGO demand of 470 kg. Tests storage capacity ceilings and excess tracking.
4. **Scenario 4 (High-Priority NGO Demand):** High beneficiary vulnerability shelters (`REC_03`, `REC_08`, weight 2.0) vs lower-priority shelters (weight 1.1). Tests vulnerability-weighted allocation.
5. **Scenario 5 (Perishable Cooked Meals):** Extreme ambient thermal conditions ($34^\circ\text{C}$), cooked food with initial shelf life of only $2.0\text{h}$ to $2.5\text{h}$. Tests dynamic Arrhenius inference and PA-VRP urgency interleaving.
6. **Scenario 6 (Storage Capacity Bottlenecks):** Small community care homes with strictly constrained storage limits ($25\text{kg}$ to $35\text{kg}$). Tests hard storage capping.
7. **Scenario 7 (Vehicle Capacity Limitations):** Small delivery fleet facing demand exceeding vehicle capacity. Verifies capacity violation prevention and unserved tracking.
8. **Scenario 8 (Geographic Dispersion):** Donors in Singaperumal Koil / Maraimalai Nagar ($12.79^\circ\text{N}$) to St. Thomas Mount / Pallavaram ($13.00^\circ\text{N}$) separated by $>25\text{km}$ of urban highway.
9. **Scenario 9 (Road Disruption):** Active obstruction between Guduvanchery (`DON_04`) and Tambaram (`REC_04`). Activates dynamic NetworkX detour routing.
10. **Scenario 10 (Schema Validation Stress Test):** Corrupt input containing negative quantities ($-20\text{kg}$), unverified charities, out-of-bounds coordinates ($95.0^\circ\text{N}$), and invalid vehicle payloads. Tests explicit typed error catches.

---

### 4. Comparative Baseline Pipelines

To isolate and evaluate the true contribution of the proposed architecture, four complete pipelines are benchmarked across Scenarios 1–9:
1. **Proposed Architecture:** Predictive Intelligence (Stage 1) + PAPS 2.0 Fair Allocation (Stage 2) + PA-VRP Routing Engine (Stage 3).
2. **Baseline 1 (FCFS + NN):** First-Come-First-Served Allocation + Nearest Neighbour Greedy Routing.
3. **Baseline 2 (HPF + CW):** Highest-Priority-First Greedy Allocation + Clarke-Wright Savings Routing.
4. **Baseline 3 (Prop + NN):** Pure Proportional Allocation (without perishability-distance friction) + Nearest Neighbour Routing.

---

### 5. Mathematical Evaluation Metrics

- **Jain's Fairness Index:**
  $$J = \frac{\left(\sum_{i=1}^n x_i\right)^2}{n \sum_{i=1}^n x_i^2}, \quad x_i = \frac{\text{fulfilled}_i}{\text{demand}_i}$$
- **Gini Coefficient:** Standard measure of allocation inequality ($0.0 = \text{perfect equality}$).
- **Safe Delivery Quantity (kg):** Total food volume delivered with zero modelled perishability violations.
- **End-to-End Fulfillment Rate (%):**
  $$\text{Fulfillment Rate} = \frac{\text{Safe Delivery (kg)}}{\text{Total Demand (kg)}} \times 100\%$$
- **Modelled Perishability Violations:** Number of shipments delivered with negative safety margin ($t_{\text{delivery}} > RSL_k - 60\text{m}$).

