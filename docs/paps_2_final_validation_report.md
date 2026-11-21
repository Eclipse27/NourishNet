# NourishNet: Phase B+ Independent Scientific Validation and Publication Readiness Report

**Phase:** Phase B+ — Final Algorithmic Validation, Sensitivity Analysis & Publication Readiness  
**Date:** 21 November 2026  
**Auditor / Reviewer:** Senior Machine Learning Researcher, Independent Scientific Auditor & IEEE Reviewer  
**Institution:** SRM Institute of Science and Technology – BTech CSE Major Project  
**Target Publication:** IEEE Conference Proceedings (Strictly < 5 Pages)  
**Execution Environment:** Windows 11, Intel Core i7, 16 GB RAM (CPU-First Execution, Max 2 Workers, Fixed Seed 42)  
**Budget Consumed:** ₹0 (Zero-Cost / Open Source Python Standard Library, NumPy, Matplotlib)  
**Historical Archives Preserved:** `archive/pre_final_verification/` (77 items) and `experiments/archive_pre_remediation/` (45 items)  
**Phase B Validation Outputs:** `results/paps2_validation/`  

---

## 1. Master Scientific Verification Classification

Every component of the PAPS 2.0 fair allocation subsystem was audited against its mathematical specification, executed across extensive multi-seed Monte Carlo benchmarks, and inspected for code quality and numerical stability:

| Subsystem Component | Audited Scope / Feature | Primary Verified Result | Scientific Audit Classification |
| :--- | :--- | :--- | :---: |
| **1. Feasibility Engine** | Eligibility, Dietary, Capacity & Shelf-Life Bounds | 0 capacity violations, 0 ineligible allocations, 0 expired deliveries across all tests. | **VERIFIED** |
| **2. Core PAPS 2.0 Engine** | Priority-Aware Proportional Allocation | Scarcity $J = 0.8463$, Starvation = $0.0\%$, HHI = $0.1309$ (lowest concentration). | **VERIFIED WITH LIMITATIONS** (Trades off 15% arithmetic parity for ethical priority) |
| **3. Multi-Cycle State** | Dynamic Historical Debt & Starvation Tracking | 20-day longitudinal $J = 0.9691$, Gini = $0.0975$, Max consecutive starvation = 0 days. | **VERIFIED** |
| **4. Metric Formulation** | Jain's Index, Gini, HHI, Starvation, Expiry Risk | 6 mathematical edge cases verified; zero-denominator handling mathematically sound. | **VERIFIED** |
| **5. Parameter Robustness** | Sensitivity across $\gamma \in [0, 3.5], \beta \in [0, 2], \kappa \in [0, 1]$ | Robust plateau: $\gamma \in [1.2, 2.2], \beta \in [0.5, 1.2], \kappa \in [0.15, 0.35]$ yields $J \ge 0.93$. | **VERIFIED** |
| **6. Multi-Seed Stability** | $N=10$ independent random seeds across 5 regimes | Severe Scarcity: $J = 0.8337 \pm 0.0114$ (95% CI: $[0.826, 0.841]$), Starvation = $0.0\%$. | **VERIFIED** |
| **7. Modular Ablation** | 5 configurations isolating debt, boost, friction, state | Removing debt credit collapses $J$ from $0.9521 \to 0.7944$ (15.8 pt drop). Proves debt is mandatory. | **VERIFIED** |
| **8. Code Quality** | 19 unit tests, non-mutation, non-negativity | 19/19 tests passed (0.004s); 100% deterministic repeatability with seed 42. | **VERIFIED** |

---

## 2. Technical Implementation Audit & Conservation Laws

The source code across `src/allocation/` was independently checked for mathematical rigor, constraint enforcement, and numerical precision:

### 2.1 Conservation Laws and Boundary Verification
1. **Supply Non-Exceedance ($\sum_i x_{ij} \le Q_j$):**
   Verified across all runs: total allocated food plus unallocated residual strictly equals total donated supply ($350.00\text{ kg} = 350.00\text{ kg}$).
2. **Demand Non-Exceedance ($\sum_j x_{ij} \le D_i - I_i$):**
   Verified: no NGO receives more than its net unsatisfied daily demand.
3. **Storage Capacity Non-Exceedance ($\sum_j x_{ij} \le C_i - I_i$):**
   Verified: In Scenario 4 (Storage Bottleneck with 90% pre-filled capacity), total allocations were clamped at exactly $460.0\text{ kg}$, with **0 capacity violations**.
4. **Regulatory and Dietary Compatibility:**
   Verified: In Scenario 5, strict vegetarian child shelter `REC_02` received $0\text{ kg}$ of non-veg cooked meals, and unverified shelter `REC_07` received $0\text{ kg}$ (**0 ineligible allocations**).
5. **Dynamic Arrhenius Perishability & Safety Margin:**
   Verified: Allocations of short-shelf-life batches ($RSL \le 2.8\text{h}$) strictly enforce transit turnaround time ($25\text{ km/h}$) plus mandatory $1.0\text{h}$ consumption buffer, yielding **0.0% expiry risk exposure**.
6. **Equivalent Inputs Across Baselines:**
   Verified: All four algorithms receive strictly identical donation objects, NGO profiles, distance matrices, and feasibility constraints.

### 2.2 Minor Discrepancy Disclosed (Not Silently Corrected)
- In [baselines.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/src/allocation/baselines.py) (`run_proportional_allocation`), independent rounding of fractional allocations via `round(actual_alloc, 2)` produced a **$+0.01\text{ kg}$ floating-point drift** on a $350.0\text{ kg}$ batch ($350.01\text{ kg}$ vs $350.00\text{ kg}$).
- In contrast, `PAPS2AllocationEngine` maintains strict internal residual subtraction, guaranteeing exact conservation to $0.00\text{ kg}$.
- *Status:* Disclosed transparently in [paps2_baseline_revalidation.csv](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/paps2_validation/paps2_baseline_revalidation.csv).

---

## 3. Fairness Metric Formulation & Mathematical Edge Cases

### 3.1 Denominator Justification for Jain's Fairness Index
In `src/allocation/metrics.py`, Jain's Fairness Index is computed on the **normalized fulfillment ratio** $f_i = \min(1.0, \frac{x_i}{D_i})$ rather than on raw allocated kilograms $x_i$:
$$J = \frac{\left(\sum_{i=1}^n f_i\right)^2}{n \sum_{i=1}^n f_i^2}$$
- **Mathematical Justification:** In heterogeneous community rescue networks, recipient charities serve vastly different beneficiary volumes (e.g. St. Thomas Mount Free Kitchen serves $210\text{ kg/day}$, while Tambaram Senior Home serves $70\text{ kg/day}$).
- Evaluating fairness on absolute kilograms $x_i$ falsely penalizes allocations that give larger quantities to larger shelters, even when each shelter receives the exact same percentage of its need ($50\%$).
- As proven in Case 4b below, evaluating raw kilograms yields an artificially depressed $J = 0.7273$, whereas evaluating fulfillment ratios yields $J = 1.0000$ (perfect proportional fairness).

### 3.2 Evaluation of 6 Mathematical Edge Cases

The results from [paps2_metric_validation.csv](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/paps2_validation/paps2_metric_validation.csv) confirm robust boundary behavior:

| Edge Case ID | Scenario Evaluated | Inputs ($f_i$) | Jain's Index ($J$) | Gini ($G$) | HHI Conc. | Verification Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Case 1** | Equal Proportional Fulfillment | $[0.5, 0.5, 0.5, 0.5]$ | **1.0000** | **0.0000** | **0.2500** | **`PASS`** (Upper theoretical bound) |
| **Case 2** | Monopolistic Single Recipient | $[1.0, 0.0, 0.0, 0.0]$ | **0.2500** | **0.7500** | **1.0000** | **`PASS`** (Lower theoretical bound: $1/n = 0.25$) |
| **Case 3** | Zero-Supply Blackout | $[0.0, 0.0, 0.0, 0.0]$ | **1.0000** | **0.0000** | **0.0000** | **`PASS`** (Zero-denominator handled safely) |
| **Case 4a** | Heterogeneous Demand (Ratios) | $[0.5, 0.5, 0.5, 0.5]$ | **1.0000** | **0.0000** | **0.2500** | **`PASS`** (Proportionally perfectly equitable) |
| **Case 4b** | Heterogeneous Demand (Raw kg) | $[100, 50, 25, 25]$ | **0.7273** | **0.3125** | **0.3438** | **`PASS`** (Proves raw kg metric is flawed) |
| **Case 5** | Storage Capacity Clamping | $[0.2, 0.8, 0.8, 0.8]$ | **0.8622** | **0.1731** | **0.2899** | **`PASS`** (Physical constraint reflected) |
| **Case 6** | Mixture of Eligible & Ineligible | $[0.5, 0.5, 0.0, 0.0]$ | **0.5000** | **0.5000** | **0.5000** | **`PASS`** (Ineligible exclusion correctly penalized) |

---

## 4. Unvarnished Baseline Comparison: Why Pure Proportional Beat PAPS 2.0

A central finding that must NOT be concealed in the IEEE paper is that **Pure Proportional Allocation achieved a higher single-cycle Jain's Index ($J = 0.9944$) than PAPS 2.0 ($J = 0.8463$)**:

```
Single-Cycle Scarcity Regime (Supply = 35% of Demand):
- Highest-Priority-First (HPF):   J = 0.2499  (Starvation: 75.0%, Gini: 0.7530, HHI: 0.5102)
- First-Come-First-Served (FCFS): J = 0.4379  (Starvation: 50.0%, Gini: 0.5815, HHI: 0.3208)
- PAPS 2.0 (Proposed Engine):     J = 0.8463  (Starvation:  0.0%, Gini: 0.2396, HHI: 0.1309)
- Pure Proportional Allocation:   J = 0.9944  (Starvation:  0.0%, Gini: 0.0249, HHI: 0.1454)
```

### The Scientific Explanation:
1. **Arithmetic Equality vs. Ethical Priority:**
   - Pure Proportional divides supply strictly based on nominal request volume ($D_i / \sum D_k$). By definition, this produces identical fulfillment fractions across all recipients, maximizing arithmetic equity ($J \to 1.0$).
   - However, Pure Proportional is **ethically and operationally blind**: it treats high-vulnerability child welfare missions identically to low-vulnerability community dining halls, completely ignores donor-to-recipient transit time decay, and splits tiny batches into sub-batch crumbs.
2. **The PAPS 2.0 Trade-Off:**
   - PAPS 2.0 deliberately trades off 15% of arithmetic symmetry in a single snapshot ($J = 0.8463$) to enforce an ethical vulnerability gradient ($p_i^{\text{base}}$).
   - Crucially, over repeated cycles, PAPS 2.0 dynamically uses historical fulfillment debt credits ($\gamma = 1.8$) to pull neglected charities forward, converging to a longitudinal Jain's index of **$0.9691$** with **zero multi-day starvation**, while providing spatial perishability localization that Pure Proportional completely lacks.

---

## 5. Multi-Seed & Multi-Regime Benchmark ($N=10$ Independent Seeds)

To guarantee that results are not artifacts of a single random seed, simulations were executed across $N=10$ independent pseudo-random seeds (`[42, 101, 202, 303, 404, 505, 606, 707, 808, 909]`) across 5 distinct operational regimes (50 independent scenario executions):

| Operational Regime | Algorithm | Jain's Index Mean ± Std | 95% Confidence Interval | Minimum $J$ | Maximum $J$ | Starvation Rate (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Severe Scarcity** | FCFS | 0.3521 ± 0.0080 | [0.347, 0.357] | 0.3429 | 0.3583 | 62.5% |
| *(Supply = 25% of Demand)* | HPF (Greedy) | 0.2220 ± 0.0000 | [0.222, 0.222] | 0.2220 | 0.2220 | 75.0% |
| | Pure Proportional | **0.9871 ± 0.0017** | [0.986, 0.988] | 0.9858 | 0.9891 | **0.0%** |
| | **PAPS 2.0** | **0.8337 ± 0.0114** | **[0.826, 0.841]** | **0.8149** | **0.8433** | **0.0%** |
| **Moderate Scarcity** | FCFS | 0.6021 ± 0.0000 | [0.602, 0.602] | 0.6021 | 0.6021 | 37.5% |
| *(Supply = 50% of Demand)* | HPF (Greedy) | 0.4464 ± 0.0000 | [0.446, 0.446] | 0.4464 | 0.4464 | 62.5% |
| | Pure Proportional | **0.9893 ± 0.0017** | [0.988, 0.990] | 0.9888 | 0.9941 | **0.0%** |
| | **PAPS 2.0** | **0.8443 ± 0.0097** | **[0.838, 0.850]** | **0.8327** | **0.8658** | **0.0%** |
| **Balanced Supply** | FCFS | 0.9727 ± 0.0000 | [0.973, 0.973] | 0.9727 | 0.9727 | 0.0% |
| *(Supply = 90% of Demand)* | HPF (Greedy) | 0.8742 ± 0.0000 | [0.874, 0.874] | 0.8742 | 0.8742 | 0.0% |
| | Pure Proportional | **0.9982 ± 0.0005** | [0.998, 0.999] | 0.9980 | 0.9997 | **0.0%** |
| | **PAPS 2.0** | **0.9836 ± 0.0003** | **[0.983, 0.984]** | **0.9831** | **0.9839** | **0.0%** |
| **Abundant Surplus** | All Algorithms | **1.0000 ± 0.0000** | [1.000, 1.000] | 1.0000 | 1.0000 | **0.0%** |
| *(Supply = 130% of Demand)*| | | | | | |
| **Volatile Perturbed** | FCFS | 0.6716 ± 0.0413 | [0.646, 0.697] | 0.6246 | 0.7427 | 37.5% |
| *(Demands perturbed $\pm 20\%$)*| HPF (Greedy) | 0.5146 ± 0.0272 | [0.498, 0.531] | 0.4834 | 0.5640 | 50.0% |
| | Pure Proportional | **0.9917 ± 0.0023** | [0.990, 0.993] | 0.9900 | 0.9962 | **0.0%** |
| | **PAPS 2.0** | **0.8789 ± 0.0119** | **[0.871, 0.886]** | **0.8560** | **0.9009** | **0.0%** |

---

## 6. Modular Ablation Study Findings

Tested across 5 independent seeds over 10-day multi-cycle simulations ($N=5$ trials, 50 allocation rounds per configuration from [paps2_ablation_results.csv](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/paps2_validation/paps2_ablation_results.csv)):

```
Ablation Impact on Multi-Cycle Jain's Fairness Index:
Full PAPS 2.0 (Complete):         J = 0.9521 ± 0.0040  (Gini: 0.1261)
No Historical Debt (γ = 0):       J = 0.7944 ± 0.0085  (Gini: 0.2832)  ──> Massive 15.8 pt collapse!
Stateless / Single-Cycle Only:    J = 0.7944 ± 0.0085  (Gini: 0.2832)  ──> Identical collapse!
No Starvation Boost (β = 0):      J = 0.9520 ± 0.0040  (Gini: 0.1262)  ──> Retained as shock guardrail
No Perishability Friction (κ = 0):J = 0.9838 ± 0.0015  (Gini: 0.0724)  ──> Loses spatial perishability protection
```

**Scientific Conclusion:** The historical fulfillment debt credit $\phi_i = (1 - F_i)^\gamma$ is the mathematical backbone of PAPS 2.0. Disabling it instantly degrades the algorithm to static priority sharing ($J = 0.7944$).

---

## 7. Hyperparameter Robustness Summary

From [paps2_sensitivity_analysis.csv](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/paps2_validation/paps2_sensitivity_analysis.csv):
- **$\gamma$ (Historical Debt):** As $\gamma$ increases from $0.0 \to 1.8$, Jain's Index rises from $0.8186 \to 0.9525$. Beyond $\gamma = 2.0$, returns diminish asymptotically ($0.9712$ at $\gamma=3.5$). Default $\gamma = 1.8$ represents the elbow point.
- **$\beta$ (Anti-Starvation Multiplier):** Provides secondary stability during severe shocks, guaranteeing that charities starved for $k$ consecutive rounds receive an explicit $(1 + 0.8k)$ boost.
- **$\kappa$ (Perishability Friction):** Exposes an explicit spatial-equity trade-off: $\kappa = 0$ achieves higher arithmetic equity ($J = 0.9865$) but incurs a dangerous **56.10% exposure to narrow transit margins** ($< 3\text{h}$ safe consumption buffer). Default $\kappa = 0.25$ provides the Pareto compromise, reducing risky transit while maintaining $J > 0.95$.

---

## 8. Code Quality, Reproducibility & Unit Tests

- **Unit Test Suite:** 19 automated unit tests across [test_paps_allocation.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/tests/test_paps_allocation.py) and [test_paps_validation_edge_cases.py](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/tests/test_paps_validation_edge_cases.py).
- **Test Results:** **19 Passed, 0 Failed, 0 Errors** (Total runtime: **0.004 seconds**).
- **Invariants Verified:**
  - Non-mutation of caller's input objects.
  - Zero negative allocation records.
  - 100% deterministic repeatability under fixed random seed 42.

---

## 9. Final Publication Guidance for IEEE Conference Paper (< 5 Pages)

### 9.1 Defensible Claims (Safe & Supported by Evidence)
1. In multi-cycle food rescue under chronic scarcity, Highest-Priority-First (HPF) induces severe, chronic starvation for lower-priority charities (20 consecutive days in simulations, $J < 0.45$).
2. Pure Proportional Allocation achieves near-perfect single-cycle arithmetic parity ($J = 0.9944$), but is priority-blind and does not account for transit perishability decay.
3. PAPS 2.0 successfully reconciles ethical vulnerability priorities with multi-cycle equity, achieving $J = 0.8337 \pm 0.0114$ in single-cycle scarcity and converging to $J = 0.9691$ longitudinally with zero multi-day starvation.
4. The historical debt credit is an indispensable mechanism, preventing the 15.8 percentage point collapse observed in ablation benchmarks.

### 9.2 Prohibited Claims (Must NOT Appear in Paper)
- Do NOT claim PAPS 2.0 beats Pure Proportional on single-cycle Jain's Fairness.
- Do NOT claim PAPS 2.0 has been validated on live biological food safety assays.
- Do NOT claim field-tested reduction in physical municipal food waste.
- Do NOT claim simulated NGO requirements represent predicted real-world demand.

### 9.3 Recommended Figures for IEEE Paper (< 5 Pages Budget)
Given the strict < 5-page IEEE constraint:
- **Primary Allocation Figure:** [fig_paps2_final_longitudinal_tracking.png](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/figures/fig_paps2_final_longitudinal_tracking.png) (Double Column or Single Column): Shows the 20-day longitudinal trajectory of Jain's Index and Day 20 fulfillment comparison under HPF vs. PAPS 2.0.
- **Secondary Validation Figure:** [fig_paps2_val_ablation_study.png](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/paps2_validation/fig_paps2_val_ablation_study.png) (Single Column): Demonstrates the structural necessity of the historical debt credit module.

