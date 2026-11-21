# NOURISHNET — PHASE D: SYSTEM ARCHITECTURE
## End-to-End Intelligent Food Rescue, Fair Allocation and Perishability-Aware Logistics Pipeline

---

### Executive Architectural Overview

Phase D unifies the independently developed and verified research components of NourishNet into an integrated, locally executable, closed-loop operational pipeline:
1. **Stage 1 — Predictive Intelligence (Phase A):** Retail demand forecasting, commercial food surplus estimation, and physics-based Arrhenius perishability shelf-life inference.
2. **Stage 2 — Fair Food Allocation Engine (Phase B/B+ PAPS 2.0):** Priority-Aware Proportional Selection balancing beneficiary vulnerability, dynamic perishability-distance friction, historical fairness debt credit, and anti-starvation mechanisms.
3. **Stage 3 — Geospatial Vehicle Routing Engine (Phase C PA-VRP):** Perishability-Aware Vehicle Routing with dynamic interleaved pickup-and-delivery insertion, vehicle capacity guardrails, modelled eight-hour driver shift constraints, and mandatory safety buffers.
4. **Stage 4 — Integrated Verification & Invariant Audit:** Unified mass conservation verification, eligibility enforcement, precedence checks, and zero modelled perishability constraint violations.

```mermaid
flowchart TD
    subgraph S0["Input Data Contracts"]
        D["Donor Inputs<br/>(Category, Preparation Time, Temp, Storage)"]
        N["NGO Inputs<br/>(Capacity, Inventory, Priority, Dietary)"]
        V["Vehicle Fleet<br/>(Depot, Capacity, Shift Limits)"]
    end

    subgraph S1["Stage 1: Predictive Intelligence"]
        P1["Arrhenius Perishability Predictor<br/>(Random Forest, R²=0.9990 Synthetic)"]
        P2["Surplus Predictor<br/>(Gradient Boosting, R²=0.0966, RMSE=0.6959 Real)"]
        P3["Demand Predictor<br/>(Random Forest, R²=0.8267 Real)"]
    end

    subgraph S2["Stage 2: Fair Food Allocation"]
        PAPS["PAPS 2.0 Engine<br/>• Vulnerability Component (α)<br/>• Fairness Debt Credit (γ)<br/>• Anti-Starvation Boost (β)<br/>• Distance-Perishability Friction (κ)"]
        AC["Eligibility & Compatibility Guardrails<br/>Storage Capacity Capping"]
    end

    subgraph S3["Stage 3: Vehicle Routing"]
        BR["PAPS-to-Routing Bridge<br/>(Shipment Request Synthesis)"]
        PAVRP["PA-VRP Engine<br/>• Perishability Urgency Index<br/>• Dynamic Interleaved Insertion<br/>• Precedence Guardrails<br/>• 8-Hour Driver Shift Limits"]
    end

    subgraph S4["Stage 4: Unified Results & Audit"]
        AUD["Physical Invariant Verification<br/>Zero Modelled Perishability Violations"]
        OUT["Structured Output & IEEE Metrics<br/>(Fairness, Safe Delivery, Efficiency)"]
    end

    D --> P1
    D --> P2
    N --> P3
    P1 --> PAPS
    P2 --> PAPS
    P3 --> PAPS
    N --> AC --> PAPS
    PAPS --> BR
    V --> PAVRP
    BR --> PAVRP
    PAVRP --> AUD --> OUT
```

---

### 1. Architectural Principles

1. **Local CPU-First Execution:** Entire orchestration operates deterministically under Windows 11 with maximum 2 workers and fixed seed 42. Zero cloud compute or paid APIs utilized.
2. **Transparent Provenance & Scientific Segregation:**
   - Real-world trained models (Retail Demand $R^2 = 0.8267$, Food Waste Surplus $R^2 = 0.0966$, $\text{RMSE} = 0.6959$) are explicitly tagged as empirical commercial predictors.
   - Arrhenius perishability model ($R^2 = 0.9990$) is explicitly tagged as a physics-based synthetic chemical deterioration simulation benchmark, never conflated with microbiological laboratory plate counts.
3. **Hard Constraint Guardrails Over Soft Objectives:**
   - Modelled food safety (remaining shelf life minus 1.0h mandatory buffer) and physical storage/vehicle capacities operate as non-negotiable hard constraints.
4. **Conservation of Mass Invariant:**
   - Every gram of donated food entering Stage 2 is strictly accounted for:
     $$\sum \text{Donated kg} = \sum \text{Allocated kg} + \sum \text{Unallocated kg}$$
   - And every gram entering Stage 3 is strictly accounted for:
     $$\sum \text{Allocated kg} = \sum \text{Delivered kg} + \sum \text{Unserved kg}$$

---

### 2. Module Interactions & Sequence

```mermaid
sequenceDiagram
    autonumber
    participant CLI as Execution CLI / Caller
    participant Core as Pipeline Orchestrator
    participant Pred as Stage 1 Prediction Service
    participant PAPS as Stage 2 PAPS 2.0 Engine
    participant Bridge as Interface Bridge
    participant VRP as Stage 3 PA-VRP Engine
    participant Audit as Stage 4 Invariant Auditor

    CLI->>Core: run(OperationalScenario)
    Core->>Core: validate_scenario(contracts)
    Core->>Pred: process_donors(donors) & process_ngos(ngos)
    Pred-->>Core: DonorPredictionResults (Surplus, RSL) & NGOPredictionResults
    Core->>PAPS: allocate(cycle_id, donations, ngos, road_matrix)
    PAPS-->>Core: AllocationCycleResult (allocations, rejections, Jain's index)
    Core->>Bridge: bridge_paps_to_routing_requests(allocations)
    Bridge-->>Core: List[ShipmentRequest]
    Core->>VRP: solve(plan_id, requests, vehicles)
    VRP-->>Core: RoutingPlan (routes, stops, margins, violations)
    Core->>Audit: audit_invariants(mass, precedence, capacity, perishability)
    Audit-->>Core: InvariantVerificationMap (All PASSED)
    Core-->>CLI: IntegratedPipelineResult (Metrics, JSON report)
```

---

### 3. Stage-Wise Functional Responsibilities

| Stage | Module Path | Inputs | Outputs | Primary Invariants |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 1** | `src.pipeline.prediction_service` | `DonorInput`, `NGOInput`, thermal & weather features | `effective_quantity_kg`, `effective_shelf_life_hours`, `effective_demand_kg` | Feature normalization via trained StandardScalers; bounds clipping $[0.5\text{h}, 720\text{h}]$ |
| **Stage 2** | `src.allocation.engine` | `Donation` list, `NGO` list, road distance matrix | `AllocationCycleResult`, allocations, rejections, fairness metrics | $\sum \text{Allocated} + \sum \text{Unallocated} = \text{Supply}$; $\text{Alloc}_i \le \text{Capacity}_i$ |
| **Stage 3** | `src.routing.engine` | `ShipmentRequest` list, `Vehicle` list, road distance/duration matrices | `RoutingPlan`, vehicle tours, stop schedules, delivery margins | Precedence (pickup before delivery); vehicle load $\le \text{Capacity}_v$; tour duration $\le 480\text{m}$; RSL margin $\ge 60\text{m}$ |
| **Stage 4** | `src.pipeline.orchestrator` | Raw stage outputs | `IntegratedPipelineResult`, comprehensive metrics dictionary | Zero modelled perishability violations; zero capacity violations; complete unserved traceability |

---

### 4. Reproducibility & File Structure

```text
src/pipeline/
├── __init__.py                # Package public API exports
├── contracts.py               # Typed dataclasses, schema validators, custom exceptions
├── prediction_service.py      # Stage 1 ML inference with provenance tags
├── orchestrator.py            # Central 4-stage pipeline orchestrator
├── baselines.py               # Comparative baselines (FCFS+NN, HPF+CW, Prop+NN)
└── scenarios.py               # 10 canonical operational integration scenarios
```

