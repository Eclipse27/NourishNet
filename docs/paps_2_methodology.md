# NourishNet: PAPS 2.0 Fair Food Allocation Methodology

**Phase:** Phase B — Allocation Engine Design and Implementation  
**Date:** 21 November 2026  
**Author / System Architect:** Senior Machine Learning Researcher & Algorithmic Game Theorist  
**Institution:** SRM Institute of Science and Technology  
**Component:** `src/allocation/` (Priority-Aware Proportional Selection 2.0)  
**Budget Consumed:** ₹0 (Zero-Cost / Open Source Python Standard Library & NumPy)  

---

## 1. Executive Summary & Design Rationale

In humanitarian food rescue operations, distributing volatile, highly perishable donations among community welfare organizations (NGOs) presents a fundamental ethical and operational dilemma:
- **The Pitfall of Greedy Prioritization (Highest-Priority-First):** When supply is scarce, greedy prioritization allocates all available food to a handful of highest-priority shelters (e.g., orphanages or hospice homes). While well-intentioned, this induces chronic starvation for medium- and lower-priority charities (e.g., migrant day shelters, community soup kitchens), collapsing longitudinal system fairness ($J < 0.45$).
- **The Pitfall of First-Come-First-Served (FCFS):** Queue-based allocation unfairly rewards organizations with superior digital infrastructure or full-time administrative staff who can claim items instantly, severely disadvantaging grassroots volunteer-run shelters.
- **The Pitfall of Pure Proportional Allocation:** Splitting food strictly proportional to nominal demand achieves mathematical equality, but is completely blind to beneficiary vulnerability, urgency, cold-chain capacity, and food spoilage. It risks delivering small, operationally useless micro-batches (e.g., 2.5 kg) to charities that lack immediate consumption capacity for hot cooked meals.

To resolve these trade-offs, NourishNet introduces **PAPS 2.0 (Priority-Aware Proportional Selection)**: an integrated, multi-criteria resource allocation engine that dynamically harmonizes:
1. Hard physical feasibility and dietary eligibility constraints.
2. Dynamic Arrhenius perishability boundaries (derived from Phase A Exp 5).
3. Beneficiary vulnerability gradients.
4. Cumulative historical fulfillment debt (counteracting multi-cycle starvation).
5. Minimum viable delivery drop sizes.

---

## 2. Core Architectural Pillars (The 8 Design Dimensions)

### Dimension 1: NGO Eligibility & Verification
Every recipient candidate must satisfy strict legal and operational verification before participating in the candidate pool:
- `is_verified: bool`: Organization registration and physical shelter verification.
- `is_active: bool`: Operational status confirmed for the current delivery cycle.
- `Rejection Handling`: If an NGO is unverified or inactive, it is filtered at Tier 0 with reason code `NGO_NOT_VERIFIED_OR_INACTIVE`.

### Dimension 2: Food-Category & Dietary Compatibility
Food rescue deals with diverse culinary streams with strict religious, cultural, and dietary boundaries:
- **Food Categories (Phase A Taxonomy):**
  - `Cooked_Meals`: Cooked Rice, Sambhar, Biryani, Curries (Ultra-perishable: 2–6 hours).
  - `Dairy_Paneer`: Fresh Milk, Curd, Paneer (Cold-chain required: 4–24 hours).
  - `Bakery_Pastry`: Bread, Buns, Savory Pastries (Ambient storage: 24–48 hours).
  - `Fresh_Produce`: Vegetables, Cut Greens, Fruits (Ambient/Cool: 48–96 hours).
  - `Packaged_Pantry`: Grains, Pulses, Tinned Goods (Ambient: > 720 hours).
- **Dietary Restriction Rules:**
  - Strict vegetarian institutions (e.g., child missions, religious shelters) must never receive non-vegetarian or halal meat donations.
  - Violation of dietary compatibility results in immediate Tier 0 rejection: `CATEGORY_OR_DIETARY_INCOMPATIBLE`.

### Dimension 3: NGO Demand and Multi-Tier Priority
Nominal demand is assessed daily based on registered active beneficiary counts ($N_i^{\text{beneficiaries}}$) converted to kilogram requirements ($D_i$).
- **Vulnerability Weight ($p_i^{\text{base}} \in [1.0, 2.0]$):**
  - High Vulnerability ($p_i = 1.9 - 2.0$): Children's welfare homes, hospice centers, severe palliative care.
  - Medium-High Vulnerability ($p_i = 1.7 - 1.8$): Senior citizens' care homes, disabled rehabilitation centers.
  - Medium Vulnerability ($p_i = 1.5 - 1.6$): Urban migrant shelters, rural slum welfare boards, community dining halls.
- **Demand Capping:** An NGO is never allocated more food than its net unsatisfied daily demand ($D_i^{\text{remaining}} = D_i - \text{current\_inventory}_i$).

### Dimension 4: Donation Quantity & Dynamic Perishability Boundaries
Donations arrive with a specific batch size ($Q_j$) and estimated **Remaining Shelf Life ($RSL_j$)**.
- Connecting to Phase A (Exp 5 Arrhenius Kinetics):
  $$\text{Effective Safe Consumption Window} = RSL_j - t_{\text{transit}}(d_{ji}) - t_{\text{handling}}$$
- If the estimated transit turnaround time plus mandatory distribution safety margin ($1.0\text{h}$) exceeds $RSL_j$, the pairing is rejected: `SHELF_LIFE_EXCEEDED_BY_TRANSIT`.
- Highly perishable donations ($RSL \le 4\text{h}$) are automatically localized to proximate recipients via exponential distance friction.

### Dimension 5: Storage & Intake Capacity Constraints
Charities operate under strict physical intake limits:
- Cold-storage capacity for dairy and perishable items.
- Ambient pantry shelf capacity.
- Maximum instantaneous intake capacity ($C_i$).
- Allocation rule: $\sum_j x_{ij} \le C_i - \text{current\_inventory}_i$. Over-allocation is strictly prohibited (`RECIPIENT_STORAGE_CAPACITY_EXCEEDED`).

### Dimension 6: Distance-Aware Feasibility (Input Constraint without Routing)
While full multi-stop Vehicle Routing Problem (VRP) optimization is reserved for Phase C, PAPS 2.0 evaluates point-to-point reachability as an input feasibility constraint:
- Distance $d_{ji}$ is computed via the Great-Circle Haversine formula or retrieved from the verified 17-node Chennai benchmark distance matrix.
- Turnaround time is modeled as:
  $$t_{\text{transit}}(d_{ji}) = \frac{d_{ji}}{v_{\text{urban}}} + t_{\text{buffer}}$$
  where $v_{\text{urban}} = 25\text{ km/h}$ and $t_{\text{buffer}} = 0.5\text{ h}$.
- Maximum Feasible Rescue Radius:
  $$d_{\max}(RSL_j) = \max\left(0, (RSL_j - 1.0) \times 25.0\right)\text{ km}$$

### Dimension 7: Fairness Across NGOs Over Repeated Allocation Cycles
To prevent the systemic starvation observed in static priority systems, PAPS 2.0 maintains persistent historical state across consecutive allocation epochs $t = 1, \dots, T$:
- **Historical Fulfillment Ratio ($F_i(t-1)$):**
  $$F_i(t-1) = \frac{\sum_{\tau=1}^{t-1} x_i(\tau)}{\sum_{\tau=1}^{t-1} D_i(\tau)}$$
- **Starvation Counter ($S_i(t-1)$):** Consecutive cycles where NGO $i$ had active demand ($D_i > 0$) but received zero food ($x_i = 0$).
- **Dynamic Fairness Debt Credit ($\phi_i(t)$):**
  $$\phi_i(t) = \left(1 - F_i(t-1) + \epsilon\right)^\gamma \cdot \left(1 + \beta S_i(t-1)\right)$$
  When an NGO is bypassed in cycle $t$, its debt credit rises exponentially ($\gamma = 1.5 - 1.8$) and its starvation booster ($\beta = 0.5 - 0.8$) kicks in, elevating its priority in subsequent rounds.

### Dimension 8: Transparent Explanations & Auditability
For every donation-recipient pair $(j, i)$, PAPS 2.0 outputs a human-interpretable audit record:
- If allocated: Allocated quantity, percentage of demand satisfied, priority score used, fairness debt credit applied, and remaining shelf-life safety margin.
- If rejected: Standardized causal rejection code (`NOT_VERIFIED`, `CATEGORY_INCOMPATIBLE`, `PERISHABILITY_EXPIRED_IN_TRANSIT`, `CAPACITY_EXCEEDED`, `DEMAND_ALREADY_SATISFIED`, `BELOW_MIN_BATCH`).

---

## 3. Algorithmic Workflow of PAPS 2.0

```
┌────────────────────────────────────────────────────────────────────────┐
│                      PAPS 2.0 EXECUTION PIPELINE                       │
└────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
       1. SORT DONATIONS BY REMAINING SHELF LIFE (Lowest RSL First)
                                    │
                                    ▼
       2. TIER 0 CONSTRAINT FILTERING (Per Donation j, For Each NGO i):
          - Active & Verified?
          - Food Category & Dietary Match?
          - Unsatisfied Demand > 0?
          - Remaining Storage Capacity > 0?
          - Transit + Safety Margin (1.0h) <= RSL_j?
                                    │
                                    ▼
       3. COMPUTE DYNAMIC PAPS ALLOCATION WEIGHT:
          W_ij = (p_i)^alpha * (1 - F_i)^gamma * (1 + beta * S_i) * exp(-kappa * d_ij / RSL_j)
                                    │
                                    ▼
       4. PROPORTIONAL SHARE COMPUTATION:
          Share_ij = W_ij / Sum(W_kj for k in Eligible)
          Nominal_Alloc = Q_j * Share_ij
                                    │
                                    ▼
       5. CAPACITY & DEMAND CLAMPING:
          x_ij = min(Nominal_Alloc, Remaining_Demand_i, Remaining_Capacity_i)
                                    │
                                    ▼
       6. MINIMUM DROP SIZE ENFORCEMENT (x_ij >= delta_min or threshold)
                                    │
                                    ▼
       7. ITERATIVE RESIDUAL REDISTRIBUTION:
          If residual supply Q_residual > 0, iteratively re-distribute
          among eligible charities with remaining unsatisfied capacity.
                                    │
                                    ▼
       8. UPDATE HISTORICAL STATE & PERSIST AUDIT TRAIL:
          - Increment F_i cumulative fulfillments.
          - Update Starvation Counter S_i.
          - Emit structured AllocationRecord and RejectionRecord logs.
```

---

## 4. Hardware Constraints and Determinism

- **Execution Environment:** Windows 11, Intel Core i7, 16 GB System RAM.
- **Worker Budget:** Single-process execution (or max 2 workers), CPU-only.
- **Reproducibility:** Fully deterministic; all sorting keys include secondary tie-breaking on unique identifiers (`donation_id`, `ngo_id`), and random seeds are fixed to `42`.
- **Financial Cost:** ₹0 (No external commercial optimization solvers like Gurobi or CPLEX; pure open-source NumPy and standard library).

