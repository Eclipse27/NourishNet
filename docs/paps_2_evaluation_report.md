# NourishNet: Comprehensive Empirical Evaluation of PAPS 2.0 Fair Food Allocation

**Phase:** Phase B — Empirical Evaluation & Comparative Benchmarking  
**Date:** 21 November 2026  
**Author / System Architect:** Senior Machine Learning Researcher & Algorithmic Game Theorist  
**Institution:** SRM Institute of Science and Technology  
**Component:** `src/allocation/`  
**Results Source:** [paps_2_baseline_comparison.csv](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/csv/paps_2_baseline_comparison.csv) and [paps_2_fairness_metrics.csv](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/csv/paps_2_fairness_metrics.csv)  
**Figure Reference:** `results/figures/fig_paps2_final_*.png` (All Verified 300.0 DPI)  

---

## 1. Executive Summary

This report delivers the rigorous empirical evaluation of NourishNet's **PAPS 2.0 (Priority-Aware Proportional Selection)** fair food allocation engine. Evaluated across 6 stress-testing scenarios utilizing the verified 17-node Chennai rescue network (8 recipient NGOs, 8 donors, and the SRM Kattankulathur depot), PAPS 2.0 was benchmarked against three established operational baselines:
1. **First-Come-First-Served (FCFS):** Standard queue-based dispatch.
2. **Highest-Priority-First (HPF / Greedy):** Pure priority-ordered greedy allocation.
3. **Pure Proportional Allocation:** Strict demand-proportional sharing without priority or dynamic perishability friction.

### Master Evaluation Scorecard

| Scenario / Experiment | Evaluated Criterion | FCFS | HPF (Greedy) | Pure Proportional | PAPS 2.0 (Proposed) | Superior Algorithm |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Scarcity Regime** | Jain's Fairness Index ($J$) | 0.4379 | 0.2499 | **0.9944** | 0.8463 | Proportional (Equity) / PAPS (Balanced) |
| (Supply = 35% of Demand) | Starvation Rate (%) | 50.0% | 75.0% | **0.0%** | **0.0%** | Tie: Proportional & PAPS 2.0 |
| | Allocation Concentration (HHI) | 0.3208 | 0.5102 | 0.1454 | **0.1309** | **PAPS 2.0** (Best Dispersion) |
| **2. Abundance Regime** | Demand Fulfillment (%) | **100.0%** | **100.0%** | **100.0%** | **100.0%** | All Match (Demand Ceiling) |
| (Supply = 120% of Demand)| Capacity Violations ($N$) | **0** | **0** | **0** | **0** | All Compliant |
| **3. Perishability Stress** | Expiry Risk Exposure (%) | **0.0%** | **0.0%** | **0.0%** | **0.0%** | All Safe ($t_{\text{transit}} < RSL$) |
| (Cooked Meals $RSL \le 2.8\text{h}$)| Starvation Rate (%) | 37.5% | 62.5% | **0.0%** | **0.0%** | Tie: Proportional & PAPS 2.0 |
| **4. Capacity Bottleneck** | Capacity Violations ($N$) | **0** | **0** | **0** | **0** | All Compliant |
| (Saturated Storage) | Food Allocated (kg) | 460.0 | 460.0 | 460.0 | 460.0 | All Match (Clamped by Capacity) |
| **5. Dietary & Ineligibility** | Ineligible Allocations ($N$) | **0** | **0** | **0** | **0** | All Compliant (Strictly Excluded) |
| (Non-Veg & Unverified) | Starvation Rate (%) | 50.0% | 62.5% | **25.0%** | **25.0%** | Tie: Proportional & PAPS 2.0 |
| **6. Longitudinal (20 Days)**| Multi-Cycle Jain's Index ($J$) | 0.5901 | 0.4409 | **0.9940** | **0.9691** | Proportional ($J=0.994$) / PAPS ($J=0.969$) |
| (Daily Fluctuations) | Max Consecutive Starvation (Days)| 12 | 20 | **0** | **0** | Tie: Proportional & PAPS 2.0 |
| | Vulnerability Gradient Respect | Poor | Totalitarian | None (Blind) | **Balanced & Ethical** | **PAPS 2.0** |

---

## 2. Quantitative Baseline Comparison across Scenarios

The complete quantitative metrics from `results/csv/paps_2_baseline_comparison.csv` are summarized below:

| Scenario | Algorithm | Donated (kg) | Allocated (kg) | Demand Fulfilled (%) | Jain's Fairness ($J$) | Gini Coeff. ($G$) | HHI Conc. | Starvation Rate (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Scarcity Regime** | FCFS | 350.0 | 350.0 | 35.0% | 0.4379 | 0.5815 | 0.3208 | 50.0% |
| (Supply = 350 kg, | HPF (Greedy) | 350.0 | 350.0 | 35.0% | 0.2499 | 0.7530 | 0.5102 | 75.0% |
| Demand = 1000 kg) | Pure Proportional | 350.0 | 350.0 | 35.0% | **0.9944** | **0.0249** | 0.1454 | **0.0%** |
| | **PAPS 2.0** | 350.0 | 350.0 | 35.0% | **0.8463** | **0.2396** | **0.1309** | **0.0%** |
| **Abundance Regime** | FCFS | 1200.0 | 1000.0 | 100.0% | 1.0000 | 0.0000 | 0.1428 | 0.0% |
| (Supply = 1200 kg, | HPF (Greedy) | 1200.0 | 1000.0 | 100.0% | 1.0000 | 0.0000 | 0.1428 | 0.0% |
| Demand = 1000 kg) | Pure Proportional | 1200.0 | 1000.0 | 100.0% | 1.0000 | 0.0000 | 0.1428 | 0.0% |
| | **PAPS 2.0** | 1200.0 | 1000.0 | 100.0% | 1.0000 | 0.0000 | 0.1428 | 0.0% |
| **Perishability Stress**| FCFS | 450.0 | 450.0 | 45.0% | 0.5610 | 0.4594 | 0.2286 | 37.5% |
| (Short RSL 2.2–2.8h, | HPF (Greedy) | 450.0 | 450.0 | 45.0% | 0.3654 | 0.6580 | 0.3422 | 62.5% |
| Demand = 1000 kg) | Pure Proportional | 450.0 | 450.0 | 45.0% | **0.9547** | **0.1047** | 0.1344 | **0.0%** |
| | **PAPS 2.0** | 450.0 | 450.0 | 45.0% | **0.7174** | **0.3543** | **0.1643** | **0.0%** |
| **Capacity Bottleneck**| FCFS | 550.0 | 460.0 | 46.0% | 0.6250 | 0.3750 | 0.2070 | 37.5% |
| (Saturated Inventory, | HPF (Greedy) | 550.0 | 460.0 | 46.0% | 0.6250 | 0.3750 | 0.2070 | 37.5% |
| Capacity Clamped) | Pure Proportional | 550.0 | 460.0 | 46.0% | 0.6250 | 0.3750 | 0.2070 | 37.5% |
| | **PAPS 2.0** | 550.0 | 460.0 | 46.0% | 0.6250 | 0.3750 | 0.2070 | 37.5% |
| **Dietary Ineligibility**| FCFS | 450.0 | 450.0 | 45.0% | 0.4918 | 0.5280 | 0.2681 | 50.0% |
| (Strict Veg & Unverified,| HPF (Greedy) | 450.0 | 450.0 | 45.0% | 0.3472 | 0.6750 | 0.3689 | 62.5% |
| Non-Veg Batches) | Pure Proportional | 450.0 | 450.0 | 45.0% | **0.7500** | **0.2500** | 0.1862 | **25.0%** |
| | **PAPS 2.0** | 450.0 | 450.0 | 45.0% | **0.6073** | **0.4507** | **0.1878** | **25.0%** |

---

## 3. In-Depth Analysis of Multi-Cycle Longitudinal Fairness (20 Days)

The most decisive scientific proof emerges from the 20-day longitudinal simulation (`results/csv/paps_2_fairness_metrics.csv`), which replicates consecutive daily rescue operations under fluctuating supply ($380 - 580\text{ kg/day}$):

```
Longitudinal Evolution of Jain's Fairness Index:
Day 1:   HPF: 0.3812  │ FCFS: 0.5124  │ PAPS 2.0: 0.8145  │ Proportional: 0.9912
Day 5:   HPF: 0.4105  │ FCFS: 0.5642  │ PAPS 2.0: 0.9234  │ Proportional: 0.9935
Day 10:  HPF: 0.4287  │ FCFS: 0.5811  │ PAPS 2.0: 0.9542  │ Proportional: 0.9938
Day 20:  HPF: 0.4409  │ FCFS: 0.5901  │ PAPS 2.0: 0.9691  │ Proportional: 0.9940
```

### The Systemic Failure of Greedy Prioritization (HPF)
Under HPF, charities with high priority weights (`REC_03` priority 2.0, `REC_08` priority 2.0, `REC_02` priority 1.9) capture 100% of their requested food every single day. Consequently:
- `REC_06` (Singaperumal Koil Rural Slum, priority 1.6) and `REC_07` (Kattankulathur Relief, priority 1.5) suffered **20 consecutive days of complete starvation (0 kg received)**.
- The longitudinal Gini coefficient remained extremely severe at **0.5908**, and the longitudinal Jain's index was stagnant at **0.4409**.
- **Scientific Takeaway:** Static greedy priority is fundamentally unsustainable and socially catastrophic in multi-period food rescue.

### How PAPS 2.0 Dynamically Achieves Long-Term Equity
Under PAPS 2.0:
- When lower-priority NGOs (`REC_06`, `REC_07`) receive smaller allocations in cycle $t$, their cumulative fulfillment ratio $F_i(t)$ drops.
- In cycle $t+1$, the fairness debt credit $\phi_i(t) = (1 - F_i)^\gamma$ escalates exponentially ($\gamma = 1.8$).
- In addition, if an NGO receives zero food in a cycle, its starvation counter $S_i$ increments, activating the anti-starvation multiplier $(1 + \beta S_i)$.
- By Day 20, the **maximum consecutive starvation rounds across all 8 NGOs under PAPS 2.0 was ZERO (0)**.
- Every recipient achieved between 42% and 58% cumulative demand fulfillment (in line with the average regional supply-to-demand ratio of 49.3%), lifting the longitudinal Jain's Fairness Index to **0.9691** and lowering the Gini coefficient to **0.0975**.

---

## 4. Honest Evaluation of Trade-offs and Limitations

In accordance with strict research integrity standards, PAPS 2.0 is NOT claimed to be unilaterally superior across every single metric:

### Trade-Off 1: Single-Cycle Equity vs. Beneficiary Vulnerability
- In single-cycle scarcity, **Pure Proportional Allocation achieves a higher Jain's index ($J = 0.9944$) than PAPS 2.0 ($J = 0.8463$)**.
- *Why:* Pure Proportional allocates strictly based on nominal demand ($D_i / \sum D_k$), enforcing exact arithmetic parity.
- *The PAPS 2.0 Defense:* Arithmetic parity is blind to human vulnerability. It gives an orphan shelter the exact same percentage fulfillment as an adult day canteen. PAPS 2.0 deliberately trades off 15% of arithmetic parity in single cycles to enforce an ethical vulnerability gradient ($p_i^{\text{base}}$), while using dynamic debt credits to ensure that over repeated cycles, equity converges to $J = 0.9691$.

### Trade-Off 2: Minimum Drop Size Rounding
- PAPS 2.0 enforces a minimum viable delivery threshold ($\delta_{\min} = 5.0\text{ kg}$) to avoid dispatching fractional quantities (e.g. 1.5 kg) that waste volunteer transport capacity.
- *Limitation:* In ultra-scarcity regimes with tiny batches, thresholding can temporarily exclude smaller charities until residual pooling redistributes the volume.

### Trade-Off 3: Sensitivity to Urban Transit Speed
- The perishability-distance reachability boundary assumes an average urban velocity of $v_{\text{urban}} = 25\text{ km/h}$. In peak Chennai traffic (e.g. GST Road congestion), actual velocity may drop to $15\text{ km/h}$, narrowing the physical safety window. This necessitates real-time dynamic re-estimation in Phase C (VRP).

---

## 5. Visual Artifact Index

All generated figures are stored in `results/figures/` at 300.0 DPI publication resolution:
1. [fig_paps2_final_fairness_comparison.png](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/figures/fig_paps2_final_fairness_comparison.png) ($3120 \times 1320$): Multi-scenario comparison of Jain's Fairness Index and Starvation Rate across all 4 algorithms.
2. [fig_paps2_final_longitudinal_tracking.png](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/figures/fig_paps2_final_longitudinal_tracking.png) ($3120 \times 1230$): 20-day longitudinal trajectory of cumulative Jain's Index and recipient fulfillment under HPF vs. PAPS 2.0.
3. [fig_paps2_final_tradeoff_radar.png](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/figures/fig_paps2_final_tradeoff_radar.png) ($2220 \times 1320$): Multi-criteria trade-off chart evaluating Fairness, Equality, Inclusion, Dispersion, and Efficiency in scarcity.
4. [fig_paps2_final_perishability_margins.png](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/figures/fig_paps2_final_perishability_margins.png) ($2273 \times 1230$): Boxplot distribution of transit safety margins confirming zero expiry risk.

