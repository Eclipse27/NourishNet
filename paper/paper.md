# Empirical Machine Learning for Surplus Food Rescue: Demand Forecasting, Spatial Profiling, Perishability Modelling, and Leakage Audits

**NourishNet Research Group**  
*Department of Computer Science and Engineering, SRM Institute of Science and Technology, Kattankulathur, Chennai, India*

---

## Abstract

Urban surplus food rescue requires coordinating volatile commercial supply, recurring demand, beneficiary geography, and temperature-sensitive spoilage. This paper presents an audited machine learning evaluation for **NourishNet**, integrating four empirical and simulation-based studies under strict leakage prevention, chronological partitioning, and out-of-distribution (OOD) testing. On the Green-AI Hub commercial bakery dataset (5,142 store-days; 3,226 valid surplus records), retail demand forecasting after purging leaky waste-lag features achieves $R^2 = 0.8267$ ($\text{MAE} = 0.2625$, $\text{RMSE} = 0.3247$, $\text{WAPE} = 35.29\%$) with Random Forest over a five-month chronological holdout ($N = 1,284$), outperforming Seasonal Naive ($R^2 = 0.7507$). Conversely, surplus prediction remains weak even with confirmed production orders (Gradient Boosting $R^2 = 0.0966$, $\text{WAPE} = 85.58\%$; pre-production Random Forest $R^2 = -0.0286$), demonstrating that surplus is a noisy residual unsuitable for static advance scheduling. Spatial K-Means clustering ($K=4$) on 1,025 United Kingdom charities projected onto the British National Grid (EPSG:27700) yields a metric Silhouette score of $0.5012$ and seed stability $\text{ARI} = 1.0000$. Across 661 USDA FoodKeeper items, static storage guidance reveals wide dispersion (refrigerated median 7 days versus pantry 365 days). Finally, on 2,500 synthetic Arrhenius kinetic profiles with $\pm 1.5\,^\circ\text{C}$ sensor noise and excluded initial shelf-life features, Random Forest attains $R^2 = 0.9990$ ($\text{MAE} = 0.1573\text{ h}$) in-distribution, but deteriorates $3.64\times$ under heatwaves ($>30\,^\circ\text{C}$, $\text{MAE} = 0.5722\text{ h}$) and suffers $1.46\text{--}18.76\text{ h}$ Leave-One-Category-Out errors, confirming that category calibration and real-world validation remain essential.

**Index Terms**—Food waste, demand forecasting, data leakage, spatial clustering, perishability modelling, Arrhenius kinetics.

---

## I. Introduction

Global food systems discard approximately 1.05 billion tonnes of edible food annually across households, food service, and retail sectors [1]. Surplus redistribution platforms attempt to bridge the mismatch between perishable commercial overproduction and charitable demand, yet operational machine learning (ML) models deployed in this domain frequently fail in practice due to target leakage, improper temporal splits, unprojected geographic coordinates, and overclaiming on synthetic spoilage simulations [11], [12].

Within the broader **NourishNet** food-rescue architecture—where downstream priority-aware allocation (PAPS 2.0) and perishability-aware vehicle routing (PA-VRP) rely on upstream estimates—predictive models must provide calibrated forecasts while honestly quantifying their uncertainty bounds. Treating unverified predictions as ground truth can misallocate scarce cold-chain capacity or expose donated meals to excessive thermal degradation.

This study focuses exclusively on the ML foundations of NourishNet and investigates four core questions: (1) To what extent can retail food surplus and consumer demand be predicted strictly prior to realization under chronological holdouts? (2) How does coordinate projection impact unsupervised spatial profiling of food-aid networks? (3) What are the static storage boundaries of food categories relative to dynamic thermal exposure? (4) How severely do sensor noise, unseen food categories, and heatwave temperatures degrade ML-based remaining shelf-life (RSL) estimation?

Our contributions are fourfold:
1. **Empirical contrast of surplus versus demand predictability** on 5,142 commercial store-days, showing that removing waste-lag leakage improves demand Random Forest generalization ($R^2 = 0.8267$) while surplus remains inherently volatile ($R^2 = 0.0966$).
2. **Metric-corrected spatial profiling** of 1,025 UK charitable food banks on EPSG:27700, eliminating latitudinal degree distortion and establishing $100\%$ partition stability ($\text{ARI} = 1.0000$).
3. **Quantitative synthesis of static shelf-life guidance** across 661 USDA FoodKeeper entries alongside a leakage-remediated, sensor-noisy Arrhenius kinetic benchmark ($N = 2,500$).
4. **Systematic OOD and Leave-One-Category-Out (LOCO) failure analysis**, demonstrating a $3.64\times$ error escalation above $30\,^\circ\text{C}$ and up to $18.76\text{ h}$ truncation error on held-out food categories.

![NourishNet ML research workflow](figures/fig01_research_workflow.png)

*Fig. 1. End-to-end NourishNet ML experimental workflow, highlighting dataset provenance, leakage-prevention filters, metric coordinate projection, and chronological/OOD validation guardrails.*

---

## II. Related Work

Machine learning for commercial food demand and waste reduction has gained substantial traction in recent retail and catering literature. Hübner et al. [2] evaluated ML demand forecasting in German bakeries using Green-AI Hub case data, demonstrating environmental benefits when forecast accuracy curbs overproduction. Huber and Stuckenschmidt [3] highlighted the importance of calendar structure and special-day indicators for daily retail demand, while Rodrigues et al. [4] compared tree ensembles and classical baselines for short-term catering forecasting.

For charitable food rescue operations, Shi et al. [5], [6] combined predictive volunteer claim modelling with online bandit optimization to improve dispatch efficiency, and Alkaabneh et al. [7] formulated approximate dynamic programming to balance operational efficiency and equity across food bank networks. Spatial accessibility of emergency food agencies has been systematically reviewed by Safayet et al. [8], underscoring the need for accurate metric spatial geometry when evaluating service coverage.

In food science, temperature-dependent quality deterioration is classically governed by Arrhenius chemical kinetics and time-temperature integration, established by Taoukis and Labuza [9] and Fu and Labuza [10]. Meanwhile, Kaufman et al. [11] and Kapoor and Narayanan [12] documented how feature leakage—such as contemporaneous proxies, future-window statistics, and random splits on time-ordered data—systematically inflates reported ML accuracy and undermines reproducibility. Addressing these combined gaps, our work pairs leakage-free chronological evaluation with explicit domain-shift stress tests across retail forecasting, spatial clustering, and thermal decay modelling.

---

## III. Datasets and Methodology

Fig. 1 summarizes the five-stage experimental protocol, executed deterministically (seed 42) across four audited data sources summarized in Table I.

**TABLE I**  
**AUDITED RESEARCH DATASETS AND EXPERIMENTAL ROLES**

| Dataset | Domain / Scope | Records | Features | Primary Role & Boundaries |
| :--- | :--- | :---: | :---: | :--- |
| Green-AI Hub | Commercial bakery (9 stores) | 5,142 | 18 | Surplus (`unsold`, 3,226 valid) & demand (`sales`) |
| GiveFood UK | UK food charities (open access) | 1,025 | 22 | Unsupervised spatial profiling (non-Chennai) |
| USDA FoodKeeper | Public food storage catalog | 661 | 7 | Descriptive pantry, chilled & frozen bounds |
| Synthetic Arrhenius | Biophysical simulation | 2,500 | 10 | Dynamic RSL decay benchmark (synthetic) |

### A. Surplus and Demand Forecasting Formulation

The Green-AI Hub commercial food-waste dataset contains 5,142 Z-normalized daily records across nine bakery stores (`2021-08-02` to `2023-11-30`). Target `unsold` is missing in 1,916 early store-setup records ($37.26\%$); these are filtered rather than imputed, leaving 3,226 valid surplus observations (`2022-07-05` to `2023-11-30`). Both pipelines apply a strict chronological cutoff at `2023-07-01`:
- **Experiment 1 (Surplus `unsold`):** Train $N = 2,013$; Holdout Test $N = 1,213$. We separate *Pre-Production* (36 features, excluding scheduled batch size `ordered`) from *Operational* staging (37 features, including `ordered`). Same-day `sales` is strictly excluded.
- **Experiment 2 (Demand `sales`):** Train $N = 3,858$; Holdout Test $N = 1,284$. Following leakage audit remediation, three surplus-derived lag features (`unsold_lag_1`, `unsold_lag_7`, `unsold_rolling_7_mean`)—previously 48% median-imputed—were purged, yielding 33 clean causal predictors.

For store $s$ on day $t$, causal demand features use strictly backward shifts:

$$x^{\text{lag}, k}_{s, t} = y_{s, t-k}, \quad k \in \{1, 2, 7\}$$

$$\bar{x}^{(7)}_{s, t} = \frac{1}{7} \sum_{k=1}^{7} y_{s, t-k}$$

combined with calendar indicators (`day_of_week`, `month`, `year`, `is_weekend`, holidays, special days), meteorological variables ($T_{\max}, T_{\min}, T_{\text{mean}}$, sunshine, precipitation), and store fixed effects. Models are evaluated in rolling 1-day-ahead recursive mode using `StandardScaler` fit solely on training folds against MAE, RMSE, $R^2$, and Weighted Absolute Percentage Error ($\text{WAPE} = \sum_i |y_i - \hat{y}_i| / \sum_i |y_i|$). Candidate regressors include Ridge, Random Forest [13], Gradient Boosting (GBDT) [14], Extra Trees, XGBoost [15], and a 7-day Seasonal Naive baseline ($\hat{y}_{s,t} = y_{s,t-7}$).

### B. Metric Spatial Profiling and Static Storage Baseline

For Experiment 3, raw WGS84 coordinates ($\phi, \lambda$) of 1,025 active UK charities in GiveFood are projected onto the planar British National Grid (EPSG:27700, Easting and Northing in km) using the Ordnance Survey Transverse Mercator transformation on the Airy 1830 ellipsoid, eliminating the $\approx 1.70\times$ latitudinal-longitudinal Euclidean distortion at UK latitudes. K-Means clustering is evaluated for $K \in [2, 8]$ via metric Silhouette score [16] and across five random seeds (`[1, 7, 21, 42, 99]`) via Adjusted Rand Index (ARI). For Experiment 4, 661 USDA FoodKeeper entries [17] across 25 categories are audited descriptively across pantry, refrigerated, and frozen modalities.

### C. Synthetic Arrhenius Perishability Benchmark

Because FoodKeeper reports static daily guidelines rather than hour-level tropical transit decay, Experiment 5 constructs 2,500 synthetic food profiles across five categories (`Cooked Meat/Biryani`, `Cooked Rice/Curry`, `Dairy/Paneer`, `Fresh Produce/Cut Salad`, `Bakery/Pastry`) and three containment modes (`Ambient`, `Insulated Container`, `Refrigerated Carrier`). Under first-order Arrhenius thermal acceleration [9], [10]:

$$k(T) = k_{\text{ref}} \exp\left[-\frac{E_a}{R}\left(\frac{1}{T} - \frac{1}{T_{\text{ref}}}\right)\right]$$

$$\text{RSL}(t, T) = \max\left(0,\, \text{RSL}_0 - t \cdot k(T_{\text{eff}})\right)$$

where $R = 8.314\text{ J/(mol}\cdot\text{K)}$, $T_{\text{ref}} = 298.15\text{ K}$ ($25\,^\circ\text{C}$), ambient temperature spans $18\text{--}38\,^\circ\text{C}$, elapsed duration spans $0.5\text{--}8.0\text{ h}$, and $E_a \in [40, 70]\text{ kJ/mol}$. To prevent closed-form memorization, `initial_rsl_hours` ($\text{RSL}_0$) and noise-free temperatures are **strictly excluded** from inputs; models observe only 9 features (`elapsed_hours`, uniform $\pm 1.5\,^\circ\text{C}$ noise-perturbed sensor temperatures, and category/storage dummies). Generalization is tested via: (i) an 80/20 primary split ($2,000 / 500$), (ii) five-fold Leave-One-Category-Out (LOCO) evaluation excluding category dummies, and (iii) OOD heatwave extrapolation (train $\le 30\,^\circ\text{C}$, $N = 1,491$; test $>30\,^\circ\text{C}$, $N = 1,009$).

---

## IV. Experimental Results and Discussion

### A. Food Surplus Prediction (Experiment 1)

Table II reports chronological test performance across all five algorithms for both pre-production and operational staging.

**TABLE II**  
**CHRONOLOGICAL SURPLUS (`unsold`) PREDICTION ($N_{\text{train}}=2,013, N_{\text{test}}=1,213$)**

| Scenario | Algorithm | MAE | RMSE | $R^2$ | WAPE (%) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Pre-Production** | Ridge Regression | 0.5925 | 0.7554 | -0.0644 | 94.49 |
| (36 features, | Random Forest | **0.5947** | **0.7426** | **-0.0286** | **94.85** |
| no `ordered`) | Gradient Boosting | 0.6492 | 0.8258 | -0.2720 | 103.54 |
| | XGBoost | 0.6644 | 0.8426 | -0.3243 | 105.95 |
| **Operational** | Ridge Regression | 0.5581 | 0.7134 | 0.0506 | 89.00 |
| (37 features, | Random Forest | 0.5596 | 0.7076 | 0.0659 | 89.24 |
| with `ordered`) | **Gradient Boosting** | **0.5366** | **0.6959** | **0.0966** | **85.58** |
| | XGBoost | 0.5335 | 0.7004 | 0.0848 | 85.08 |

Pre-production surplus forecasting fails across every model ($R^2 \in [-0.3243, -0.0286]$), confirming that unscheduled surplus cannot be inferred from weather and calendar history alone. Even when morning production orders (`ordered`, 22.94% GBDT feature importance) and prior waste (`unsold_lag_1`, 17.17%) are observed, the best operational model (GBDT) attains only $R^2 = 0.0966$ ($\text{MAE} = 0.5366$, $\text{RMSE} = 0.6959$, $\text{WAPE} = 85.58\%$). Physically, surplus represents the noisy difference between production and realized demand ($\text{unsold} \approx \text{ordered} - \text{sales}$). Thus, ML point forecasts of surplus are insufficient for static pre-allocation; food rescue platforms must instead rely on reactive dispatch once surplus materializes.

### B. Retail Demand Forecasting & Leakage Remediation (Experiment 2)

Table III summarizes the leakage-free chronological demand evaluation ($N_{\text{test}} = 1,284$). Removing the three `unsold_*` lag columns reduced noise from early unrecorded periods and improved Random Forest test $R^2$ from $0.8089$ (pre-audit) to $0.8267$, and Ridge from $0.8157$ to $0.8163$. Both models substantially outperform the Seasonal Naive baseline ($R^2 = 0.7507$, $\text{RMSE} = 0.3894$), whereas deeper gradient boosters (GBDT $R^2 = 0.6238$, XGBoost $R^2 = 0.6837$) overfit high-variance weather splits.

**TABLE III**  
**LEAKAGE-FREE DEMAND (`sales`) FORECASTING ($N_{\text{train}}=3,858, N_{\text{test}}=1,284$)**

| Model | Features | MAE | RMSE | $R^2$ | WAPE (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Seasonal Naive ($y_{t-7}$) | 1 | 0.2640 | 0.3894 | 0.7507 | 35.50 |
| Ridge Regression | 33 | 0.2601 | 0.3343 | 0.8163 | 34.96 |
| **Random Forest** | **33** | **0.2625** | **0.3247** | **0.8267** | **35.29** |
| Gradient Boosting | 33 | 0.3594 | 0.4783 | 0.6238 | 48.31 |
| XGBoost | 33 | 0.3382 | 0.4386 | 0.6837 | 45.47 |

![Demand prediction performance](figures/fig02_demand_prediction.png)

*Fig. 2. Demand forecasting results on the five-month chronological holdout ($N = 1,284$): (a) rolling 1-day-ahead sales trajectory showing Random Forest tracking weekly seasonality more closely than Seasonal Naive; (b) model $R^2$ comparison using 33 leakage-free predictors.*

As illustrated in Fig. 2 and Fig. 3, customer pastry demand exhibits pronounced weekly periodicity: lagged sales (`sales_lag_1`: $18.81\%$, `sales_lag_7`: $17.01\%$, `sales_rolling_7_mean`: $14.51\%$, `sales_lag_2`: $9.33\%$) and calendar features (`day_of_week_num`: $9.22\%$, `is_weekend`: $4.89\%$) account for nearly three-quarters of total Random Forest split importance, with zero waste-feature contamination.

![Demand model feature importance](figures/fig03_demand_feature_importance.png)

*Fig. 3. Top 10 Gini feature importances of the final Random Forest demand model ($R^2 = 0.8267$), confirming autoregressive and weekly calendar dominance with all `unsold_*` features removed.*

### C. NGO Spatial Profiling on Metric Coordinates (Experiment 3)

Across $K \in [2, 8]$ on EPSG:27700, Silhouette peaks at $K = 4$ ($0.5012$, inertia $9.39 \times 10^6\text{ km}^2$), outperforming $K=2$ ($0.4776$), $K=3$ ($0.4266$), and $K=5$ ($0.5007$), with perfect five-seed stability ($\text{ARI} = 1.0000$). Fig. 4 depicts the four UK regional clusters: Cluster 0 (London & South East, $n = 342$, $33.37\%$, median radius $50.53\text{ km}$), Cluster 1 (Scotland & Northern Border, $n = 152$, $14.83\%$, $106.31\text{ km}$), Cluster 2 (Midlands & Northern England, $n = 352$, $34.34\%$, $70.69\text{ km}$), and Cluster 3 (South West & Wales, $n = 179$, $17.46\%$, $79.04\text{ km}$). Projecting to EPSG:27700 eliminated degree-scale distortion relative to unprojected clustering ($\text{Silhouette} = 0.4964$) and corrected borderline Midlands/South-West assignments.

![NGO spatial clustering on BNG](figures/fig04_ngo_spatial_clustering.png)

*Fig. 4. Metric $K = 4$ K-Means spatial clustering of 1,025 UK food-aid charities from the GiveFood registry projected onto British National Grid (EPSG:27700), achieving Silhouette $= 0.5012$ and five-seed $\text{ARI} = 1.0000$.*

### D. Static Storage Guidance Baseline (Experiment 4)

Descriptive analysis of the 661 USDA FoodKeeper catalog items shows strong right-skewness across preservation modes: **Pantry** ($n = 196$, $29.65\%$ coverage) exhibits a median of $365.0\text{ days}$ ($\text{IQR} = 610.0\text{ d}$, mean $479.10\text{ d}$); **Refrigerated** ($n = 235$, $35.55\%$) drops to a median of $7.0\text{ days}$ ($\text{IQR} = 16.0\text{ d}$, mean $53.96\text{ d}$); and **Frozen** ($n = 196$, $29.65\%$) spans a median of $270.0\text{ days}$ ($\text{IQR} = 240.0\text{ d}$, mean $266.71\text{ d}$). Because these entries represent static advisory storage guidelines rather than real-time bacterial spoilage curves under elevated ambient temperatures, they serve as taxonomic priors rather than predictive models.

### E. Synthetic Perishability Prediction & Generalization Limits (Experiment 5)

Table IV consolidates primary, LOCO, and OOD heatwave metrics on the 2,500-profile synthetic Arrhenius benchmark.

**TABLE IV**  
**SYNTHETIC ARRHENIUS PERISHABILITY: IN-DISTRIBUTION, LOCO, AND OOD HEATWAVE RESULTS ($\pm 1.5\,^\circ\text{C}$ SENSOR NOISE)**

| Evaluation Protocol | Model / Held-Out Split | Test $N$ | MAE (h) | RMSE (h) | $R^2$ |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Primary Holdout** | Ridge Regression | 500 | 0.6375 | 0.8276 | 0.9887 |
| (All 5 categories, | **Random Forest** | **500** | **0.1573** | **0.2463** | **0.9990** |
| noisy sensors) | Gradient Boosting | 500 | 0.2325 | 0.3327 | 0.9982 |
| | XGBoost | 500 | 0.2409 | 0.3458 | 0.9980 |
| **LOCO Holdout** | Fresh Produce / Salad | 529 | 1.4597 | 2.1576 | 0.0579 |
| (Random Forest, | Dairy / Paneer | 506 | 4.1823 | 4.5069 | -2.4663 |
| no category ID) | Cooked Rice / Curry | 486 | 6.6920 | 6.9553 | -10.5387 |
| | Cooked Meat / Biryani | 466 | 7.7360 | 8.0325 | -22.4815 |
| | Bakery / Pastry | 513 | 18.7645 | 18.8086 | -500.1957 |
| **OOD Heatwave** | Ridge Regression | 1,009 | 1.0087 | 1.2046 | 0.9799 |
| (Train $\le 30\,^\circ\text{C}$, | **Random Forest** | **1,009** | **0.5722** | **0.9425** | **0.9877** |
| Test $>30\,^\circ\text{C}$) | XGBoost | 1,009 | 0.6124 | 0.9054 | 0.9886 |

In-distribution with category indicators known and $\text{RSL}_0$ excluded, Random Forest recovers the underlying smooth 2D thermal-decay surface within $\text{MAE} = 0.1573\text{ h}$ ($\approx 9.4\text{ min}$, $R^2 = 0.9990$), as shown in Fig. 5. However, Figs. 6 and 7 expose severe domain-transfer boundaries:
1. **LOCO Category Failure:** Without explicit category metadata, Random Forest fails to extrapolate across food types. Most notably, `Bakery/Pastry` ($\text{RSL}_0 = 24\text{ h}$) incurs an MAE of $18.76\text{ h}$ ($R^2 = -500.20$) because tree-based regressors trained exclusively on short-lived categories ($\text{RSL}_0 \in [5, 10]\text{ h}$) cannot predict above the training target ceiling.
2. **Heatwave Extrapolation Degradation:** Under unseen temperatures $>30\,^\circ\text{C}$, Random Forest MAE escalates $3.64\times$ from $0.1573\text{ h}$ to $0.5722\text{ h}$ ($\approx 34.3\text{ min}$), while Ridge Regression reaches $1.0087\text{ h}$ due to exponential Arrhenius curvature.

![Synthetic perishability parity and decay](figures/fig05_perishability_prediction.png)

*Fig. 5. Synthetic Arrhenius perishability benchmark ($N = 2,500$, $\pm 1.5\,^\circ\text{C}$ sensor noise, `initial_rsl_hours` excluded): (a) Random Forest parity on primary holdout ($N = 500$, $\text{MAE} = 0.1573\text{ h}$, $R^2 = 0.9990$); (b) simulated thermal decay profiles at $35\,^\circ\text{C}$ ambient.*

![LOCO generalization error](figures/fig06_loco_generalisation.png)

*Fig. 6. Leave-One-Category-Out (LOCO) MAE across five held-out categories, demonstrating severe tree-truncation error ($18.76\text{ h}$ on Bakery) when food category taxonomy is withheld.*

![Heatwave OOD evaluation](figures/fig07_heatwave_ood_evaluation.png)

*Fig. 7. In-distribution ($N = 500$) versus out-of-distribution heatwave ($>30\,^\circ\text{C}$, $N = 1,009$) MAE, illustrating a $3.64\times$ Random Forest error increase under unseen thermal stress.*

---

## V. Limitations

Scientific honesty requires explicitly bounding the applicability of every model evaluated here:

1. **Weak Surplus Predictability:** Even with confirmed `ordered` quantities, operational surplus prediction achieves $R^2 = 0.0966$ ($\text{WAPE} = 85.58\%$). Surplus is dominated by unpredictable end-of-day residuals, limiting advance forecasting utility.
2. **Commercial Pastry Context vs. NGO Demand:** The Green-AI Hub dataset reflects German commercial bakery sales and waste; high autoregressive demand accuracy ($R^2 = 0.8267$) does not establish generalization to charitable shelter demand or institutional catering in Chennai, India.
3. **UK Charity Geography vs. Local Routing:** The 1,025 GiveFood records characterize UK welfare networks and cannot substitute for ground-truth beneficiary demand or spatial distributions in Chennai.
4. **Synthetic Perishability Simulation:** Experiment 5 relies strictly on parametric Arrhenius equations rather than empirical laboratory plate counts, pH, or water-activity assays. High in-distribution $R^2$ ($0.9990$) reflects recovery of a smooth synthetic surface under $\pm 1.5\,^\circ\text{C}$ noise, **not** real-world microbial spoilage prediction or validated human food safety.
5. **Generalization Uncertainty:** Both LOCO ($1.46\text{--}18.76\text{ h}$ MAE) and heatwave extrapolation ($3.64\times$ error growth) confirm that ML models fail outside calibrated category taxonomies and training temperature regimes.
6. **Absence of Real Operational Ground Truth:** No longitudinal field logs from live Chennai food rescue deployments exist in this study; end-to-end validation with real donor pickups and microbiological testing remains future work.

---

## VI. Conclusion

This work presented an audited, leakage-free machine learning investigation for surplus food rescue across forecasting, spatial profiling, and perishability modelling. Under strict chronological evaluation and causal feature selection, retail demand forecasting achieved $R^2 = 0.8267$ with Random Forest, whereas surplus prediction remained weak ($R^2 = 0.0966$ operationally, $-0.0286$ pre-production), empirically motivating reactive redistribution over static waste forecasting. Projecting 1,025 UK food charities onto British National Grid (EPSG:27700) resolved coordinate distortion and produced stable four-cluster profiling ($\text{Silhouette} = 0.5012$, $\text{ARI} = 1.0000$). Finally, stress-testing synthetic Arrhenius perishability models demonstrated that while Random Forest achieves $\text{MAE} = 0.1573\text{ h}$ in-distribution, errors climb $3.64\times$ above $30\,^\circ\text{C}$ and reach $18.76\text{ h}$ for unseen food categories. Future research must replace commercial and synthetic proxies with longitudinal Chennai field records, verified NGO demand logs, and laboratory microbial assays before operational food-safety claims can be made.

---

## References

[1] United Nations Environment Programme, *Food Waste Index Report 2024: Think Eat Save: Tracking Progress to Halve Global Food Waste*, Nairobi, Kenya: UNEP, 2024. [Online]. Available: https://wedocs.unep.org/handle/20.500.11822/45230

[2] N. Hübner, J. Caspers, V. C. Coroamă, and M. Finkbeiner, "Machine-learning-based demand forecasting against food waste: Life cycle environmental impacts and benefits of a bakery case study," *J. Ind. Ecol.*, vol. 28, no. 5, pp. 1117–1131, 2024, doi: 10.1111/jiec.13528.

[3] J. Huber and H. Stuckenschmidt, "Daily retail demand forecasting using machine learning with emphasis on calendric special days," *Int. J. Forecast.*, vol. 36, no. 4, pp. 1420–1438, 2020, doi: 10.1016/j.ijforecast.2020.02.005.

[4] M. Rodrigues, V. Miguéis, S. Freitas, and T. Machado, "Machine learning models for short-term demand forecasting in food catering services: A solution to reduce food waste," *J. Clean. Prod.*, vol. 435, p. 140265, 2024, doi: 10.1016/j.jclepro.2023.140265.

[5] Z. R. Shi, Y. Yuan, K. Lo, L. Lizarondo, and F. Fang, "Improving efficiency of volunteer-based food rescue operations," in *Proc. AAAI Conf. Artif. Intell.*, vol. 34, no. 8, pp. 13369–13375, 2020, doi: 10.1609/aaai.v34i08.7051.

[6] Z. R. Shi, Z. S. Wu, R. Ghani, and F. Fang, "Bandit data-driven optimization for crowdsourcing food rescue platforms," in *Proc. AAAI Conf. Artif. Intell.*, vol. 36, no. 11, pp. 12154–12162, 2022, doi: 10.1609/aaai.v36i11.21475.

[7] F. Alkaabneh, A. Diabat, and H. O. Gao, "A unified framework for efficient, effective, and fair resource allocation by food banks using an Approximate Dynamic Programming approach," *Omega*, vol. 100, p. 102300, 2021, doi: 10.1016/j.omega.2020.102300.

[8] M. Safayet, J. P. Casellas Connors, and M. Watson, "Measuring access to food banks and food pantries: A scoping review of spatial analysis approaches," *Health Place*, vol. 88, p. 103251, 2024, doi: 10.1016/j.healthplace.2024.103251.

[9] P. S. Taoukis and T. P. Labuza, "Applicability of time-temperature indicators as shelf life monitors of food products," *J. Food Sci.*, vol. 54, no. 4, pp. 783–788, 1989, doi: 10.1111/j.1365-2621.1989.tb07882.x.

[10] B. Fu and T. P. Labuza, "Shelf-life prediction: theory and application," *Food Control*, vol. 4, no. 3, pp. 125–133, 1993, doi: 10.1016/0956-7135(93)90298-3.

[11] S. Kaufman, S. Rosset, C. Perlich, and O. Stitelman, "Leakage in data mining: Formulation, detection, and avoidance," *ACM Trans. Knowl. Discov. Data*, vol. 6, no. 4, art. 15, pp. 1–21, 2012, doi: 10.1145/2382577.2382579.

[12] S. Kapoor and A. Narayanan, "Leakage and the reproducibility crisis in machine-learning-based science," *Patterns*, vol. 4, no. 9, p. 100804, 2023, doi: 10.1016/j.patter.2023.100804.

[13] L. Breiman, "Random forests," *Mach. Learn.*, vol. 45, no. 1, pp. 5–32, 2001, doi: 10.1023/A:1010933404324.

[14] J. H. Friedman, "Greedy function approximation: A gradient boosting machine," *Ann. Stat.*, vol. 29, no. 5, pp. 1189–1232, 2001, doi: 10.1214/aos/1013203451.

[15] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in *Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discov. Data Min.*, 2016, pp. 785–794, doi: 10.1145/2939672.2939785.

[16] P. J. Rousseeuw, "Silhouettes: A graphical aid to the interpretation and validation of cluster analysis," *J. Comput. Appl. Math.*, vol. 20, pp. 53–65, 1987, doi: 10.1016/0377-0427(87)90125-7.

[17] U.S. Department of Agriculture FSIS, Cornell University, and Food Marketing Institute, *FoodKeeper Application Storage and Shelf-Life Database*, 2015. [Online]. Available: https://www.foodsafety.gov/keep-food-safe/foodkeeper-app

