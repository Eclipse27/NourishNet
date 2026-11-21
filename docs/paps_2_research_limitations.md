# NourishNet: PAPS 2.0 Research Disclosures, Boundaries & Scientific Limitations

**Phase:** Phase B+ — Peer-Review Transparency & Scientific Disclosures  
**Date:** 21 November 2026  
**Author / Reviewer:** Senior Machine Learning Researcher & Algorithmic Auditor  
**Institution:** SRM Institute of Science and Technology  
**Target Publication:** IEEE Conference Proceedings (< 5 Pages)  

---

## 1. Explicit Research Disclosures & Prohibited Claims

To uphold the highest standards of scientific integrity and prevent unwarranted hype, Project NourishNet establishes explicit boundaries regarding what the PAPS 2.0 evaluation does and does NOT prove:

| Prohibited Unscientific Claim | Accurate Scientific Positioning / Disclosure |
| :--- | :--- |
| *"PAPS 2.0 is universally superior to all allocation algorithms."* | **False.** Pure Proportional Allocation achieves higher single-cycle Jain's Fairness ($J = 0.9944$ vs $0.8463$) by enforcing strict arithmetic parity. PAPS 2.0 is an engineering compromise balancing priority gradients, multi-cycle equity, and spatial perishability. |
| *"PAPS 2.0 achieves perfect real-world fairness."* | **False.** Fairness is multi-dimensional. No algorithm can satisfy arithmetic parity, proportional equity, vulnerability priority, and spatial efficiency simultaneously without trade-offs. |
| *"PAPS 2.0 has been proven to reduce actual physical food waste in the field."* | **False.** PAPS 2.0 has been evaluated on computational benchmarks and simulated operational scenarios. Real-world waste reduction requires live longitudinal field trials with volunteer fleets. |
| *"PAPS 2.0 provides validated biological food safety."* | **False.** Perishability constraints rely on synthetic Arrhenius kinetic approximations and static USDA FoodKeeper bounds, NOT on real-time microbiological plating or laboratory assays. |
| *"Simulated NGO requirements reflect real-world demand prediction."* | **False.** NGO daily demands and priority weights in the benchmark are synthetic operational schedules structured around the verified geographic locations of Chennai welfare centers. |
| *"PAPS 2.0 is ready for immediate commercial production deployment."* | **False.** The current system is an algorithmic research prototype implemented in Python. It has not undergone multi-tenant security audits, fault-tolerant database stress testing, or UI integration. |

---

## 2. Benchmark & Topological Limitations

### 2.1 The Chennai 17-Node Network Scope
The evaluation utilized the 17-node Chennai rescue topology:
- 1 Central Logistics Depot (SRM Kattankulathur).
- 8 Food Donors (Campus cafeterias, highway diners, banquet pavilions).
- 8 Recipient Welfare Centers (Children's shelters, senior homes, migrant shelters, free kitchens).
- **Limitation:** While geographic coordinates and pairwise road distances are accurate for Chennai's Southern corridor (Chengalpattu, Guduvanchery, Tambaram, Pallavaram), the topology represents a suburban/peri-urban linear transit corridor along the Grand Southern Trunk (GST) Road. Performance may differ in hyper-dense urban grids (e.g. Central Chennai) or dispersed rural settings.

### 2.2 Constant Urban Transit Velocity Assumption
- The perishability reachability filter models transit turnaround time as $t_{\text{transit}} = d / v_{\text{urban}} + t_{\text{buffer}}$, with $v_{\text{urban}} = 25.0\text{ km/h}$.
- **Limitation:** Real-world traffic congestion along Chennai arterial roads varies significantly by time of day (rush hour vs. midday). Real-time GPS-based traffic integration is required for physical vehicle dispatch in Phase C.

---

## 3. Algorithmic Trade-offs and Parameter Dynamics

### 3.1 Arithmetic Parity vs. Vulnerability Priority Trade-Off
A core finding of this research is that **Pure Proportional Allocation beats PAPS 2.0 on single-cycle Jain's Index ($0.9944$ vs. $0.8463$)**.
- This is mathematically expected: Pure Proportional treats all recipient requests as homogeneous arithmetic numbers, achieving near-perfect Gini equality ($G = 0.0249$).
- PAPS 2.0 introduces an intentional priority gradient ($\alpha = 1.0$), deliberately granting higher instantaneous shares to high-vulnerability shelters (e.g., pediatric care centers vs. general dining halls).
- **Justification:** While arithmetic fairness is higher under Pure Proportional, social and humanitarian equity demands that vulnerable groups receive preferential treatment during acute scarcity, while dynamic debt tracking ensures that lower-priority shelters do not suffer chronic starvation over time.

### 3.2 Minimum Drop Size ($\delta_{\min}$) Discretization
- PAPS 2.0 enforces $\delta_{\min} = 5.0\text{ kg}$ to prevent dispatching micro-quantities that are economically irrational to deliver.
- **Limitation:** When a very small donation (e.g., $12\text{ kg}$) is split among 5 charities, thresholding can temporarily exclude smaller recipients during round 1 until residual pooling re-accumulates the batch.

---

## 4. Multi-Cycle Simulation Horizon & Social Impact Gap

### 4.1 Stationary Recipient Population Assumption
The 20-day longitudinal simulation assumed a stationary set of 8 recipient NGOs with fixed baseline daily demands and priority weights.
- **Limitation:** In live humanitarian crises, recipient populations fluctuate dynamically: shelters open or close, demand surges after disaster events, and priority weights shift based on seasonal hunger.

### 4.2 Allocation Fairness vs. Actual Social Impact
- Delivering 50 kg of raw grains to a shelter that lacks cooking gas or labor creates zero immediate social benefit, even if the algorithm records it as a "fair allocation."
- While PAPS 2.0 enforces category compatibility, true social impact depends on factors outside algorithmic control: recipient meal preparation capability, volunteer reliability, and equitable on-the-ground plate distribution to individual human beings.

