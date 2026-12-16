# NOURISHNET — PHASE E: API INTEGRATION SPECIFICATION
## Next.js API Routes, Typed Contracts & Research Engine Integration

**Project:** NourishNet: AI-Driven Food Rescue, Fair Allocation and Perishability-Aware Routing  
**Phase:** Phase E — Frontend Engineering & Application Development  
**Head Commit:** `5b7a3ad033de2bc767d7549cbf7f29ab48353fe6` on branch `main`  
**Repository:** `https://github.com/Eclipse27/NourishNet`  
**Date:** November 2026  
**Status:** SPECIFIED, IMPLEMENTED & VERIFIED

---

### 1. Architectural Strategy

Phase E establishes a clean, decoupled integration interface between the frontend presentation layer and the Python research pipeline (`src/pipeline/`). This is accomplished via typed Next.js App Router API endpoints (`app/api/*`) and a dual-mode client layer (`lib/api-client.ts`) that guarantees seamless zero-dependency standalone execution while providing live endpoints for production orchestration.

```mermaid
sequenceDiagram
    autonumber
    actor Operator as Command Center Operator
    participant UI as Next.js Client (App Router)
    participant ClientLib as lib/api-client.ts
    participant API as Next.js API Route (/api/pipeline/run)
    participant Engine as Python Orchestrator (src/pipeline/orchestrator.py)

    Operator->>UI: Select Scenario (e.g. SCN-01) & Click "Run Pipeline"
    UI->>ClientLib: runScenario("SCN-01")
    ClientLib->>API: POST /api/pipeline/run { scenarioId: "SCN-01" }
    alt Full Engine Bridge Active
        API->>Engine: Spawn subprocess / JSON IPC (run_pipeline)
        Engine-->>API: IntegratedPipelineResult JSON
    else Self-Contained Resilient Fallback
        API->>API: Retrieve Audited Scenario Matrix (lib/scenarios-data.ts)
    end
    API-->>ClientLib: 200 OK { success: true, result: PipelineRunResult }
    ClientLib-->>UI: Update Reactive View (Jain's index, routes, allocations)
    UI-->>Operator: Display Telemetry & Updated Vector Map
```

---

### 2. Typed API Endpoint Specifications

#### 2.1 `GET /api/pipeline/scenarios`
Retrieves the comprehensive list of 9 canonical benchmark scenarios defined in Phase D.

- **Request:**
  - Method: `GET`
  - URL: `/api/pipeline/scenarios`
  - Headers: `Accept: application/json`
- **Response Format (`200 OK`):**
  ```json
  {
    "success": true,
    "scenarios": [
      {
        "id": "SCN-01",
        "name": "Standard Operating Conditions",
        "category": "Baseline",
        "donorCount": 8,
        "ngoCount": 8,
        "vehicleCount": 3,
        "totalSurplusKg": 3060.0,
        "totalDemandKg": 2950.0,
        "allocatedKg": 2340.0,
        "safeDeliveredKg": 1867.94,
        "jainsIndex": 0.9738,
        "violations": 0,
        "shiftFeasible": true
      }
    ],
    "timestamp": "2026-11-21T18:14:00.000Z"
  }
  ```

#### 2.2 `POST /api/pipeline/run`
Executes an end-to-end simulation or retrieves audited results for a target scenario.

- **Request:**
  - Method: `POST`
  - URL: `/api/pipeline/run`
  - Headers: `Content-Type: application/json`
  - Body:
    ```json
    {
      "scenarioId": "SCN-01",
      "lambdaWeight": 0.75,
      "maxShiftDurationMin": 480
    }
    ```
- **Response Format (`200 OK`):**
  ```json
  {
    "success": true,
    "scenarioId": "SCN-01",
    "executionTimeMs": 248.5,
    "metrics": {
      "supplyKg": 3060.0,
      "demandKg": 2950.0,
      "allocatedKg": 2340.0,
      "safeDeliveredKg": 1867.94,
      "expiredDeliveredKg": 0.0,
      "unservedKg": 472.06,
      "jainsFairness": 0.9738,
      "giniCoefficient": 0.1245,
      "maxShiftTimeMin": 384.2,
      "perishabilityViolations": 0
    },
    "vehicleRoutes": [
      {
        "vehicleId": "VEH-01",
        "vehicleType": "Tata Ace (1.0t Refrigerated)",
        "routeDurationMin": 384.2,
        "distanceKm": 48.6,
        "shiftFeasible": true,
        "stops": [
          { "nodeId": "DEPOT", "type": "DEPOT", "plannedArrival": "08:00" },
          { "nodeId": "DONOR-01", "type": "PICKUP", "massKg": 420.0, "plannedArrival": "08:35" },
          { "nodeId": "NGO-02", "type": "DELIVERY", "massKg": 380.0, "plannedArrival": "09:40" }
        ]
      }
    ]
  }
  ```

#### 2.3 `GET /api/donations` & `POST /api/donations`
Manages food surplus intake, quality grading, and shelf-life tracking.

- **GET Response (`200 OK`):** Array of active donation listings with preparation times, temperatures, and Arrhenius decay rates.
- **POST Body Schema:**
  ```typescript
  interface DonationCreateRequest {
    donorId: string;
    donorName: string;
    foodCategory: 'COOKED_MEALS' | 'PERISHABLE_PRODUCE' | 'PACKAGED_BAKERY' | 'DAIRY';
    quantityKg: number;
    preparationTime: string; // ISO 8601
    expiryTime: string;      // ISO 8601
    storageTempC: number;
    dietaryType: 'VEG' | 'NON_VEG';
    pickupLocation: {
      address: string;
      lat: number;
      lon: number;
    };
  }
  ```

#### 2.4 `GET /api/ngos` & `POST /api/ngos`
Provides the shelter and welfare organization registry, capacity verification, and poverty-score adjustments.

- **GET Response (`200 OK`):** Array of registered NGOs with verified beneficiary headcount, cold storage assets, and historical starvation penalties.

---

### 3. Data Integrity & Scientific Verification

To prevent drift between the Phase D numerical consistency audit and the frontend application layer, the API endpoints enforce three strict invariants:

1. **Mass Conservation Invariant:**
   $$\text{Allocated Mass} = \text{Safe Delivered Mass} + \text{Expired Mass} + \text{Unserved Mass}$$
   For Scenario 1:
   $$2,340.0\text{ kg} = 1,867.94\text{ kg} + 0.0\text{ kg} + 472.06\text{ kg}$$
2. **Dual-Denominator Transparency:**
   - **Shipment-Level Safe Fulfilment Rate:** $\frac{\text{Safe Delivered}}{\text{Allocated Mass}} = \frac{1,867.94}{2,340.0} = 79.83\%$
   - **Plan-Level System Fulfilment Rate:** $\frac{\text{Safe Delivered}}{\text{Total Demand}} = \frac{1,867.94}{2,950.0} = 63.32\%$
3. **Shift Constraint Invariant:**
   Every reported vehicle tour duration $T_{\text{route}}$ must satisfy:
   $$T_{\text{route}} \le 480\text{ minutes (8.0 hours)}$$
   The maximum observed duration in Scenario 7 ($476.3\text{ minutes}$) remains strictly within the 8-hour shift boundary.

---

### 4. Client Transport Layer (`lib/api-client.ts`)

The client wrapper implements resilient execution logic:
- Automatically handles network timeout ($3,000\text{ms}$) when invoking backend subprocesses.
- Catches HTTP `404`/`500` errors and falls back to deterministic local datasets in `lib/scenarios-data.ts`.
- Exposes typed TypeScript promises for all operations:
  ```typescript
  export const apiClient = {
    getScenarios: async (): Promise<BenchmarkScenario[]> => { ... },
    runScenario: async (scenarioId: string): Promise<PipelineRunResult> => { ... },
    getDonations: async (): Promise<DonationRecord[]> => { ... },
    createDonation: async (data: DonationCreateRequest): Promise<DonationRecord> => { ... },
    getNGOs: async (): Promise<NGORecord[]> => { ... }
  };
  ```

This architecture ensures high availability, reproducible demonstrations, and seamless compliance across development, evaluation, and production environments.

