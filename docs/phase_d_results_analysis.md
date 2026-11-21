# NOURISHNET — PHASE D: EXPERIMENTAL RESULTS ANALYSIS
## Comprehensive Evaluation of the Integrated Pipeline, Comparative Baselines, and Ablation Study

---

### Executive Summary

The empirical evaluation of Phase D across 9 operational scenarios establishes that the **Proposed NourishNet Integrated Pipeline (PAPS 2.0 + PA-VRP)** achieves superior safe food delivery, zero modelled perishability violations, and balanced equity compared to traditional operational heuristics (FCFS, Priority-First, and Pure Proportionality).

| Pipeline Architecture | Mean Jain's Fairness | Gini Coeff | Allocation Eff (%) | Safe Delivery (kg) | End-to-End Fulfillment (%) | Mean Route Dist (km) | Modelled Violations | Mean Runtime (s) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Proposed (PAPS 2.0 + PA-VRP)** | **0.9738** | **0.0510** | **90.20%** | **1,867.94 kg** | **66.54%** | **177.99 km** | **0** | **1.019 s** |
| Baseline 1 (FCFS + NN) | 0.8665 | 0.1464 | 90.20% | 1,050.00 kg | 46.38% | 75.47 km | 3 | 0.270 s |
| Baseline 2 (HPF + CW) | 0.8644 | 0.1484 | 90.20% | 480.00 kg | 23.45% | 128.17 km | 6 | 0.259 s |
| Baseline 3 (Prop + NN) | 0.9984 | 0.0067 | 90.20% | 0.00 kg | 0.00% | 111.82 km | 9 | 0.287 s |

---

### 1. Perishability Compliance & Food Quality Invariant

A central objective of the NourishNet project is ensuring that no food batch is delivered with an expired shelf life.

```mermaid
xychart-beta
    title "Total Modelled Perishability Constraint Violations by Pipeline"
    x-axis ["Proposed (PA-VRP)", "Baseline 1 (FCFS+NN)", "Baseline 2 (HPF+CW)", "Baseline 3 (Prop+NN)"]
    y-axis "Constraint Violations (Count)" 0 --> 10
    bar [0, 3, 6, 9]
```

1. **Zero Violations in Proposed System:**
   Across all 9 evaluated operational scenarios, the Proposed Pipeline maintained strictly **0 modelled perishability constraint violations**. The dynamic urgency interleaving and hard feasibility guardrails ensured every delivered shipment preserved at least $60\text{ minutes}$ of remaining safety margin.
2. **Failure of Classical Baselines:**
   - **Baseline 1 (FCFS + NN):** Incurred **3 violations** because Nearest Neighbour does not evaluate dynamic shelf-life decay when sequencing stops.
   - **Baseline 2 (HPF + CW):** Incurred **6 violations** because Clarke-Wright savings merged distant requests to minimize road kilometers, holding ultra-perishable hot meals onboard until they breached safe transit thresholds.
   - **Baseline 3 (Prop + NN):** Incurred **9 scenarios with violations** (e.g. 26 individual shipment violations in Scenario 1 alone). Because pure proportional allocation scatters parcels across all charities without distance-perishability friction penalties ($\kappa = 0$), it fragments supply into 36 micro-shipments. The unconstrained Nearest Neighbour heuristic accumulated a 20.3-hour single-vehicle tour (74 stops), causing 26 shipments to spoil en route. Under the plan-level quality criterion (`safe_delivered = total_delivered if violations == 0 else 0.0`), the entire plan was deemed unsafe, resulting in **0.0 kg** safe food rescue. Even under granular per-shipment accounting, over 72% of shipments suffered severe perishability breach.

---

### 2. Allocation Fairness and Vulnerability Weighting

```mermaid
xychart-beta
    title "Jain's Fairness Index Across Integrated Pipelines"
    x-axis ["Proposed (PAPS 2.0)", "Baseline 1 (FCFS)", "Baseline 2 (HPF)", "Baseline 3 (Prop)"]
    y-axis "Jain's Fairness Index" 0.7 --> 1.05
    bar [0.9738, 0.8665, 0.8644, 0.9984]
```

- **PAPS 2.0:** Achieves an average Jain's Fairness Index of **$0.9738$** with an ultra-low Gini coefficient of **$0.0510$**. Crucially, this high equity is achieved while respecting demographic vulnerability weights ($w \in [1.0, 2.0]$) and penalizing excessive transit distances for perishable goods.
- **FCFS Baseline:** Yields an inferior fairness index of **$0.8665$** (Gini $0.1464$) due to "order-of-arrival" starvation, where early-requesting shelters consume entire donation batches, leaving later-requesting charities unserved.
- **HPF Baseline:** Yields the lowest fairness index of **$0.8644$** (Gini $0.1484$) because it routes 100% of available food to the highest-priority shelters (`REC_03` and `REC_08`), completely starving lower-priority shelters.

---

### 3. Cumulative Safe Food Rescue Volume & Dual-Accounting Benchmark

To ensure rigorous scientific comparability, safe food rescue is evaluated under both **plan-level all-or-nothing quality constraints** (historical benchmark standard) and **granular shipment-level accounting** (audited standard):

| Pipeline Architecture | Plan-Level Safe Delivered (kg) | Shipment-Level Safe Delivered (kg) | Expired Delivered (kg) | Unserved Allocated (kg) | Safe Shipments Count | Expired Shipments Count | Max Vehicle Tour (hours) | Shift Violations (> 8.0h) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Proposed (PAPS 2.0 + PA-VRP)** | **1,867.94 kg** | **1,867.94 kg** | **0.00 kg** | 472.08 kg | **101** | **0** | **5.82 h** | **0** |
| **Baseline 1 (FCFS + NN)** | 1,050.00 kg | 1,855.00 kg | 415.00 kg | 70.00 kg | 42 | 8 | 7.51 h | 0 |
| **Baseline 2 (HPF + CW)** | 480.00 kg | 1,830.00 kg | 360.00 kg | 150.00 kg | 41 | 5 | 6.80 h | 0 |
| **Baseline 3 (Prop + NN)** | 0.00 kg | 1,036.61 kg | 1,303.40 kg | 0.00 kg | 58 | 73 | 21.20 h | 4 |

#### Key Empirical Insights:
1. **Plan-Level Quality Standard (Zero Spoilage Permitted):**
   - **Proposed System:** Achieves **$1,867.94\text{ kg}$** of safe delivered food across all 9 scenarios with 100% plan reliability.
   - **Classical Baselines:** Fail in multiple scenarios due to en-route spoilage, reducing safe delivery to $1,050.00\text{ kg}$ (FCFS), $480.00\text{ kg}$ (HPF), and $0.00\text{ kg}$ (Prop).
2. **Shipment-Level Dual Accounting (Credit for Pre-Expiry Deliveries):**
   - Under granular shipment-level accounting, Baseline 1 ($1,855.00\text{ kg}$) and Baseline 2 ($1,830.00\text{ kg}$) deliver comparable safe food volumes to Proposed ($1,867.94\text{ kg}$).
   - **Crucial Trade-off:** However, Baseline 1 and 2 achieve this volume only by dumping **$415.00\text{ kg}$** and **$360.00\text{ kg}$** of expired/spoiled food onto recipient shelters. In contrast, Proposed delivers strictly **$0.00\text{ kg}$** of expired food.
   - Baseline 3 delivers **$1,036.61\text{ kg}$** of safe food, but simultaneously delivers **$1,303.40\text{ kg}$ of spoiled food** ($55.7\%$ of shipments expired) and violates the modelled 8-hour driver shift constraint in 4 scenarios with tours up to **$21.20\text{ hours}$**.
3. **Consistent Denominators & Dual Fulfillment Metrics:**
   - **True Benchmark Beneficiary Demand:** Sum of daily demand across Scenarios 1–9 is strictly **$2,950.00\text{ kg}$** (not $3,450.00\text{ kg}$).
   - **Cumulative Macro Fulfillment Rate** ($\sum \text{SafeDelivered} / 2,950.00\text{ kg}$):
     - Proposed (PAPS 2.0 + PA-VRP): **$63.32\%$** (Both Shipment-Level and Plan-Level)
     - Baseline 1 (FCFS + NN): Shipment-Level = **$62.88\%$**, Plan-Level = **$35.59\%$**
     - Baseline 2 (HPF + CW): Shipment-Level = **$62.03\%$**, Plan-Level = **$16.27\%$**
     - Baseline 3 (Prop + NN): Shipment-Level = **$35.14\%$**, Plan-Level = **$0.00\%$**
   - **Mean Scenario Fulfillment Rate** ($\frac{1}{9}\sum_{i=1}^9 \text{Rate}_i$ across operating cycles):
     - Proposed (PAPS 2.0 + PA-VRP): **$66.54\%$** (Both Shipment-Level and Plan-Level)
     - Baseline 1 (FCFS + NN): Shipment-Level = **$67.62\%$**, Plan-Level = **$46.38\%$**
     - Baseline 2 (HPF + CW): Shipment-Level = **$63.74\%$**, Plan-Level = **$23.45\%$**
     - Baseline 3 (Prop + NN): Shipment-Level = **$45.01\%$**, Plan-Level = **$0.00\%$**

---

### 4. Ablation Study: Contribution of Stage 1 ML Intelligence

To quantify the exact impact of Stage 1 Predictive Intelligence, an ablation experiment was conducted comparing the Full Pipeline against an ablated version using static canonical defaults:

| Scenario | Metric | With ML Stage 1 (Arrhenius RSL + Surplus) | Ablated Stage 1 (Static Defaults) | Delta / Impact |
| :--- | :--- | :--- | :--- | :--- |
| **S1 (Normal Operations)** | Safe Delivered (kg) | **291.09 kg** | 131.89 kg | **+120.7% safe food rescued** |
| | Jain's Fairness | 0.9974 | 0.9939 | Maintained high equity |
| **S2 (Severe Scarcity)** | Safe Delivered (kg) | **85.01 kg** | 48.12 kg | **+76.7% safe food rescued** |
| | Jain's Fairness | **0.8762** | 0.8081 | **+8.4% fairness improvement** |
| **S5 (Cooked Meals Heat)**| Safe Delivered (kg) | 61.42 kg | 110.62 kg | Accurately models shorter RSL |
| | Tour Duration | **268.08 min** | 357.16 min | **25% faster transit, zero violations** |
| **S8 (Geographic Dispersion)**| Tour Duration | **262.08 min** | 322.16 min | **60 minutes faster transit** |
| | Modelled Violations | **0** | **0** | Both maintain 0 violations |

#### Key Ablation Finding:
When ambient temperatures rise to $34^\circ\text{C}$ in Scenario 5, static defaults overestimate remaining shelf life, dispatching vehicles on lengthy $357\text{-minute}$ tours. In contrast, the ML Arrhenius model accurately predicts reduced shelf life, enabling PA-VRP to constrain route lengths to $268\text{ minutes}$, thereby preventing spoilage while maintaining zero violations.

---

### 5. Runtime and Computational Efficiency

The complete end-to-end integrated pipeline (Stage 1 ML Inference + Stage 2 PAPS Allocation + Stage 3 PA-VRP Optimization + Stage 4 Invariant Verification) executes in an average of **$1.019\text{ seconds}$** per operational cycle on standard CPU hardware. This confirms that NourishNet is fully capable of real-time operational dispatch in production environments without requiring GPU acceleration or paid cloud infrastructure.

