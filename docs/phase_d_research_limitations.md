# NOURISHNET — PHASE D: RESEARCH LIMITATIONS & SCIENTIFIC DISCLOSURES
## Methodological Boundaries, Dataset Provenance, and Publication Guardrails

---

### Executive Summary

To maintain scientific rigor and prevent misleading claims in IEEE publication submissions, this document explicitly defines the boundaries, dataset provenance, simulation assumptions, and operational limitations of the integrated NourishNet research system.

---

### 1. Distinction Between Real-World Datasets and Synthetic Simulations

The NourishNet pipeline integrates heterogeneous data sources across its stages. These must be rigorously distinguished in all research documentation:

```mermaid
flowchart TD
    subgraph RealData["Empirical Real-World Datasets"]
        D1["Chennai 17-Node Geospatial Network<br/>(Verified WGS84 GPS Coordinates, OSM Road Metrics)"]
        D2["GreenAI Commercial Food Surplus Dataset<br/>(Real retail bakery food waste observations)"]
        D3["Retail Demand Time-Series Dataset<br/>(Commercial pastry sales demand observations)"]
    end

    subgraph SyntheticData["Physics-Based Simulation Benchmarks"]
        S1["Arrhenius Chemical Deterioration Simulation<br/>(Kinetic quality decay equations with IoT sensor noise)"]
        S2["Monsoon Detour Disruption Model<br/>(NetworkX directed graph edge deactivations)"]
    end

    subgraph Claims["Explicit Scientific Boundaries"]
        C1["Zero Modelled Perishability Violations<br/>≠ Real-World Microbiological Food Safety Certification"]
        C2["Commercial Retail Demand Model<br/>≠ NGO Beneficiary Nutritional Need"]
        C3["Simulated Arrhenius Decay Benchmark<br/>≠ Physical Laboratory Microbial Plate Counts"]
    end

    RealData --> Claims
    SyntheticData --> Claims
```

---

### 2. Specific Module Limitations

#### 2.1 Perishability Model (Stage 1)
- **Scientific Basis:** The perishability model ($R^2 = 0.9990$) was trained on synthetic Arrhenius chemical deterioration kinetics (`data/synthetic/dynamic_perishability_kinetics.csv`) with injected $\pm 1.5^\circ\text{C}$ sensor noise.
- **Boundaries:** This model simulates mathematical degradation under controlled thermal exposure. It does **NOT** measure real-world microbial colonies (e.g. *E. coli*, *Salmonella*, or *Staphylococcus* CFU plate counts).
- **Mandatory Paper Phrasing:** Must be described strictly as:
  > *"Physics-based kinetic deterioration simulation benchmark based on Arrhenius temperature sensitivity; does not claim physical laboratory microbial validation."*

#### 2.2 Commercial Surplus Model (Stage 1)
- **Scientific Basis:** Trained on real commercial retail food waste observations (GreenAI dataset).
- **Boundaries:** In Phase A, the operational model with ordered quantities achieved $R^2 = 0.0966$ ($\text{RMSE} = 0.6959$, $\text{MAE} = 0.5366$, $\text{WAPE} = 85.58\%$). Note that an earlier Phase D draft erroneously transcribed the RMSE magnitude ($0.6959$) as an $R^2$ value ($0.6942$). When predicting long-range pre-production surplus without ordered quantities, performance exhibits negative out-of-sample $R^2 = -0.0286$ ($\text{RMSE} = 0.7426$).
- **Mandatory Paper Phrasing:** The $R^2 = 0.0966$ metric must be explicitly cited as an:
  > *"Empirical commercial food surplus baseline demonstrating high residual variance in retail food waste even when morning ordered quantities are known."*

#### 2.3 Retail Demand Model (Stage 1)
- **Scientific Basis:** Trained on supermarket sales data ($R^2 = 0.8267$).
- **Boundaries:** This model forecasts commercial consumer purchasing trends. In practice, community NGO demand is governed by registered shelter capacity and verified beneficiary headcounts. The retail demand model serves solely as a secondary consumption trend baseline.

#### 2.4 Food Safety and Quality Terminology
- Under no circumstances should the system claim to be *"CERTIFIED 100% FOOD SAFE"* or assert compliance with clinical public health standards.
- The correct, scientifically verified metric is:
  > **"Zero modelled perishability constraint violations."**

---

### 3. Geospatial & Routing Limitations

1. **Static Road Metric Snapping:** Road distances and durations are sourced from OpenStreetMap / OSRM routing matrices across Chennai. While accurate for standard urban traffic conditions ($25\text{ km/h}$ average urban speed), real-time traffic spikes (such as unannounced peak-hour gridlock or flash flooding) are modeled via static link deactivations rather than live dynamic telemetry.
2. **Fixed Fleet Homogeneity:** While the PA-VRP formulation supports multi-capacity heterogeneous fleets, the current experimental benchmark utilizes standardized light commercial delivery vans ($180\text{--}250\text{ kg}$ payload, e.g. Tata Ace).
3. **Turnaround and Service Durations:** A constant $15\text{-minute}$ service duration is assumed per pickup and delivery stop for loading, physical handoff, and quality verification.

