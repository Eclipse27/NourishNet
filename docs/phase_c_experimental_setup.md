# NOURISHNET PHASE C: EXPERIMENTAL SETUP AND PROTOCOLS
## Benchmark Design, Hardware Specifications, Fleet Parameters, and Scenario Taxonomy

---

### 1. Hardware, Environment and Reproducibility Constraints

All experimental pipelines and benchmarks in Phase C were executed in strict adherence to scientific and operational constraints:
- **Operating System:** Windows 11 Home (x86_64).
- **Execution Platform:** Local CPU execution (Intel 13th Gen Architecture, max 2 CPU worker threads).
- **GPU Acceleration:** Dedicated NVIDIA RTX 4050 Laptop GPU (6 GB VRAM) kept strictly idle for routing to ensure ₹0 cost and general applicability to standard NGO field offices without expensive hardware.
- **Python Environment:** Python 3.13.12 (virtual environment: `.venv`).
- **Core Dependencies:**
  - `networkx` 3.7 (Directed graph construction and disruption rerouting)
  - `ortools` 9.15.6755 (Constraint programming and benchmark compatibility)
  - `numpy` 2.2.5, `pandas` 2.2.3, `scipy` 1.15.2, `matplotlib` 3.10.1
- **Random Seed:** Master deterministic seed $S = 42$. Multi-seed robustness evaluated over $N = 10$ seeds: $\{42, 101, 202, 303, 404, 505, 606, 707, 808, 909\}$.
- **Budget & Commercial Constraints:** ₹0. Zero paid APIs, commercial solvers (e.g., Gurobi, CPLEX), or proprietary web services.

---

### 2. Geospatial Network Architecture (Chennai 17-Node Corridor)

The testbed represents the Grand Southern Trunk (GST) Road corridor in Chennai, Tamil Nadu, spanning from Chengalpattu in the south ($12.7001^\circ\text{N}$) to St. Thomas Mount in the north ($13.0038^\circ\text{N}$):
- **Depot:**
  - `DEPOT_01`: SRM Kattankulathur Central Logistics Depot ($12.8230^\circ\text{N}, 80.0442^\circ\text{E}$), Capacity $2500\text{ kg}$.
- **Donor Nodes (8):**
  - `DON_01`: SRM Tech Park Food Court & Cafeteria (SRM Campus, $250\text{ kg}$)
  - `DON_02`: SRM Java Green & Campus Diners (SRM Campus, $180\text{ kg}$)
  - `DON_03`: Potheri Grand Banquet & Buffet Hall (Potheri, $350\text{ kg}$)
  - `DON_04`: Guduvanchery Highway Diner & Caterers (Guduvanchery, $220\text{ kg}$)
  - `DON_05`: Tambaram Convention Center & Dining (Tambaram, $450\text{ kg}$)
  - `DON_06`: Maraimalai Nagar Industrial Canteen A (Maraimalai Nagar, $300\text{ kg}$)
  - `DON_07`: Vandalur Restaurant Cluster Hub (Vandalur, $190\text{ kg}$)
  - `DON_08`: Chromepet Event Banquet Pavilion (Chromepet, $400\text{ kg}$)
- **Recipient NGO Nodes (8):**
  - `REC_01`: Anbagam Rehabilitation & Care Home (Chengalpattu, $150\text{ kg}$, Priority 1.8)
  - `REC_02`: Guduvanchery Child Welfare Mission Shelter (Guduvanchery, $120\text{ kg}$, Priority 1.9)
  - `REC_03`: Udavum Karangal Community Service Center (Tambaram, $220\text{ kg}$, Priority 2.0)
  - `REC_04`: Tambaram Senior Citizens Home & Care (Tambaram, $110\text{ kg}$, Priority 1.7)
  - `REC_05`: Pallavaram Urban Migrant Support Shelter (Pallavaram, $260\text{ kg}$, Priority 1.9)
  - `REC_06`: Singaperumal Koil Rural Slum Welfare Board (Singaperumal Koil, $180\text{ kg}$, Priority 1.6)
  - `REC_07`: Kattankulathur Village Relief Society (Kattankulathur, $140\text{ kg}$, Priority 1.5)
  - `REC_08`: St. Thomas Mount Community Free Kitchen (St. Thomas Mount, $320\text{ kg}$, Priority 2.0)

Road distances and transit durations were acquired using the OpenStreetMap OSRM routing engine API and cached locally in `results/phase_c/matrices/` to guarantee completely offline, sandboxed reproducibility.

---

### 3. Fleet Configurations & Operational Parameters

| Parameter | Default Value | Sensitivity Range | Unit / Description |
| :--- | :--- | :--- | :--- |
| **Fleet Size ($|\mathcal{V}|$)** | 4 | 2 – 4 | Active light commercial rescue vans |
| **Vehicle Payload ($C_v$)** | 250.0 | 150.0 – 500.0 | kg (Tata Ace / Ashok Leyland Bada Dost EV class) |
| **Cruise Velocity ($v_{\text{avg}}$)** | 25.0 | Fixed (OSRM) | km/h (suburban GST road traffic profile) |
| **Max Driver Shift ($T_{\max}$)** | 8.0 | Fixed | hours per shift (480 minutes) |
| **Service Duration ($\Delta_{\text{service}}$)**| 15.0 | Fixed | minutes (loading/unloading per stop) |
| **Mandatory Safety Buffer ($\Delta_{\text{safe}}$)**| 60.0 | 30.0 – 120.0 | minutes (post-handover consumption buffer) |
| **High Risk Margin Threshold** | 180.0 | Fixed | minutes (3 hours remaining margin) |
| **Distance Cost Weight ($w_{\text{dist}}$)** | 1.0 | 1.0 | Objective trade-off factor |
| **Duration Cost Weight ($w_{\text{dur}}$)** | 0.5 | 0.0 – 0.5 | Objective trade-off factor |
| **Expiry Risk Weight ($w_{\text{risk}}$)** | 2.0 | 0.0 – 2.0 | Objective trade-off factor |
| **Capacity Util Weight ($w_{\text{util}}$)**| 1.5 | 0.0 – 1.5 | Objective trade-off factor |

---

### 4. Taxonomy of the 7 Evaluated Scenarios

1. **Scenario 1: Normal Operations**
   - *Profile:* 6 balanced shipment requests ($435\text{ kg}$ total) representing typical daily rescue along GST Road. Fleet: 4 vehicles of $250\text{ kg}$.
   - *Objective:* Baseline comparison of route distance, vehicle count, and transit duration under nominal road conditions.

2. **Scenario 2: Severe Supply & Vehicle Constraints**
   - *Profile:* Heavy donation volume ($745\text{ kg}$ total across 6 requests), with restricted fleet (only 2 vehicles of limited $180\text{ kg}$ capacity).
   - *Objective:* Stress test vehicle capacity saturation, multi-trip splitting, and rejection mechanics under extreme resource scarcity.

3. **Scenario 3: Perishability Stress**
   - *Profile:* 6 hot cooked meal donations ($405\text{ kg}$ total) with ultra-short remaining shelf life ($RSL = 2.0\text{h} \text{ to } 2.5\text{h}$).
   - *Objective:* Evaluate algorithm ability to prevent transit spoilage while adhering to the mandatory $60\text{-minute}$ safety buffer.

4. **Scenario 4: Geographic Dispersion**
   - *Profile:* 6 requests ($475\text{ kg}$ total) spanning extreme distal points of the corridor (Chengalpattu in the south to St. Thomas Mount in the north, > $30\text{ km}$ apart).
   - *Objective:* Evaluate road circuity penalties, highway cruising efficiency, and spatial tour consolidation.

5. **Scenario 5: High Demand & Multiple Pickups**
   - *Profile:* 8 requests ($400\text{ kg}$ total) engaging all 8 donor facilities across the network.
   - *Objective:* Test vehicle tour consolidation, multi-donor pickup clustering, and interleaved delivery sequencing.

6. **Scenario 6: Road-Network Disruption**
   - *Profile:* Complete arterial blockage on the primary GST road segment between Guduvanchery (`DON_04`) and Vandalur (`DON_07`), simulating severe monsoon flooding or construction detours.
   - *Objective:* Test NetworkX dynamic graph recalculation, detour recovery, and robustness of delivery feasibility.

7. **Scenario 7: Integrated PAPS 2.0 to Routing Pipeline**
   - *Profile:* Unprocessed food batches from 6 donors matched to 7 recipient NGOs via PAPS 2.0 engine ($594.98\text{ kg}$ allocated), bridged to vehicle routing.
   - *Objective:* Demonstrate full end-to-end integration between algorithmic fairness allocation and physical vehicle dispatch.

