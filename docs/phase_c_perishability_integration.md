# NourishNet: Perishability Integration in Vehicle Routing

**Phase:** Phase C — Perishability Integration  
**Date:** 21 November 2026  
**Author / System Architect:** Senior Machine Learning Researcher & Food Systems Specialist  
**Institution:** SRM Institute of Science and Technology – BTech CSE Major Project  
**Target Publication:** IEEE Conference Proceedings (< 5 Pages)  

---

## 1. The Perishability-Routing Nexus

In standard supply chains, goods can remain onboard a delivery vehicle for hours without deterioration. In perishable food rescue, the delivery schedule is governed by a race against biochemical spoilage:
- Cooked rice, gravies, and meat curries deteriorate non-linearly under ambient heat (Phase A Exp 5 Arrhenius kinetics: $E_a \ge 65\text{ kJ/mol}$).
- A vehicle route that visits 5 pickup stops before delivering hot meals to a distant shelter will cause the food to arrive spoiled or past its safe consumption limit.
- Therefore, vehicle routing cannot treat transit duration merely as an economic cost; **transit duration is an active physical feasibility boundary**.

---

## 2. Dynamic Spoilage Feasibility Formulation

For each perishable shipment request $r = (j, i, k, q_{jik}) \in \mathcal{R}$:
- $j$: Food donor location.
- $i$: Recipient NGO location.
- $k$: Food category.
- $q_{jik}$: Allocated quantity in kilograms.
- $rsl_{jk}$: Remaining shelf life of batch $(j, k)$ at the time of pickup (minutes).

### 2.1 The Safe Delivery Invariant
Let $T_{jv}$ be the arrival time of vehicle $v$ at donor $j$, and let $s_j$ be the pickup handling duration ($15\text{ min}$).
The departure time from donor $j$ is:
$$T_{jv}^{\text{depart}} = T_{jv} + s_j$$

The food is delivered at recipient NGO $i$ at arrival timestamp $T_{iv}$.
The shipment is physically feasible if and only if:
$$\underbrace{T_{iv} + s_i}_{\text{Time of Complete Handover}} + \underbrace{\Delta_{\text{safe}}}_{\text{Safe Consumption Buffer}} \le rsl_{jk} \tag{1}$$

where $\Delta_{\text{safe}} = 60.0\text{ min}$ ($1.0\text{ hour}$).

### 2.2 Remaining Shelf Life Margin
For any completed delivery, the **Remaining Shelf Life Margin at Delivery ($\mu_{jik}$)** is:
$$\mu_{jik} = rsl_{jk} - (T_{iv} + s_i) \quad \text{(minutes)} \tag{2}$$
- If $\mu_{jik} < \Delta_{\text{safe}} = 60\text{ min}$: **Perishability Violation.** Food arrives with insufficient safe buffer; delivery is deemed unsafe.
- If $60\text{ min} \le \mu_{jik} < 180\text{ min}$ ($3.0\text{h}$): **High Expiry Risk.** Food is legally safe but must be consumed immediately by beneficiaries.
- If $\mu_{jik} \ge 180\text{ min}$: **Comfortable Margin.** Recipient has generous time window to store or serve.

---

## 3. How Perishability Reshapes Vehicle Routing

Classical VRP algorithms (Nearest Neighbour, Clarke-Wright Savings) prioritize minimizing total fleet distance:
- They greedily bundle all donor pickups into one massive outbound sweep, and then deliver to all recipients on the inbound leg.
- **The Failure Mode:** Under this clustering, food picked up at Stop 1 stays onboard for 3 to 4 hours while the vehicle visits other donors, causing hot cooked meals to expire before delivery!

### The Perishability-Aware Routing Engine (PA-VRP) Strategy:
1. **Perishability-Urgency Sorting:** Requests involving short shelf-life categories (`Cooked_Meals`, $RSL \le 240\text{ min}$) are assigned priority slots.
2. **Immediate Interleaved Delivery Insertion:** Instead of clustering all pickups before all deliveries, PA-VRP interleaves pickup-delivery pairs:
   $$\text{Depot} \rightarrow \text{Donor } j_1 \rightarrow \text{Recipient } i_1 \rightarrow \text{Donor } j_2 \rightarrow \text{Recipient } i_2 \rightarrow \text{Depot}$$
   This keeps onboard transit times for hot cooked meals strictly under $45\text{ minutes}$.
3. **Thermal Container Matching:** Insulated hot carriers and refrigerated containers are prioritized for temperature-sensitive batches.
4. **Quantified Infeasibility Accounting:** If a PAPS-allocated quantity cannot be feasibly routed before expiration under any available vehicle, the engine flags it as **infeasible due to transit expiration**, quantifying the unserved kilograms rather than silently delivering spoiled food.

---

## 4. Scientific Disclosures & Limitations

- **Synthetic Kinetic Model:** The shelf-life boundaries are derived from the Phase A calibrated Arrhenius simulation and USDA FoodKeeper baselines. They do **NOT** represent real-time bacterial colony counts or live microbiological plate assays.
- **Constant Temperature Microclimate:** The vehicle compartment temperature is modeled as stable within insulated/ambient bounds; extreme solar radiation heat spikes inside non-air-conditioned vehicle cargo holds require real-time IoT temperature sensor monitoring in live field deployment.

