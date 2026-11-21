# NOURISHNET — PHASE D: INTEGRATION METHODOLOGY
## End-to-End Algorithmic Integration, Interface Bridges, and Constraint Propagation

---

### Executive Summary

Phase D bridges three independently developed and scientifically verified research components into a continuous, real-time dispatching pipeline. This document specifies the mathematical translation, interface transformations, and constraint-propagation rules governing Stage 1 (Predictive Intelligence), Stage 2 (PAPS 2.0 Fair Allocation), and Stage 3 (PA-VRP Geospatial Vehicle Routing).

---

### 1. Stage 1 to Stage 2 Translation Mechanics

Stage 1 transforms raw scenario inputs and environmental features into calibrated operational parameters for fair allocation:

```mermaid
flowchart LR
    subgraph RawInputs["Raw Scenario Inputs"]
        D_in["DonorInput<br/>(Category, Storage, Temp, Elapsed)"]
        N_in["NGOInput<br/>(Reported Demand, Storage Limits)"]
    end

    subgraph Stage1["Stage 1: Predictive Inference"]
        P_RSL["Arrhenius RSL Predictor<br/>R² = 0.9990 (Synthetic)"]
        P_Surplus["Commercial Surplus Predictor<br/>R² = 0.0966, RMSE = 0.6959 (Real)"]
        P_Demand["Retail Demand Predictor<br/>R² = 0.8267 (Real)"]
    end

    subgraph Stage2Entities["Stage 2 Domain Entities"]
        DON["Donation Object<br/>• quantity_kg<br/>• remaining_shelf_life_hours"]
        NGO_obj["NGO Object<br/>• daily_demand_kg<br/>• remaining_storage_capacity_kg"]
    end

    D_in --> P_RSL --> DON
    D_in --> P_Surplus --> DON
    N_in --> P_Demand --> NGO_obj
    N_in --> NGO_obj
```

#### 1.1 Remaining Shelf Life (RSL) Calibration
For any food donation $j$ of category $c$ stored in container $s$ under ambient temperature $T_{\text{amb}}$ with elapsed time $t_{\text{elapsed}}$, the predicted remaining shelf life is inferred via:
$$\widehat{RSL}_j = f_{\text{Arrhenius}}\left(t_{\text{elapsed}}, T_{\text{sensor, amb}}, T_{\text{sensor, eff}}, \mathbf{x}_{\text{category}}, \mathbf{x}_{\text{storage}}\right)$$
where $T_{\text{sensor, eff}}$ incorporates thermal container attenuation:
$$T_{\text{eff}} = \begin{cases}
\max\left(4.0, 4.0 + 0.05 \cdot (T_{\text{amb}} - 4.0)\right) & \text{if } s = \text{"Refrigerated Carrier"} \\
\max\left(18.0, T_{\text{amb}} - 6.0\right) & \text{if } s = \text{"Insulated Container"} \\
T_{\text{amb}} & \text{if } s = \text{"Ambient Storage"}
\end{cases}$$
The resulting $\widehat{RSL}_j$ is bounded to $[0.5\text{h}, 720.0\text{h}]$ and supplied to PAPS 2.0.

#### 1.2 NGO Demand & Storage Netting
For each recipient organization $i$:
$$\text{Net Demand}_i = \max\left(0.0, \text{Demand}_i - \text{Inventory}_i\right)$$
$$\text{Net Storage Capacity}_i = \max\left(0.0, \text{StorageCapacity}_i - \text{Inventory}_i\right)$$

---

### 2. Stage 2 Allocation to Stage 3 Routing Bridge

PAPS 2.0 outputs a set of discrete allocation records $A = \{(j, i, q_{ji}, \widehat{RSL}_j)\}$. The interface bridge (`bridge_paps_to_routing_requests`) filters rejected or non-positive allocations and transforms valid pairings into physical transportation requests:

```mermaid
flowchart TD
    AR["PAPS 2.0 Allocation Result<br/>Allocations: {Donation j → NGO i, q_ji, RSL_j}"]
    Filt{"Filter Invariant:<br/>q_ji > 0 AND Reason == NONE?"}
    Drop["Omit / Log Rejection Reason"]
    Req["Synthesize ShipmentRequest:<br/>• request_id: SHIP_xxx<br/>• origin: Donor Node (lat, lon)<br/>• destination: NGO Node (lat, lon)<br/>• quantity_kg: q_ji<br/>• remaining_shelf_life_hours: RSL_j<br/>• safety_buffer: 1.0 hr (60 min)"]

    AR --> Filt
    Filt -- No --> Drop
    Filt -- Yes --> Req
```

Each generated `ShipmentRequest` encapsulates:
- Complete origin coordinates (donor location) and destination coordinates (NGO location).
- Parcel weight $q_{ji}$ in kilograms.
- Dynamic remaining shelf life $\widehat{RSL}_j$.
- Mandatory safety buffer $t_{\text{buffer}} = 1.0\text{ hour}$ ($60\text{ minutes}$).

---

### 3. Stage 3 Routing Optimization & Precedence Invariants

The PA-VRP routing engine constructs multi-stop delivery tours starting and ending at the central logistics depot (`DEPOT_01`).

#### 3.1 Perishability Urgency Prioritization
Shipment requests are sorted descending by urgency index:
$$U_k = \left(\frac{1}{\max(0.5, \widehat{RSL}_k)}\right) \cdot \left(1.0 + \frac{d(\text{donor}_k, \text{recipient}_k)}{25.0}\right)$$
Ultra-perishable cooked meals ($RSL \le 3\text{h}$) receive highest dispatch priority.

#### 3.2 Dynamic Interleaved Insertion
Unlike classical VRP where all pickups occur before deliveries (which maximizes onboard transit time for early pickups), PA-VRP dynamically alternates pickups and deliveries along the tour:

```mermaid
flowchart LR
    Depot1["Depot Start<br/>(t=0, load=0)"] --> P1["Pickup DON_01<br/>(+50kg, load=50kg)"]
    P1 --> D1["Delivery REC_01<br/>(-50kg, load=0kg)"]
    D1 --> P2["Pickup DON_03<br/>(+70kg, load=70kg)"]
    P2 --> D2["Delivery REC_02<br/>(-70kg, load=0kg)"]
    D2 --> Depot2["Depot Return<br/>(t_end ≤ 480m, load=0)"]
```

This interleaved structure maintains minimal onboard transit duration, preventing perishability decay while keeping peak cumulative payload strictly within vehicle capacity.

#### 3.3 Shift Limit and Perishability Invariants
1. **Precedence Invariant:** For every shipment $k$, pickup stop index $p_k$ strictly precedes delivery stop index $d_k$ ($p_k < d_k$).
2. **Vehicle Capacity Invariant:** At every route stop $s$, cumulative onboard payload $L_s \le C_v$.
3. **Driver Work Shift Invariant:** For every deployed vehicle $v$, total tour duration $T_v \le 480.0\text{ minutes}$ ($8.0\text{ hours}$).
4. **Perishability Guardrail Invariant:** For every delivered shipment $k$, delivery arrival time $t_{\text{arrival}, k} \le (\widehat{RSL}_k \cdot 60 - 60.0)\text{ minutes}$.

---

### 4. Dynamic Road Disruption Detour Handling

When road network links are obstructed (e.g. GST road monsoon flooding between Guduvanchery and Tambaram):
1. `ChennaiRoadNetwork.apply_disruption([(u, v)])` deactivates the directed road segment in the underlying NetworkX graph.
2. `DisruptedDistanceManager` calculates dynamic all-pairs shortest paths via Dijkstra's algorithm.
3. PA-VRP automatically routes vehicles along optimal detour bypass corridors.
4. If a detour forces transit duration beyond $\widehat{RSL}_k - t_{\text{buffer}}$, the shipment is safely rejected as unserved rather than dispatched into a spoilage violation.

