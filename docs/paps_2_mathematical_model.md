# NourishNet: Formal Mathematical Model of PAPS 2.0 Fair Food Allocation

**Phase:** Phase B — Mathematical Model Specification  
**Date:** 21 November 2026  
**Author / System Architect:** Senior Machine Learning Researcher & Algorithmic Game Theorist  
**Institution:** SRM Institute of Science and Technology  
**Component:** `src/allocation/`  
**Target Publication:** IEEE Conference Proceedings (< 5 Pages)  

---

## 1. Sets, Indices, and System Parameters

### Sets and Indices
- $\mathcal{N} = \{1, 2, \dots, n\}$: Set of recipient community charities (NGOs), indexed by $i$.
- $\mathcal{M} = \{1, 2, \dots, m\}$: Set of available food donation batches in the current allocation cycle, indexed by $j$.
- $\mathcal{C} = \{\text{Cooked\_Meals}, \text{Dairy\_Paneer}, \text{Bakery\_Pastry}, \text{Fresh\_Produce}, \text{Packaged\_Pantry}\}$: Set of food categories.
- $\mathcal{T} = \{1, 2, \dots, T\}$: Discrete multi-cycle allocation epochs (days), indexed by $t$.

### NGO Input Parameters (for $i \in \mathcal{N}$)
- $D_i(t) \in \mathbb{R}_{\ge 0}$: Daily food demand of NGO $i$ in cycle $t$ (kg).
- $C_i \in \mathbb{R}_{\ge 0}$: Total physical storage/intake capacity of NGO $i$ (kg).
- $I_i(t) \in \mathbb{R}_{\ge 0}$: Current inventory held by NGO $i$ at the start of cycle $t$ (kg).
- $p_i^{\text{base}} \in [1.0, 2.0]$: Baseline beneficiary vulnerability weight.
- $\mathcal{A}_i \subseteq \mathcal{C}$: Set of acceptable food categories for NGO $i$.
- $\mathcal{D}_i$: Set of acceptable dietary types (e.g., $\{\text{Vegetarian}\}$ or $\{\text{Any}\}$).
- $v_i \in \{0, 1\}$: Verification status indicator ($v_i = 1$ if verified and active; $0$ otherwise).
- $F_i(t-1) \in [0, 1]$: Cumulative historical fulfillment ratio prior to cycle $t$.
- $S_i(t-1) \in \mathbb{Z}_{\ge 0}$: Consecutive starvation rounds counter prior to cycle $t$.

### Donation Input Parameters (for $j \in \mathcal{M}$)
- $Q_j \in \mathbb{R}_{> 0}$: Donated batch quantity (kg).
- $c_j \in \mathcal{C}$: Food category of donation $j$.
- $diel_j$: Dietary classification (e.g., $\text{Vegetarian}$, $\text{Non\_Vegetarian}$).
- $RSL_j \in \mathbb{R}_{> 0}$: Remaining shelf life at dispatch time (hours).
- $\delta_{\min} \in \mathbb{R}_{\ge 0}$: Minimum viable drop size per delivery (kg) (e.g., $5.0\text{ kg}$).

### Logistical & Spatial Parameters
- $d_{ji} \in \mathbb{R}_{\ge 0}$: Distance between donor location of batch $j$ and recipient NGO $i$ (km).
- $v_{\text{urban}} \in \mathbb{R}_{> 0}$: Average urban transit speed ($25.0\text{ km/h}$).
- $t_{\text{handling}} \in \mathbb{R}_{\ge 0}$: Loading, unloading, and inspection turnaround time ($0.5\text{ h}$).
- $\Delta_{\text{safe}} \in \mathbb{R}_{> 0}$: Mandatory post-arrival safe consumption margin ($1.0\text{ h}$).

---

## 2. Decision Variables

- $x_{ij}(t) \in \mathbb{R}_{\ge 0}$: Quantity of donation batch $j$ allocated to NGO $i$ in cycle $t$ (kg).
- $y_{ij}(t) \in \{0, 1\}$: Binary assignment indicator ($y_{ij} = 1$ if $x_{ij} \ge \delta_{\min}$; $0$ otherwise).

---

## 3. Hard Operational and Physical Constraints

### 3.1 Supply Non-Exceedance
The total quantity allocated from donation batch $j$ cannot exceed the available donated quantity:
$$\sum_{i \in \mathcal{N}} x_{ij}(t) \le Q_j \quad \forall j \in \mathcal{M} \tag{1}$$

### 3.2 Demand Non-Exceedance
The total food allocated to NGO $i$ across all batches cannot exceed its net unsatisfied demand:
$$\sum_{j \in \mathcal{M}} x_{ij}(t) \le \max\left(0, D_i(t) - I_i(t)\right) \quad \forall i \in \mathcal{N} \tag{2}$$

### 3.3 Storage Capacity Non-Exceedance
The total food received cannot exceed remaining available storage and intake capacity:
$$\sum_{j \in \mathcal{M}} x_{ij}(t) \le \max\left(0, C_i - I_i(t)\right) \quad \forall i \in \mathcal{N} \tag{3}$$

### 3.4 Regulatory Verification & Dietary Compatibility
No food may be allocated to an unverified organization or in violation of categorical/dietary restrictions:
$$x_{ij}(t) \cdot (1 - v_i) = 0 \quad \forall i \in \mathcal{N}, j \in \mathcal{M} \tag{4}$$
$$x_{ij}(t) = 0 \quad \text{if } c_j \notin \mathcal{A}_i \tag{5}$$
$$x_{ij}(t) = 0 \quad \text{if } diel_j \notin \mathcal{D}_i \text{ and } \text{Any} \notin \mathcal{D}_i \tag{6}$$

### 3.5 Dynamic Arrhenius Perishability & Reachability Boundary
An allocation is feasible if and only if transit turnaround time plus mandatory safe consumption buffer does not exceed the remaining shelf life:
$$t_{\text{transit}}(d_{ji}) = \frac{d_{ji}}{v_{\text{urban}}} + t_{\text{handling}} \tag{7}$$
$$x_{ij}(t) = 0 \quad \text{if } t_{\text{transit}}(d_{ji}) + \Delta_{\text{safe}} > RSL_j \tag{8}$$

### 3.6 Minimum Viable Drop Size Constraint
To prevent economically unviable or micro-scale deliveries:
$$x_{ij}(t) \in \{0\} \cup [\delta_{\min}, \infty) \quad \forall i \in \mathcal{N}, j \in \mathcal{M} \tag{9}$$

---

## 4. Priority-Aware Proportional Weight Formulation

Let $\mathcal{E}_j(t) \subseteq \mathcal{N}$ denote the set of eligible and physically feasible recipient NGOs for donation batch $j$ satisfying Constraints (4)–(8).

For each eligible pair $(i, j) \in \mathcal{E}_j(t) \times \{j\}$, PAPS 2.0 computes a composite allocation weight $W_{ij}(t)$:

$$W_{ij}(t) = \underbrace{\left(p_i^{\text{base}}\right)^\alpha}_{\text{Vulnerability Gradient}} \cdot \underbrace{\left(1 - F_i(t-1) + \epsilon\right)^\gamma}_{\text{Historical Deficit Debt}} \cdot \underbrace{\left(1 + \beta S_i(t-1)\right)}_{\text{Anti-Starvation Booster}} \cdot \underbrace{\exp\left(-\kappa \frac{d_{ji}}{\max(1.0, RSL_j)}\right)}_{\text{Perishability-Distance Friction}} \tag{10}$$

### Hyperparameter Specifications:
- $\alpha \ge 0$: Sensitivity to beneficiary vulnerability (default: $\alpha = 1.0$).
- $\gamma \ge 1.0$: Fairness debt exponent (default: $\gamma = 1.5 - 1.8$). Higher values aggressively boost historically under-fulfilled NGOs.
- $\beta \ge 0$: Anti-starvation booster parameter (default: $\beta = 0.5 - 0.8$). Multiplies weight for consecutive zero-allocation cycles.
- $\kappa \ge 0$: Perishability friction coefficient (default: $\kappa = 0.25$). When $RSL_j \le 3\text{h}$, distant NGOs are heavily penalized; when $RSL_j \ge 48\text{h}$, the friction factor approaches $1.0$ (distance-neutral).
- $\epsilon = 0.05$: Smoothing constant preventing zero weight for completely satisfied NGOs.

---

## 5. Iterative Proportional Allocation Algorithm

For each donation batch $j$ (processed in ascending order of remaining shelf life $RSL_j$):
1. **Total Eligible Weight:**
   $$\Omega_j(t) = \sum_{k \in \mathcal{E}_j(t)} W_{kj}(t) \tag{11}$$
2. **Normalized Proportional Share:**
   $$\sigma_{ij}(t) = \frac{W_{ij}(t)}{\Omega_j(t)} \quad \forall i \in \mathcal{E}_j(t) \tag{12}$$
3. **Clamped Allocation:**
   $$\hat{x}_{ij}(t) = \min\left(Q_j^{\text{remaining}} \cdot \sigma_{ij}(t), \; D_i^{\text{remaining}}(t), \; C_i^{\text{remaining}}(t)\right) \tag{13}$$
4. **Minimum Drop Size Filtering:**
   If $\hat{x}_{ij}(t) < \delta_{\min}$ and $D_i^{\text{remaining}}(t) \ge \delta_{\min}$, the fractional allocation is deferred to residual pooling.
5. **Iterative Residual Redistribution:**
   If unallocated quantity $Q_j^{\text{residual}} = Q_j - \sum_{i} \hat{x}_{ij}(t) > 0$ and active recipients retain unsatisfied capacity, steps 1–4 are iterated over the remaining sub-pool until $\sum_{i} x_{ij} = Q_j$ or all eligible recipient capacities are exhausted.

---

## 6. Multi-Cycle Dynamic State Equations

At the conclusion of each allocation epoch $t$:

### 6.1 Total Fulfilled Quantity in Epoch $t$
$$X_i(t) = \sum_{j \in \mathcal{M}} x_{ij}(t) \tag{14}$$

### 6.2 Cumulative Fulfillment Ratio Update
$$F_i(t) = \frac{\sum_{\tau=1}^t X_i(\tau)}{\sum_{\tau=1}^t D_i(\tau)} \tag{15}$$

### 6.3 Starvation Counter State Transition
$$S_i(t) = \begin{cases}
0 & \text{if } X_i(t) > 0.01 \\
S_i(t-1) + 1 & \text{if } X_i(t) \le 0.01 \text{ and } D_i(t) > 0.01 \\
S_i(t-1) & \text{if } D_i(t) \le 0.01
\end{cases} \tag{16}$$

---

## 7. Formal Mathematical Evaluation Metrics

### 7.1 Jain's Fairness Index ($J$)
Measures the horizontal equity of fulfillment ratios across all active recipient NGOs:
$$J(t) = \frac{\left(\sum_{i=1}^n f_i(t)\right)^2}{n \sum_{i=1}^n \left(f_i(t)\right)^2} \tag{17}$$
where $f_i(t) = \frac{X_i(t)}{D_i(t)} \in [0, 1]$. $J \in [1/n, 1.0]$, where $1.0$ represents absolute fairness.

### 7.2 Gini Coefficient of Fulfillment ($G$)
Quantifies the inequality dispersion of fulfillment ratios:
$$G(t) = \frac{\sum_{i=1}^n \sum_{k=1}^n |f_i(t) - f_k(t)|}{2n \sum_{i=1}^n f_i(t)} \tag{18}$$
$G = 0$ indicates perfect equality; $G \to 1.0$ indicates maximal disparity.

### 7.3 Herfindahl-Hirschman Allocation Concentration ($HHI$)
Measures spatial concentration of food volume:
$$HHI(t) = \sum_{i=1}^n \left(\frac{X_i(t)}{\sum_{k=1}^n X_k(t)}\right)^2 \tag{19}$$

### 7.4 Starvation Rate ($SR$)
The percentage of active charities with positive demand that received zero food in the cycle:
$$SR(t) = \frac{|\{i \in \mathcal{N} \mid D_i(t) > 0 \text{ and } X_i(t) = 0\}|}{|\{i \in \mathcal{N} \mid D_i(t) > 0\}|} \times 100\% \tag{20}$$

### 7.5 Expiry Risk Exposure Rate ($ERR$)
The percentage of allocated food delivered with narrow safety margin ($\text{margin} < \Delta_{\text{risk}} = 3.0\text{h}$):
$$ERR(t) = \frac{\sum_{(i, j)} x_{ij}(t) \cdot \mathbb{I}\left(RSL_j - t_{\text{transit}}(d_{ji}) < 3.0\right)}{\sum_{(i, j)} x_{ij}(t)} \times 100\% \tag{21}$$

### 7.6 Demand Fulfillment Rate ($DFR$) & Utilization ($U$)
$$DFR(t) = \frac{\sum_{i=1}^n X_i(t)}{\sum_{i=1}^n D_i(t)} \times 100\% \tag{22}$$
$$U(t) = \frac{\sum_{i=1}^n \sum_{j=1}^m x_{ij}(t)}{\sum_{j=1}^m Q_j} \times 100\% \tag{23}$$

