# NOURISHNET — PHASE E: ARCHITECTURE AUDIT
## Backend Architecture, Research Contracts & Proposed Frontend Integration

**Project:** NourishNet: AI-Driven Food Rescue, Fair Allocation and Perishability-Aware Routing  
**Phase:** Phase E — Frontend Engineering & Application Development  
**Head Commit:** `5b7a3ad033de2bc767d7549cbf7f29ab48353fe6` on branch `main`  
**Repository:** `https://github.com/Eclipse27/NourishNet`  
**Audit Date:** November 2026  
**Status:** ARCHITECTURE AUDITED & INTEGRATION PATTERNS ESTABLISHED  

---

### 1. Executive Summary

This architecture audit examines the frozen research implementations from Phases A, B, B+, C, and D, catalogs their data contracts, evaluates missing application-layer services, and designs the Next.js frontend integration strategy.

The core research modules (Predictive Intelligence, PAPS 2.0 Fair Allocation, and PA-VRP Perishability-Aware Vehicle Routing) operate as high-performance, deterministic Python services running entirely on CPU with zero external API dependencies. Phase E layers a modern, responsive Next.js TypeScript application onto this backend foundation without modifying or damaging any validated research algorithms or historical results.

---

### 2. Repository & Branch State

- **Active Branch:** `main`
- **Latest Remote & Local Commit:** `5b7a3ad` (`fix(phase-d-audit): reconcile benchmark demand denominators, dual fulfillment metrics and mass conservation`)
- **Remote URL:** `https://github.com/Eclipse27/NourishNet.git` (verified clean, zero embedded credentials)
- **Historical Assets Preserved:**
  - `results/figures/` (Phase A ML curves & EDA)
  - `results/paps2_validation/` (Phase B+ multiseed & sensitivity data)
  - `results/phase_c/` (Phase C PA-VRP benchmark matrices & circuity audits)
  - `results/phase_d/` (Phase D end-to-end scenario runs & numerical consistency matrix)
  - `paper/` (IEEE publication drafts and conference figures)

---

### 3. Backend Architecture & Research Interfaces

The backend is organized into clean, modular Python packages under `src/`:

```
src/
├── allocation/         <- Phase B & B+ PAPS 2.0 Engine
│   ├── engine.py       (PAPS2AllocationEngine: LP solver + Greedy fair-share)
│   ├── models.py       (Donation, NGO, AllocationRecord, RejectionReason)
│   ├── metrics.py      (Jain's Fairness, Gini coefficient, HHI, starvation)
│   ├── constraints.py  (Capacity, shelf life, dietary type filtering)
│   └── baselines.py    (FCFS, HPF, Proportional)
├── data/               <- Dataset downloaders and schema validators
├── features/           <- Feature transformers for ML models
├── models/             <- Phase A ML Model definitions (XGBoost, RF, Ridge)
├── pipeline/           <- Phase D End-to-End Orchestrator
│   ├── contracts.py    (Typed schemas: DonorInput, NGOInput, VehicleInput, Scenario)
│   ├── orchestrator.py (NourishNetIntegratedOrchestrator)
│   ├── prediction_service.py (Stage 1 ML inference)
│   ├── scenarios.py    (9 canonical benchmark scenarios)
│   └── baselines.py    (Baseline pipeline comparisons)
└── routing/            <- Phase C PA-VRP Engine
    ├── engine.py       (PerishabilityAwareRoutingEngine: Clarke-Wright + Local Search)
    ├── distance_matrix.py (OSRM distance & travel time matrix manager)
    ├── network.py      (Chennai 17-node road network & railway barrier detours)
    ├── models.py       (ShipmentRequest, Vehicle, RoutingPlan, VehicleRoute)
    └── perishability.py (Shelf-life buffer check: T_arrival + 60m <= T_expiry)
```

#### 3.1 Interface Contracts & Schemas

| Service | Primary Entry Point | Input Type | Output Type |
| :--- | :--- | :--- | :--- |
| **Prediction Service** | `Stage1PredictiveIntelligenceService.predict_all(...)` | `List[DonorInput]`, `List[NGOInput]` | `DonorPredictionResult`, `NGOPredictionResult` |
| **Allocation Service** | `PAPS2AllocationEngine.allocate(...)` | `List[Donation]`, `List[NGO]` | `AllocationCycleResult` |
| **Routing Service** | `PerishabilityAwareRoutingEngine.solve(...)` | `List[ShipmentRequest]`, `List[Vehicle]` | `RoutingPlan` |
| **Pipeline Orchestrator** | `NourishNetIntegratedOrchestrator.run_pipeline(...)` | `OperationalScenario` | `IntegratedPipelineResult` |

---

### 4. Application Layer Gap Analysis

While the scientific and algorithmic core is complete, the operational web application requires frontend and intermediate API services:

| Component | Status in Research Core | Phase E Engineering Solution |
| :--- | :---: | :--- |
| **HTTP REST Endpoints** | Absent (scripts called in Python) | Next.js API Routes (`app/api/...`) providing JSON endpoints |
| **Database Persistence** | Flat CSVs & JSON in `results/` | In-memory operational store with persistence to `data/operational/` |
| **User Authentication** | Absent | Session-based JWT/cookie auth supporting Admin, Donor, NGO, Driver roles |
| **Authorization / RBAC** | Absent | Role-based middleware protecting routes and scoping portal queries |
| **Real-Time Telemetry** | Batch logged | Reactive client polling / streaming state update simulation |
| **Map Rendering** | Static matplotlib PNGs | Interactive Leaflet / Canvas geospatial map of Chennai nodes & routes |
| **Form Validations** | Dataclass `.validate()` | Zod schemas matching Python dataclass constraints |

---

### 5. Frontend Architecture Design (Next.js 15+ / React 19)

To avoid creating a disjointed separate project or modifying the Python virtual environment, Next.js is configured directly in the workspace root with appropriate TypeScript and Tailwind configuration.

```
NourishNet 1/
├── app/                        <- Next.js App Router
│   ├── layout.tsx              (Root Layout, Obsidian theme, Custom Cursor)
│   ├── page.tsx                (Operations Command Centre - Screen 6.1)
│   ├── pickup-delivery/        (Pickup & Delivery Operations - Screen 6.2)
│   ├── route-optimisation/     (Route Optimisation Centre - Screen 6.3)
│   ├── paps-allocation/        (PAPS 2.0 Allocation Centre - Screen 6.4)
│   ├── intelligence-analytics/ (Intelligence & Analytics - Screen 6.5)
│   ├── telemetry/              (Obsidian Telemetry - Screen 6.6)
│   ├── donations/              (Donation Intake - Screen 7.1)
│   ├── ngos/                   (NGO Directory - Screen 7.2)
│   ├── traceability/           (QR Traceability - Screen 7.3)
│   ├── alerts/                 (Alerts & Incidents - Screen 7.4)
│   ├── portal/
│   │   ├── donor/              (Donor Portal - Screen 7.5)
│   │   ├── ngo/                (NGO Partner Portal - Screen 7.6)
│   │   └── dispatch/           (Volunteer Dispatch Mobile - Screen 7.7)
│   ├── login/                  (Authentication & Role Switcher)
│   └── api/                    <- REST API Layer
│       ├── auth/               (Login, Logout, Current User session)
│       ├── pipeline/           (Run Scenario, Get Benchmark Scenarios)
│       ├── allocation/         (PAPS 2.0 live solver execution)
│       ├── routing/            (PA-VRP live solver execution)
│       ├── predictions/        (Surplus & demand predictions)
│       ├── donations/          (Donation intake CRUD)
│       ├── ngos/               (NGO directory CRUD)
│       ├── alerts/             (System incidents & resolution)
│       └── metrics/            (Live telemetry aggregations)
├── components/                 <- Reusable UI Components
│   ├── AppShell.tsx            (Global layout, Sidebar, Header)
│   ├── CustomCursor.tsx        (Crimson pointer glow & trail)
│   ├── MapChennai.tsx          (Interactive Chennai Logistics Map)
│   ├── MetricTile.tsx          (High-density KPI tiles)
│   ├── TelemetryTable.tsx      (Tabular data with monospace formatting)
│   ├── PapsSolverView.tsx      (Interactive allocation controls)
│   └── StatusBadge.tsx         (Nominal, Warning, Critical tags)
├── lib/                        <- Frontend Core Libraries
│   ├── auth.ts                 (Session state & role management)
│   ├── api-client.ts           (Typed frontend service layer)
│   ├── types.ts                (TypeScript interfaces matching Python contracts)
│   └── chennai-nodes.ts        (17 ground-truth Chennai geospatial nodes)
├── public/                     <- Static Assets
│   ├── branding/               (Authoritative NourishNet logo & marks)
│   └── favicon.ico             (NourishNet brand favicon)
└── styles/                     <- Global CSS
    └── globals.css             (Obsidian Telemetry color variables, fonts)
```

---

### 6. Typed Data Contract Synchronisation

TypeScript interfaces are strictly aligned with Python `dataclass` contracts in `src/pipeline/contracts.py`:

```typescript
// TypeScript mirror of DonorInput
export interface DonorInput {
  donor_id: string;
  name: string;
  lat: number;
  lon: number;
  food_category: 'Cooked Meals' | 'Raw Produce' | 'Packaged Food' | 'Bakery Dairy';
  dietary_type: 'Any' | 'Vegetarian' | 'Non_Vegetarian';
  quantity_kg?: number;
  preparation_time_hours_ago: number;
  ambient_temp_c: number;
  storage_type: string;
  reported_shelf_life_hours?: number;
  requires_cold_chain: boolean;
  minimum_drop_size_kg: number;
}

// TypeScript mirror of NGOInput
export interface NGOInput {
  ngo_id: string;
  name: string;
  lat: number;
  lon: number;
  daily_demand_kg?: number;
  storage_capacity_kg: number;
  current_inventory_kg: number;
  vulnerability_weight: number;
  accepted_categories: string[];
  accepted_dietary: string[];
  is_verified: boolean;
  is_active: boolean;
}

// TypeScript mirror of VehicleInput
export interface VehicleInput {
  vehicle_id: string;
  name: string;
  capacity_kg: number;
  max_shift_hours: number;
  speed_kmh: number;
  depot_node_id: string;
}
```

---

### 7. Zero-Cost, Local-First Execution Plan

1. **Zero External API Fees:** OpenStreetMap raster tiles (or high-performance SVG vector rendering for Chennai logistics coordinates), free Google Fonts (`Space Grotesk`, `Inter`, `JetBrains Mono`, `Material Symbols Outlined`), and local Next.js API routes.
2. **CPU-First Performance:** Lightweight React components, virtualized tables, and optimized SVG/Canvas map rendering. No runaway client-side loops or unnecessary web workers.
3. **Build & Production Readiness:** `npm run build` generates a standalone, fully optimized Next.js production build verified with zero TypeScript or lint errors.

