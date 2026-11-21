# NOURISHNET PHASE C: RESEARCH LIMITATIONS & SCOPE DISCLOSURES
## Methodological Assumptions, Engineering Boundary Conditions, and Future Work

---

### 1. Intellectual Honesty & Research Scope

In accordance with scientific integrity principles and IEEE peer review expectations, this document provides explicit, transparent disclosures regarding the assumptions, theoretical approximations, and empirical boundaries of the Phase C Vehicle Routing Engine (PA-VRP).

---

### 2. Methodological & Computational Boundary Conditions

#### 2.1 Static Road Speeds vs Real-Time Traffic Surges
- **Current Model:** Travel durations and road network metrics are derived from OpenStreetMap's Open Source Routing Machine (OSRM) profile for the Chennai suburban GST road corridor, assuming an effective urban delivery speed of approximately $25.0\text{ km/h}$ and realistic turn penalties.
- **Limitation:** In live metropolitan operations, travel times can fluctuate significantly during peak rush hours (8:30 AM–10:30 AM, 5:30 PM–8:30 PM) or during monsoon downpours.
- **Mitigation in PA-VRP:** The inclusion of a mandatory $60\text{-minute}$ post-handover safety buffer ($\Delta_{\text{safe}}$) and conservative service durations ($15\text{ minutes}$ per stop) provides substantial operational slack absorbing moderate traffic fluctuations.
- **Future Extension:** Integration of live Google Maps Distance Matrix or Mapbox Traffic API for dynamic congestion-aware re-routing when internet infrastructure and commercial funding are available.

#### 2.2 Single Central Depot Architecture
- **Current Model:** All vehicle routes begin and terminate at a single central coordination depot: `DEPOT_01` (SRM Kattankulathur Central Logistics Depot).
- **Limitation:** While highly representative of a university-anchored or district-level food rescue program, scaling across the entire Chennai metropolitan area ($1,189\text{ km}^2$) would require a Multi-Depot Vehicle Routing Problem (MDVRP) formulation with distributed regional micro-hubs (e.g. Tambaram Hub, Guindy Hub, Anna Nagar Hub).
- **Future Extension:** Extending PA-VRP to support multi-depot fleet assignment with flexible vehicle return or overnight staging at donor facilities.

#### 2.3 Deterministic vs Stochastic Remaining Shelf Life (RSL)
- **Current Model:** Remaining shelf life is treated as a deterministic parameter passed from Phase A Arrhenius kinetic models and Phase B PAPS 2.0 allocations, adjusted for elapsed transit time.
- **Limitation:** In physical vehicle transport, ambient temperatures inside un-refrigerated cargo holds may fluctuate (e.g. midday Chennai heat reaching $38^\circ\text{C}$), accelerating microbial degradation beyond standard ambient Arrhenius decay.
- **Future Extension:** Incorporating dynamic temperature IoT logging into the vehicle routing engine to recalculate RSL in real time based on onboard sensor telemetry.

#### 2.4 Discrete-Epoch Dispatching vs Continuous Dynamic Dispatch
- **Current Model:** Vehicle routing is solved in discrete optimization cycles following PAPS 2.0 allocation rounds (e.g., hourly or meal-session batches).
- **Limitation:** If a donor posts an urgent cooked food donation while vehicles are already en route, the current solver does not perform dynamic in-transit diversion or dynamic re-optimization.
- **Future Extension:** Formulating an Online Dynamic VRP with rolling horizon re-optimization where vehicles can be dynamically diverted to urgent nearby donors.

#### 2.5 Fleet Homogeneity & Vehicle Characteristics
- **Current Model:** Fleet vehicles are modeled with homogeneous payload capacities ($250\text{ kg}$) and standard compartment storage.
- **Limitation:** Real rescue operations often deploy a heterogeneous fleet combining small electric two-wheelers/three-wheelers ($30\text{--}100\text{ kg}$) for narrow inner-city alleys with larger commercial vans ($500\text{--}1000\text{ kg}$) for bulk banquet rescue.
- **Future Extension:** Adding multi-compartment temperature-controlled vehicle profiles (dual cold-chain and hot-hold insulated containers).

---

### 3. Summary of Research Integrity Safeguards

To prevent misleading claims in the upcoming IEEE manuscript:
1. All reported distances are explicitly verified as OpenStreetMap road distances rather than uncorrected Euclidean lines.
2. The empirical circuity factor (mean 1.366) is documented as an inherent property of the Chennai road network.
3. The zero perishability violation rate of PA-VRP is attributed to hard mathematical feasibility filtering rather than heuristic luck.
4. No simulated result is presented as physical road sensor data.

