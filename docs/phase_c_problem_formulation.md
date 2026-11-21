# NourishNet: Formal Mathematical Model of Perishability-Aware Vehicle Routing (PA-VRP)

**Phase:** Phase C — Problem Formulation & Mathematical Model  
**Date:** 21 November 2026  
**Author / System Architect:** Senior Machine Learning Researcher & Logistics Systems Engineer  
**Institution:** SRM Institute of Science and Technology – BTech CSE Major Project  
**Target Publication:** IEEE Conference Proceedings (< 5 Pages)  

---

## 1. Problem Classification & Scope

The NourishNet routing engine solves a **Vehicle Routing Problem with Simultaneous Pickups, Deliveries, Capacity Constraints, and Dynamic Food Perishability (VRPPD-CP)**.

Unlike classical delivery VRP where all goods originate from a single central depot, food rescue requires:
1. Collecting donated food from heterogeneous donor nodes (cafeterias, banquet halls, diners).
2. Transporting items to community charities (shelters, orphanages, free kitchens) as determined by Phase B's PAPS 2.0 allocation engine.
3. Enforcing **pickup-before-delivery precedence**: a vehicle cannot deliver food to an NGO before visiting the corresponding donor.
4. Enforcing **dynamic perishability boundaries**: hot cooked meals deteriorate exponentially in transit, requiring delivery within remaining shelf life plus a safe consumption margin.

---

## 2. Sets and Indexing

- $\mathcal{V} = \{1, 2, \dots, V\}$: Set of available rescue vehicles, indexed by $v$.
- $\{0\}$: Central logistics depot (SRM Kattankulathur Depot, node `DEPOT_01`), acting as the origin and final return hub for all vehicle tours.
- $\mathcal{D} = \{1, 2, \dots, m\}$: Set of food donor pickup locations (`DON_01` to `DON_08`).
- $\mathcal{N} = \{1, 2, \dots, n\}$: Set of recipient welfare centers (`REC_01` to `REC_08`).
- $\mathcal{V}_{\text{nodes}} = \{0\} \cup \mathcal{D} \cup \mathcal{N}$: Complete set of network nodes ($|\mathcal{V}_{\text{nodes}}| = 17$).
- $\mathcal{K} = \{\text{Cooked\_Meals}, \text{Dairy\_Paneer}, \text{Bakery\_Pastry}, \text{Fresh\_Produce}, \text{Packaged\_Pantry}\}$: Food categories.
- $\mathcal{R} = \{(j, i, k, q_{jik})\}$: Set of allocated transport requests output by Phase B PAPS 2.0, where donor $j \in \mathcal{D}$ supplies quantity $q_{jik}\text{ kg}$ of food category $k$ to recipient NGO $i \in \mathcal{N}$.

---

## 3. Operational Parameters

### Spatial and Temporal Network Parameters
- $dist_{ab} \in \mathbb{R}_{\ge 0}$: Road-network shortest-path distance from node $a$ to node $b$ in kilometers (from OpenStreetMap).
- $t_{ab} \in \mathbb{R}_{\ge 0}$: Estimated road transit time from node $a$ to node $b$ in minutes.
- $s_a \in \mathbb{R}_{\ge 0}$: Service duration at node $a$ in minutes ($15\text{ min}$ for standard pickup/delivery handling; $0\text{ min}$ at depot departure).
- $[e_a, l_a]$: Operating time window at node $a$ (minutes relative to cycle dispatch start $T_0 = 0$).

### Vehicle Fleet Parameters
- $C_v \in \mathbb{R}_{> 0}$: Payload weight capacity of vehicle $v$ in kilograms ($250.0\text{ kg}$ for Class A van; $500.0\text{ kg}$ for Class B van).
- $T_{\max}$: Maximum allowable driver shift duration ($480\text{ min} = 8\text{ hours}$).

### Dynamic Perishability Parameters
- $rsl_{jk} \in \mathbb{R}_{> 0}$: Remaining shelf life of food batch $k$ at donor $j$ (in minutes), derived from Phase A Arrhenius kinetics.
- $\Delta_{\text{safe}} \in \mathbb{R}_{> 0}$: Mandatory post-delivery safe consumption buffer ($60.0\text{ min} = 1.0\text{ hour}$).
- $\Delta_{\text{risk}}$: Threshold for high-risk delivery ($180.0\text{ min} = 3.0\text{ hours}$).

---

## 4. Decision Variables

- $x_{abv} \in \{0, 1\}$: Binary routing variable; $x_{abv} = 1$ if vehicle $v$ travels directly from node $a$ to node $b$; $0$ otherwise ($a, b \in \mathcal{V}_{\text{nodes}}$).
- $y_{jikv} \in \{0, 1\}$: Binary assignment variable; $y_{jikv} = 1$ if transport request $(j, i, k)$ is assigned to vehicle $v$; $0$ otherwise.
- $L_{av} \ge 0$: Cumulative payload on vehicle $v$ immediately upon departing node $a$ (kg).
- $T_{av} \ge 0$: Arrival timestamp of vehicle $v$ at node $a$ (minutes from dispatch start $T_0 = 0$).
- $u_{jik} \in \{0, 1\}$: Infeasibility indicator; $u_{jik} = 1$ if request $(j, i, k)$ cannot be delivered feasibly under perishability or capacity limits.

---

## 5. Constraint Formulations

### 5.1 Route Continuity & Flow Conservation
Every vehicle starts at depot $\{0\}$ and ends at depot $\{0\}$:
$$\sum_{b \in \mathcal{V}_{\text{nodes}} \setminus \{0\}} x_{0bv} = \sum_{a \in \mathcal{V}_{\text{nodes}} \setminus \{0\}} x_{a0v} \le 1 \quad \forall v \in \mathcal{V} \tag{1}$$

For every intermediate pickup or delivery node $b \in \mathcal{D} \cup \mathcal{N}$:
$$\sum_{a \in \mathcal{V}_{\text{nodes}}, a \ne b} x_{abv} = \sum_{c \in \mathcal{V}_{\text{nodes}}, c \ne b} x_{bcv} \quad \forall b \in \mathcal{D} \cup \mathcal{N}, \; \forall v \in \mathcal{V} \tag{2}$$

### 5.2 Vehicle Payload Capacity Constraints
The physical load on vehicle $v$ must never exceed its rated capacity $C_v$:
$$0 \le L_{av} \le C_v \quad \forall a \in \mathcal{V}_{\text{nodes}}, \; \forall v \in \mathcal{V} \tag{3}$$

Payload tracking along edge $(a, b)$:
$$L_{bv} \ge L_{av} + \Delta q_b - M(1 - x_{abv}) \quad \forall a, b \in \mathcal{V}_{\text{nodes}}, \; \forall v \in \mathcal{V} \tag{4}$$
where $\Delta q_b = +q$ at pickup donor $b \in \mathcal{D}$, and $\Delta q_b = -q$ at delivery recipient $b \in \mathcal{N}$. $M$ is a sufficiently large scalar ($M \ge 2 C_v$).

### 5.3 Pickup-Before-Delivery Precedence
If delivery request $(j, i, k)$ is assigned to vehicle $v$ ($y_{jikv} = 1$), donor $j$ must be visited **before** recipient NGO $i$:
$$T_{jv} + s_j + t_{ji} \le T_{iv} + M(1 - y_{jikv}) \quad \forall (j, i, k) \in \mathcal{R}, \; \forall v \in \mathcal{V} \tag{5}$$

### 5.4 Time Propagation & Subtour Elimination
Arrival time propagation along edge $(a, b)$ eliminates disjoint subtours (Miller-Tucker-Zemlin formulation):
$$T_{bv} \ge T_{av} + s_a + t_{ab} - M(1 - x_{abv}) \quad \forall a, b \in \mathcal{V}_{\text{nodes}}, \; \forall v \in \mathcal{V} \tag{6}$$

### 5.5 Dynamic Food Perishability & Safe Shelf Life Boundary
For every food shipment $(j, i, k)$ picked up at donor $j$ and delivered at recipient $i$, the arrival time plus recipient service buffer and mandatory safe consumption margin cannot exceed remaining shelf life:
$$T_{iv} + s_i + \Delta_{\text{safe}} \le rsl_{jk} + M(1 - y_{jikv}) \quad \forall (j, i, k) \in \mathcal{R}, \; \forall v \in \mathcal{V} \tag{7}$$

If no feasible tour satisfies Constraint (7), request $(j, i, k)$ is marked as **infeasible due to transit expiration** ($u_{jik} = 1$):
$$u_{jik} = 1 - \sum_{v \in \mathcal{V}} y_{jikv} \tag{8}$$

### 5.6 Operating Shift Window
$$T_{0v}^{\text{return}} \le T_{\max} \quad \forall v \in \mathcal{V} \tag{9}$$

---

## 6. Multi-Objective Function for PA-VRP

The Perishability-Aware Vehicle Routing engine optimizes a multi-objective cost function balancing transportation efficiency, fleet utilization, and food freshness:

$$\min Z = \underbrace{w_{\text{dist}} \sum_{v \in \mathcal{V}} \sum_{a, b} dist_{ab} \cdot x_{abv}}_{\text{Total Road Distance (km)}} + \underbrace{w_{\text{time}} \sum_{v \in \mathcal{V}} T_{0v}^{\text{return}}}_{\text{Total Fleet Time (min)}} + \underbrace{w_{\text{risk}} \sum_{(j, i, k)} \text{Penalty}_{\text{risk}}(j, i, k)}_{\text{Expiry Risk Penalty}} + \underbrace{w_{\text{unserved}} \sum_{(j, i, k)} q_{jik} \cdot u_{jik}}_{\text{Unserved Food Penalty}} \tag{10}$$

### Penalty Formulations:
- **Expiry Risk Penalty:**
  $$\text{Penalty}_{\text{risk}}(j, i, k) = \max\left(0, \; \Delta_{\text{risk}} - \left(rsl_{jk} - (T_{iv} + s_i)\right)\right) \cdot q_{jik}$$
  Penalizes deliveries that arrive with dangerously thin remaining shelf-life margins ($< 3.0\text{ hours}$).
- **Unserved Demand Penalty ($w_{\text{unserved}} \gg w_{\text{dist}}$):**
  Heavily penalizes dropping allocated food, ensuring the router exhausts all feasible vehicle capacity before abandoning an allocation.

