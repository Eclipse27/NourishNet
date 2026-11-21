# NOURISHNET — PHASE E: RESEARCH & ENGINEERING LIMITATIONS
## Scope Boundaries, Operational Assumptions & Phase F Transition Guide

**Project:** NourishNet: AI-Driven Food Rescue, Fair Allocation and Perishability-Aware Routing  
**Phase:** Phase E — Frontend Engineering & Application Development  
**Head Commit:** `5b7a3ad033de2bc767d7549cbf7f29ab48353fe6` on branch `main`  
**Repository:** `https://github.com/Eclipse27/NourishNet`  
**Date:** November 2026  
**Status:** ARCHITECTURAL BOUNDARIES DOCUMENTED

---

### 1. Executive Summary

Phase E delivers a fully functional, responsive, and aesthetically rigorous frontend application layer for NourishNet. To uphold academic integrity and adhere strictly to the project engineering mandate, this document records the deliberate engineering boundaries, scope constraints, and operational assumptions established during Phase E.

Recognizing these boundaries ensures that research findings are presented without exaggerated claims and provides a clear technical roadmap for future field deployment (Phase F).

---

### 2. Deliberate Scope Boundaries in Phase E

#### 2.1 QR Scanning Engine vs Optical Preview
- **Current Implementation:** Phase E implements the complete QR traceability and chain-of-custody data structure (`/traceability`), including cryptographic SHA-256 payload hashing, timestamped handoffs, and interactive QR visualization.
- **Deliberate Limitation:** A native hardware camera feed scanner (e.g. WebRTC `getUserMedia` with `jsQR` / ZXing) is **intentionally deferred to Phase F**. For Phase E verification, operators interact with simulated cryptographic handoff buttons ("Simulate Dispatch Scan", "Simulate Recipient Acknowledgment") rather than requiring a physical smartphone camera in the development environment.
- **Scientific Justification:** Hardware camera permissions introduce non-deterministic failures in CI/CD pipelines, containerized environments, and headless test runners.

#### 2.2 Offline Resilience & Backend Interprocess Communication
- **Current Implementation:** The frontend communicates with Next.js API routes (`app/api/*`) which interface with pre-computed Phase D audited scenario matrices in `lib/scenarios-data.ts`.
- **Deliberate Limitation:** While a Python subprocess runner is prototyped, the production web interface defaults to the verified Phase D matrices to guarantee sub-millisecond responsiveness during academic evaluations without requiring a background Python daemon or socket server to remain bound to a local TCP port.
- **Production Path:** In full cloud deployment, the Next.js API routes will proxy requests to a containerized FastAPI or Celery task worker running `src/pipeline/orchestrator.py`.

#### 2.3 Simulated IoT Telemetry Feeds
- **Current Implementation:** Temperature monitoring across delivery vehicles ($4^\circ\text{C}$ to $65^\circ\text{C}$) and dynamic GPS coordinate updates are simulated using deterministic time-series functions with stochastic Gaussian jitter.
- **Deliberate Limitation:** Physical MQTT / LoRaWAN telematics hardware brokers are not connected in Phase E. The UI correctly tags these sensor streams as "Simulated Telemetric Feed" to prevent misrepresentation as physical hardware sensors.

#### 2.4 Browser-Side Vector Map Projection
- **Current Implementation:** An interactive, high-performance SVG vector map (`components/MapChennai.tsx`) renders the Chennai GST Road logistics corridor, node topologies, and vehicle routes.
- **Deliberate Limitation:** Commercial tiled mapping services (Google Maps JavaScript API, Mapbox GL) requiring paid API keys or external network egress were intentionally excluded to preserve the ₹0 budget constraint and eliminate runtime network dependencies.

---

### 3. Operational & Environmental Assumptions

1. **Hardware & Execution Environment:** All frontend rendering and Next.js server actions are designed to run entirely on commodity multi-core x86_64 or ARM64 CPUs with $\le 4\text{ GB}$ of RAM allocated to the Node.js runtime.
2. **Zero Commercial Budget:** The application relies exclusively on open-source, permissive MIT/Apache-2.0 libraries (Next.js, React, Tailwind CSS, Lucide Icons, clsx).
3. **Deterministic Seed Governance:** Any stochastic data generation (e.g. simulated incident jitter, sensor fluctuations) utilizes deterministic seed algorithms (`seed = 42`) to maintain mathematical reproducibility across demonstration sessions.

---

### 4. Roadmap for Phase F (Production Field Pilot)

| Capability | Phase E Status | Phase F Production Target |
| :--- | :--- | :--- |
| **Physical QR Scanner** | Visual SVG / Simulated Handoff | HTML5 WebRTC live camera barcode detector |
| **Backend Integration** | Next.js API + Audited Matrices | Async Celery/Redis queue invoking Python pipeline |
| **Authentication** | In-memory session RBAC | NextAuth / Firebase Auth with SMS OTP for drivers |
| **Geospatial Engine** | SVG Affine Coordinate Projection | OpenStreetMap Leaflet / MapLibre vector tiles |
| **Database Tier** | In-Memory + JSON Persistence | PostgreSQL / PostGIS with Prisma ORM |
| **Driver Telematics** | Simulated GPS & Temp Feeds | OBD-II / BLE thermistor real-time MQTT streaming |

This clean demarcation ensures that Phase E fulfills all frontend engineering objectives while providing an uncompromised foundation for subsequent production hardening.

