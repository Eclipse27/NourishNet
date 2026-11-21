# NOURISHNET — PHASE E: STITCH DESIGN AUDIT
## Comprehensive Design Audit of Google Stitch Project: `5008130344482260383`

**Project:** NourishNet: AI-Driven Food Rescue, Fair Allocation and Perishability-Aware Routing  
**Phase:** Phase E — Frontend Engineering & Application Development  
**Design Authority:** Google Stitch MCP Server (`projects/5008130344482260383`)  
**Audit Date:** November 2026  
**Status:** VERIFIED & RETRIEVED VIA STITCH MCP  

---

### 1. Executive Summary

Using the authenticated Google Stitch MCP connection, the authentic project repository **`5008130344482260383`** was queried and downloaded. The project contains 6 primary screens and two foundational design systems: **Obsidian Telemetry** (Asset `5a94a1dad5c34d9386e07a77fbc2bc68`) and **NourishNet Tactical Intelligence** (Asset `2d0803e75c344b43927b599f44bddb22`), together with complete HTML and Tailwind CSS structures.

No designs have been fabricated or approximated from abstract descriptions. Every layout hierarchy, color token, typographic scale, component rhythm, and spacing specification in Phase E derives directly from this upstream source.

---

### 2. Inventory of Retrieved Stitch Screens

| # | Screen / Asset Resource Name | Screen Title in Stitch | Resolution / Device | Primary Role in NourishNet |
| :-: | :--- | :--- | :-: | :--- |
| **1** | `projects/5008130344482260383/assets/5a94a1dad5c34d9386e07a77fbc2bc68` | **Obsidian Telemetry** | Global Design System | Foundational visual grammar, color hierarchy, spacing tokens, and component design tokens |
| **2** | `projects/5008130344482260383/screens/71d0c313963b4bf1af7a2966a3eb45f9` | **Operations Command Centre (Blackout × Crimson)** | 2560 × 2610 (Desktop) | Master administrative dashboard, real-time system metrics, active fleet summary |
| **3** | `projects/5008130344482260383/screens/ad75c82f405e4c91a0d39764d7e8861d` | **Pickup & Delivery Operations** | 2560 × 2848 (Desktop) | Operational consignment management, dispatch schedules, volunteer assignment |
| **4** | `projects/5008130344482260383/screens/1f12a146ae094a30bbdfd12c14279b20` | **Route Optimisation Centre** | 2560 × 2158 (Desktop) | Multi-vehicle PA-VRP routing console, Chennai node map, feasibility inspector |
| **5** | `projects/5008130344482260383/screens/fd7b91b4966944eb887d72d2955dfa6b` | **PAPS 2.0 Allocation Centre** | 2560 × 2090 (Desktop) | Algorithmic food redistribution, Jain fairness metrics, solver controls |
| **6** | `projects/5008130344482260383/screens/7c3a5aa37e154409a7187097db9ec458` | **Intelligence & Analytics** | 2560 × 2156 (Desktop) | Predictive ML surplus, demand forecasting, Arrhenius shelf-life curves |
| **Alt** | `projects/5008130344482260383/screens/9a56daf37b244dd1acc0568957fdd205` | **NourishNet Operations Command Prototype** | 1280 × 1024 (Desktop) | Interactive telemetry shell prototype |

---

### 3. Design System & Token Specifications (Obsidian Telemetry)

The **Obsidian Telemetry** system embodies a high-density, mission-critical command interface tailored for cold-chain monitoring, fleet dispatch, and perishable inventory redistribution.

#### 3.1 Color Palette & Surface Hierarchy

```
[Level 0: Root Void]        #090A0C  -> Global canvas, background framing
[Level 1: Surface Low]      #111317  -> Persistent sidebars, top headers, base panels
[Level 2: Surface Module]   #181B20  -> Workstation cards, data tables, telemetry tiles
[Level 3: Surface Elevated] #22262D  -> Active hover rows, modal flyouts, selected tabs
[Hairline Borders]          #30343C  -> Strict 1px low-contrast boundary lines
```

- **Primary Tactical Crimson:** `#E32636` (Hover: `#FF4B55`, Active: `#7D202B`) — Reserved for primary action buttons, live vehicle beacons, critical perishability alerts, and route heads.
- **Signal Health Green:** `#58B887` (Active: `#218A45`) — Used for verified safe cold chains, nominal sensor telemetry, and positive equity deltas.
- **Warning Amber:** `#E8A943` — Used for impending expiration warnings (<2h shelf life) and minor route detours.
- **High-Contrast Text:** `#F2F2F4` (Primary headlines, critical numbers, unit tags).
- **Muted Label Text:** `#A5A8AF` (Field labels, metadata, inactive tabs).
- **Subtle Outline Text:** `#68736C` (Micro-timestamps, hairline grid lines).

#### 3.2 Typography Hierarchy

- **Display & Section Headers:** `Space Grotesk` (SemiBold 600, Bold 700) with tracking `-0.01em` to `-0.02em`.
- **Operational Interface & Body:** `Inter` (Regular 400, Medium 500, SemiBold 600). Neutral grotesque proportions ensuring legibility under extreme information density.
- **Telemetry & Numbers:** `JetBrains Mono` / `Space Grotesk Mono` (`font-variant-numeric: tabular-nums`). Enforced for all coordinates, kilograms, durations, timestamps, and status codes to eliminate horizontal jitter during live streaming.
- **Iconography:** `Material Symbols Outlined` (Google Fonts standard).

#### 3.3 Layout & Spacing Rules

- **Spatial Unit:** Strict 4px scale (`0.25rem` / `4px`, `0.5rem` / `8px`, `0.75rem` / `12px`, `1rem` / `16px`).
- **Command Rail:** Fixed 64px collapsed icon rail or 256px expanded navigation sidebar.
- **Header:** 48px to 56px fixed header with UTC / local clocks, system sync ping (ms), and profile context.
- **Elevation:** Flat tonal stepping with 1px hairline borders (`#30343C`). Zero decorative drop shadows; only hard directional drop shadows for floating modals (`0 4px 16px rgba(0,0,0,0.75)`).

---

### 4. Comprehensive Page-to-Route Mapping (13 Screens)

The 13 application screens are mapped to the Next.js routing architecture:

```mermaid
flowchart TD
    subgraph Core ["Core Logistics Engine (Original Stitch)"]
        OCC["/ (Operations Command)"]
        PDO["/pickup-delivery (Pickup & Delivery)"]
        ROC["/route-optimisation (Route Optimisation)"]
        PAC["/paps-allocation (PAPS 2.0 Allocation)"]
        INA["/intelligence-analytics (Intelligence & Analytics)"]
        OBS["/telemetry (Obsidian Telemetry)"]
    end

    subgraph Custody ["Network & Custody (Custom Extended)"]
        DON["/donations (Donation Intake)"]
        NGO["/ngos (NGO Directory)"]
        QRT["/traceability (QR Traceability)"]
        ALT["/alerts (Alerts & Incidents)"]
    end

    subgraph Portals ["Role-Based Portals (Custom Extended)"]
        DPO["/portal/donor (Donor Portal)"]
        NPO["/portal/ngo (NGO Partner Portal)"]
        VDP["/portal/dispatch (Volunteer Mobile Dispatch)"]
    end
```

| Route | Screen Name | Screen Class | User Access Role | Primary Backend Connection |
| :--- | :--- | :--- | :--- | :--- |
| `/` | **Operations Command Centre** | Original Stitch | Admin, Coordinator | Phase D Orchestrator, Fleet Status |
| `/pickup-delivery` | **Pickup & Delivery Operations** | Original Stitch | Admin, Dispatcher | Shipment Requests, Consignment Records |
| `/route-optimisation`| **Route Optimisation Centre** | Original Stitch | Admin, Logistics Lead | PA-VRP Engine, OSRM Road Network |
| `/paps-allocation` | **PAPS 2.0 Allocation Centre** | Original Stitch | Admin, Allocator | PAPS 2.0 Engine, Fairness Metrics |
| `/intelligence-analytics`| **Intelligence & Analytics** | Original Stitch | Admin, Data Scientist | ML Surplus, XGBoost/RF Models |
| `/telemetry` | **Obsidian Telemetry** | Original Stitch | All (Design Reference) | System Telemetry, Design Tokens |
| `/donations` | **Donation Intake** | Custom Extended | Admin, Donor, Logistics | Donation Contracts, Validation |
| `/ngos` | **NGO Directory & Profiles** | Custom Extended | Admin, NGO Liaison | NGO Registry, Vulnerability Weights |
| `/traceability` | **QR Traceability & Custody** | Custom Extended | Admin, Field Officers | Shipment Timelines, Mock QR Signatures |
| `/alerts` | **Alerts & Incidents Centre** | Custom Extended | Admin, Field Officers | Perishability & Shift Breach Alerts |
| `/portal/donor` | **Donor Partner Portal** | Custom Extended | Food Donor | Donor Specific Donations & Analytics |
| `/portal/ngo` | **NGO Partner Portal** | Custom Extended | NGO Representative | NGO Requisition, Incoming Food |
| `/portal/dispatch` | **Volunteer Dispatch (Mobile)**| Custom Extended | Driver, Volunteer | Vehicle Route Stops, Dropoff Confirm |

---

### 5. Reusable Component Inventory

Extracted directly from the downloaded Stitch HTML patterns:

1. **`AppShell` / `Sidebar` / `Header`**:
   - Fixed 64px / 256px sidebar with categorized navigation links and active indicator (`bg-primary-container text-on-primary-container shadow-[0_0_12px_rgba(227,38,54,0.35)]`).
   - Fixed 48px header with search bar, UTC and Local time readouts, network telemetry latency badge (`LINK ACTIVE: 18ms`), notifications drawer, and role switcher dropdown.
2. **`MetricRibbon` / `MetricTile`**:
   - 5 or 6-column KPI cards with Space Grotesk tabular numerals, trend indicators, progress bars, and status dots.
3. **`TelemetryTable`**:
   - Compact 36px row height, alternating tonal surfaces, monospace numbers, status pill badges, and row hover states with left crimson border accent.
4. **`MapViewport` (Route & Fleet Console)**:
   - Chennai geospatial road-network canvas plotting Depot, Donors, NGOs, and Vehicle routes with color-coded stop sequences.
5. **`PapsSolverCard`**:
   - Equity parameters slider ($\lambda_{\text{equity}}, \lambda_{\text{perish}}$), convergence indicator, and real-time Gini/Jain fairness charts.
6. **`PredictionCard`**:
   - Model provenance tags, $R^2$ metrics, synthetic vs real data disclosures, and 24h/72h forecasting graphs.
7. **`StatusBadge`**:
   - Standardized tags: Nominal (`#58B887`), Warning (`#E8A943`), Critical (`#E32636`), Neutral (`#A5A8AF`).
8. **`CustomCursor`**:
   - Subtle desktop crimson glow follower respecting `prefers-reduced-motion` and disabled on touch devices.

---

### 6. Missing or Ambiguous Interactions in Stitch Mockups

The Stitch designs provide static UI layouts. The following functional interactions have been specified for implementation in Phase E:

1. **Static Mock City Data vs. Chennai Ground Truth:**
   - *Issue in Stitch HTML:* Some Stitch mockups contained placeholder text referencing "Madrid Metro Corridor" or "MAD-NODE-4".
   - *Phase E Implementation:* Replaced all placeholder text with genuine Chennai operational locations (SRM Kattankulathur Depot, T. Nagar, Anna Nagar, Adyar, Velachery, Ambattur, Royapettah, Tambaram, etc.) from Phase C & D datasets.
2. **Dynamic Solver Invocation:**
   - *Issue in Stitch HTML:* Buttons like "Re-optimise All Routes" and "Run PAPS 2.0 Engine" had empty `href="#"` or static alerts.
   - *Phase E Implementation:* Wired to live Next.js API route handlers executing backend scenarios and returning verifiable metrics.
3. **Role-Based Portal Access:**
   - *Issue in Stitch HTML:* All mockups assumed administrator perspective.
   - *Phase E Implementation:* Implemented client-side and API-side role simulation allowing instant switching between Administrator, Food Donor, NGO Partner, and Volunteer Driver, adapting navigation appropriately.
4. **Driver Mobile Ergonomics:**
   - *Issue in Stitch HTML:* Stitch screens were designed primarily for 2560px ultra-wide desktop monitors.
   - *Phase E Implementation:* Engineered mobile-first responsive breakpoints specifically for `/portal/dispatch` to enable single-handed field operation on smartphones.

---

### 7. Audit Conclusion

The Google Stitch project `5008130344482260383` provides a complete visual and structural foundation. All six original screens have been retrieved, their design tokens catalogued, and their component architecture extracted. Phase E will faithfully implement this design system while connecting it to the genuine Phase D algorithms and Chennai operational data.

