# NOURISHNET PHASE C: GEOSPATIAL VEHICLE ROUTING METHODOLOGY
## Algorithmic Architecture, Mathematical Solvers and Perishability Invariants

---

### Executive Summary

Phase C designs, implements, and benchmarks the logistics and transportation engine of NourishNet: the **Perishability-Aware Vehicle Routing Engine (PA-VRP)**. Operating across an empirical 17-node geospatial network in Chennai, India, along the Grand Southern Trunk (GST) Road corridor, the routing engine bridges high-level allocation decisions from PAPS 2.0 into executable multi-stop vehicle dispatch tours.

This document details the algorithmic logic of the three evaluated solvers:
1. **Nearest Neighbour (Greedy Baseline)**
2. **Clarke-Wright Savings Algorithm with Precedence Adaptations (Heuristic Baseline)**
3. **Proposed Perishability-Aware Vehicle Routing Engine (PA-VRP)**

---

### 1. Problem Setting & Operational Realities

Food rescue logistics differ fundamentally from standard e-commerce delivery or postal routing:
- **Coupled Pickup and Delivery (VRPPD):** Food is not pre-consolidated at a central warehouse. Vehicles start empty at the depot, visit donor facilities (restaurants, university canteens, banquet halls) to load perishable goods, and transport them directly to designated recipient NGOs (care shelters, orphanages, community kitchens).
- **Asymmetric Road Circuity:** Real-world driving distances in the suburban Chennai corridor exceed Euclidean/Haversine straight-line distances by an empirical mean factor of **1.366** (median 1.166, maximum 12.91). Physical obstacles such as railway medians, highway overpasses, and U-turn restrictions make straight-line approximations dangerously misleading for time-critical food rescue.
- **Dynamic Perishability Window:** Donated food exhibits an irreversible shelf-life decay profile governed by Arrhenius kinetics. Delivery must be completed strictly within the Remaining Shelf Life ($RSL_j$) with a mandatory buffer $\Delta_{\text{safe}} = 60\text{ minutes}$ reserved for recipient inspection, reheating, and dining.

---

### 2. Algorithmic Formulations

```
+-----------------------------------------------------------------------------------+
|                           PAPS 2.0 ALLOCATION ENGINE                              |
|   Selects donor-recipient pairs (j -> i), volumes (x_ij), and verified shelf-life |
+------------------------------------------+----------------------------------------+
                                           |
                                           v
+-----------------------------------------------------------------------------------+
|                        PAPS-TO-ROUTING INTERFACE BRIDGE                           |
|        Transforms accepted allocations into structured Shipment Requests:        |
|        Req_k = {Donor_j (lat, lon), Recipient_i (lat, lon), Q_k, RSL_k, Buffer}   |
+------------------------------------------+----------------------------------------+
                                           |
                   +-----------------------+-----------------------+
                   |                                               |
                   v                                               v
+--------------------------------------+       +------------------------------------+
|       BASELINE 1: NEAREST NEIGHBOUR  |       |    BASELINE 2: CLARKE-WRIGHT       |
|  Greedy proximity-driven traversal   |       |    Triangular savings tour merging |
|  Prone to late-route food spoilage   |       |    Prone to delivery delays        |
+--------------------------------------+       +------------------------------------+
                   |                                               |
                   +-----------------------+-----------------------+
                                           |
                                           v
+-----------------------------------------------------------------------------------+
|             PROPOSED CONTRIBUTION: PA-VRP (PERISHABILITY-AWARE VRP)               |
|                                                                                   |
|  Step 1: Perishability Urgency Index: U_k = (1 / RSL_k) * (1 + Dist_k / 25.0)     |
|  Step 2: Urgency-Indexed Sorting (descending critical urgency)                     |
|  Step 3: Interleaved Pickup-Delivery Insertion with Feasibility Guardrails:        |
|          Handover_time + Delta_safe <= RSL_k for all onboard shipments            |
|  Step 4: Multi-Objective Cost Optimization:                                       |
|          Cost = w_dist*D + w_dur*T + w_risk*Risk + w_util*(1 - Util)              |
+-----------------------------------------------------------------------------------+
```

---

### 3. Detailed Algorithmic Mechanics

#### 3.1 Baseline 1: Nearest Neighbour Greedy Search

The Nearest Neighbour algorithm expands a tour greedily by selecting the geographically closest reachable node at each decision epoch:
1. Initialize vehicle at Depot $v = \text{DEPOT\_01}$ at $T = 0$.
2. Candidate set $\mathcal{C}$ includes:
   - Pickups for unserved requests whose demand fits in available capacity ($L_v + q_k \le C_v$).
   - Deliveries for requests currently onboard the vehicle.
3. Select stop $s^* = \arg\min_{s \in \mathcal{C}} d(\text{current\_node}, s)$.
4. If no candidate exists in $\mathcal{C}$, vehicle returns to depot, and next vehicle is deployed.

**Critical Theoretical Weakness:** The Nearest Neighbour heuristic is strictly distance-greedy. It frequently prioritizes nearby pickups while deferring distant deliveries. Consequently, highly perishable items remain trapped onboard while the vehicle executes intermediate pickups, systematically violating the critical safety window.

#### 3.2 Baseline 2: Adapted Clarke-Wright Savings Algorithm

The Clarke-Wright algorithm begins with $K$ dedicated back-and-forth round trips:
$$\text{Trip}_k: \text{Depot} \to \text{Donor}_k \to \text{Recipient}_k \to \text{Depot}$$
Savings generated by merging Tour $A$ (ending with delivery to $\text{Rec}_A$) and Tour $B$ (starting with pickup from $\text{Don}_B$) are computed as:
$$S_{A, B} = d(\text{Rec}_A, \text{Depot}) + d(\text{Depot}, \text{Don}_B) - d(\text{Rec}_A, \text{Don}_B)$$
Merges are evaluated in descending order of $S_{A, B}$ subject to cumulative capacity $q_A + q_B \le C_v$.

**Critical Theoretical Weakness:** Clarke-Wright was designed for static delivery from a single central depot. In coupled pickup-and-delivery logistics, merging consecutive tours concatenates delivery stops at the tail end of the combined tour, inflating onboard transit duration for initial donors.

#### 3.3 Proposed Contribution: PA-VRP (Perishability-Aware Vehicle Routing)

PA-VRP introduces four novel mathematical design innovations:

##### 1. Perishability Urgency Index ($U_k$)
Rather than dispatching requests arbitrarily or solely based on Euclidean distance, PA-VRP prioritizes requests using a dimensionless Urgency Index:
$$U_k = \left(\frac{1}{\max(0.5, RSL_k)}\right) \cdot \left(1 + \frac{d(\text{Donor}_k, \text{Recipient}_k)}{25.0}\right)$$
This formula couples temporal urgency (inverse shelf-life) with spatial transport friction (road distance normalized by mean urban velocity $25\text{ km/h}$). Hot cooked meals ($RSL = 2.0\text{h}$) with long road journeys receive top scheduling priority.

##### 2. Dynamic Interleaved Insertion
For each prioritized shipment $k$, the engine evaluates all valid pairs of insertion indices $(p, d)$ into existing routes such that:
$$1 \le p < d \le |\text{Stops}|$$
This enforces immediate or near-immediate delivery after pickup, preventing hot food from idling onboard while a vehicle drives around collecting other batches.

##### 3. Hard Shelf-Life Feasibility Guardrail
A candidate route modification is rejected if any shipment $r$ currently onboard or scheduled on that route fails the safe consumption window:
$$T_{\text{arrival}}(s) + \Delta_{\text{service}} + \Delta_{\text{safe}} \le RSL_r \cdot 60.0$$
where $\Delta_{\text{service}} = 15.0\text{ min}$ and $\Delta_{\text{safe}} = 60.0\text{ min}$.

##### 4. Multi-Objective Cost Function
Among all feasible insertion candidates $(r^*, p^*, d^*)$, the engine minimizes:
$$\Delta \mathcal{J} = w_{\text{dist}} \cdot \Delta D + w_{\text{dur}} \cdot \Delta T + w_{\text{risk}} \cdot \Delta \mathcal{R} + w_{\text{util}} \cdot (1 - \text{Util}_v)$$
Default calibrated weights: $w_{\text{dist}} = 1.0$, $w_{\text{dur}} = 0.5$, $w_{\text{risk}} = 2.0$, $w_{\text{util}} = 1.5$.

---

### 4. Mathematical Constraint Formalization

The routing engine solves the following constrained mixed-integer optimization problem:

$$\min \sum_{v \in \mathcal{V}} \left( w_{\text{dist}} D_v + w_{\text{dur}} T_v + w_{\text{risk}} \sum_{k \in \mathcal{S}_v} \mathbb{I}(\text{Margin}_k < 180) \right)$$

Subject to:
1. **Flow Conservation & Continuity:**
   $$\sum_{j} x_{0, j, v} = 1, \quad \sum_{i} x_{i, 0, v} = 1, \quad \forall v \in \mathcal{V}_{\text{active}}$$
2. **Vehicle Capacity Invariant:**
   $$L_v(t) \le C_v, \quad \forall t \in [0, T_v], \forall v \in \mathcal{V}$$
3. **Pickup-Delivery Precedence:**
   $$t_{\text{pickup}}(k) + \Delta_{\text{service}} \le t_{\text{delivery}}(k), \quad \forall k \in \mathcal{S}$$
4. **Perishability Invariant:**
   $$t_{\text{delivery}}(k) + \Delta_{\text{service}} + \Delta_{\text{safe}} \le RSL_k \cdot 60, \quad \forall k \in \mathcal{S}_{\text{served}}$$
5. **No Intermediate Expiry:**
   $$\text{Spoilage onboard} \equiv 0$$

