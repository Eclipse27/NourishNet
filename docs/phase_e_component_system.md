# NOURISHNET — PHASE E: REUSABLE COMPONENT SYSTEM
## Tactical UI Components, Obsidian Telemetry Tokens & Interaction Rules

**Project:** NourishNet: AI-Driven Food Rescue, Fair Allocation and Perishability-Aware Routing  
**Phase:** Phase E — Frontend Engineering & Application Development  
**Head Commit:** `5b7a3ad033de2bc767d7549cbf7f29ab48353fe6` on branch `main`  
**Repository:** `https://github.com/Eclipse27/NourishNet`  
**Date:** November 2026  
**Status:** COMPONENT SYSTEM DOCUMENTED & VERIFIED

---

### 1. Design System Overview & Obsidian Telemetry Tokens

Extracted directly from Google Stitch Project ID `5008130344482260383` (Asset `5a94a1dad5c34d9386e07a77fbc2bc68`), the **Obsidian Telemetry** design system governs all styling, visual balance, and interaction states.

```
+-----------------------------------------------------------------------------+
| OBSIDIAN TELEMETRY PALETTE                                                  |
| Base Background:    #090A0C  [Deep Obsidian Space]                          |
| Panel Background:   #181B20  [Carbon Surface]                               |
| Elevated Surface:   #1F232B  [Hover / Modal Layer]                          |
| Hairline Border:    #30343C  [1px Solid Structural Grid]                    |
| Tactical Crimson:   #E32636  [Primary Operational Accent / Brand N]         |
| Amber Caution:      #E67E22  [Shelf Life Warning / 2h Expiry Threshold]     |
| Signal Green:       #58B887  [Safe Delivery / Nominal Subsystem Health]     |
| Telemetry Cyan:     #00E5FF  [Active Sensor Feeds / Vector Routes]          |
| Muted Foreground:   #9BA3AF  [Auxiliary Telemetry / Timestamps]             |
| Crisp Foreground:   #F3F4F6  [High-Readability Primary Metrics]             |
+-----------------------------------------------------------------------------+
```

Typography tokens enforce strict typographic hierarchy:
- **Headings & KPI Values:** `Space Grotesk`, sans-serif, uppercase, tracking tight (`tracking-wider` on labels).
- **Body & Controls:** `Inter`, sans-serif, high legibility at $12\text{px}$ and $14\text{px}$.
- **Telemetry Feeds, Timestamps, Latency, Coordinates:** `JetBrains Mono`, monospace, tabular numbers (`font-mono`).

---

### 2. Component Catalog

#### 2.1 `AppShell` (`components/AppShell.tsx`)
The master layout shell providing responsive navigation, live telemetry bars, user profile management, and quick role switching.

- **Props Interface:**
  ```typescript
  interface AppShellProps {
    children: React.ReactNode;
  }
  ```
- **Key Features:**
  - **Authoritative Brand Header:** Displays the authentic NourishNet logo (`/branding/nourishnet-logo.jpg`) with fallback to isometric emblem mark (`/branding/nourishnet-mark.png`).
  - **Categorized Sidebar:** Groups 13 screens into `OPERATIONS COMMAND`, `SPECIALISED CENTRES`, `REGISTRIES & TRACEABILITY`, `ROLE PORTALS`, and `SYSTEM & TELEMETRY`.
  - **Real-Time Clocks:** Dual-time display tracking both Local IST (`UTC+05:30`) and synchronized UTC time.
  - **Live Ping & Status Heartbeat:** Visual green pulse indicator monitoring client-server latency ($24\text{ms}$ nominal).
  - **Role Switcher Modal:** Quick switch dropdown allowing seamless testing across `ADMIN`, `DONOR`, `NGO`, and `DRIVER` states without page reload.
  - **Responsive Drawer:** Collapses smoothly on mobile screens ($<1024\text{px}$) with overlay backdrop.

#### 2.2 `CustomCursor` (`components/CustomCursor.tsx`)
A bespoke tactical telemetry cursor featuring a crimson center reticle, precision crosshairs, and a smooth lagging coordinate aura.

- **Interaction & Accessibility Specifications:**
  - **Pointer Events:** Strictly set to `pointer-events: none` across all DOM nodes, ensuring zero interference with native mouse clicks, text selection, or focus rings.
  - **Motion Reduction:** Fully integrates with `@media (prefers-reduced-motion: reduce)` to disable trailing animations when user has accessibility flags enabled.
  - **Touch & Mobile Immunity:** Automatically disables on touch devices (`@media (hover: none) and (pointer: coarse)`).
  - **Performance:** Driven by lightweight `requestAnimationFrame` with linear interpolation (`lerp = 0.15`) for silky 60fps tracking with zero CPU lag.

#### 2.3 `MapChennai` (`components/MapChennai.tsx`)
An interactive vector SVG geospatial logistics visualization of the Chennai GST Road corridor.

- **Props Interface:**
  ```typescript
  interface MapChennaiProps {
    nodes?: ChennaiNode[];
    activeRouteId?: string;
    onNodeSelect?: (node: ChennaiNode) => void;
    showDetours?: boolean;
    className?: string;
  }
  ```
- **Visual Features:**
  - **17 Geographic Nodes:** Depicts the central SRM Kattankulathur Depot, 8 verified donor nodes (hotels, caterers, college messes), and 8 verified NGO shelter recipients.
  - **PA-VRP Multi-Vehicle Routes:** Renders color-coded vector paths for Vehicle 1 (Tambaram Northern loop, `#E32636`), Vehicle 2 (Guduvanchery Central loop, `#58B887`), and Vehicle 3 (Chengalpattu Southern loop, `#00E5FF`).
  - **Railway Barrier Detour:** Highlights the Pallavaram railway crossing bottleneck with amber dashed bypass vector indicating the active PA-VRP detour calculation.
  - **Interactive Node Hover Card:** Displays real-time node metadata including latitude, longitude, address, contact lead, and active shipment assignment.

#### 2.4 `MetricTile` (`components/MetricTile.tsx`)
A high-density operational telemetry card for key performance indicators (KPIs).

- **Props Interface:**
  ```typescript
  interface MetricTileProps {
    label: string;
    value: string | number;
    unit?: string;
    trend?: {
      direction: 'up' | 'down' | 'neutral';
      value: string;
      label?: string;
    };
    status?: 'nominal' | 'warning' | 'critical' | 'neutral';
    progress?: number; // 0 - 100
    icon?: LucideIcon;
    subtext?: string;
    onClick?: () => void;
  }
  ```
- **Styling Rules:**
  - Numerical value rendered in `Space Grotesk` with tabular numerals (`tabular-nums`) to prevent layout jitter during data updates.
  - Border and background adopt subtle color glow based on `status`:
    - `nominal` -> Border `#58B887/30`, Glow `#58B887/10`
    - `warning` -> Border `#E67E22/30`, Glow `#E67E22/10`
    - `critical` -> Border `#E32636/30`, Glow `#E32636/10`

#### 2.5 `StatusBadge` (`components/StatusBadge.tsx`)
A standardized status pill indicating the health, allocation tier, or perishability condition of system entities.

- **Props Interface:**
  ```typescript
  interface StatusBadgeProps {
    status: 'nominal' | 'warning' | 'critical' | 'neutral' | 'active' | 'completed' | 'pending';
    label?: string;
    size?: 'sm' | 'md';
    pulse?: boolean;
    icon?: LucideIcon;
  }
  ```
- **Visual Rendering:** Hairline 1px border with pulsing dot indicator for real-time states (`IN_TRANSIT`, `OPTIMIZING`, `DISPATCHED`).

#### 2.6 `TelemetryTable` (`components/TelemetryTable.tsx`)
A dense, high-throughput tabular component supporting real-time filtering, column sorting, pagination, and multi-select.

- **Props Interface:**
  ```typescript
  interface ColumnDef<T> {
    key: keyof T | string;
    header: string;
    render?: (item: T) => React.ReactNode;
    sortable?: boolean;
    width?: string;
  }

  interface TelemetryTableProps<T> {
    data: T[];
    columns: ColumnDef<T>[];
    keyField: keyof T;
    onRowClick?: (item: T) => void;
    searchable?: boolean;
    searchPlaceholder?: string;
    pageSize?: number;
    emptyMessage?: string;
  }
  ```
- **Design Tokens:** Compact $36\text{px}$ row height, monospace numerical alignment, hover state with left $2\text{px}$ crimson border highlight (`hover:border-l-accent-crimson`).

---

### 3. Styling Guidelines & Tailwind Integration

All components adhere to strict utility-first styling configured in `tailwind.config.js`:

```javascript
module.exports = {
  theme: {
    extend: {
      colors: {
        obsidian: {
          DEFAULT: '#090A0C',
          panel: '#181B20',
          hover: '#1F232B',
          border: '#30343C',
          lightBorder: '#454A54',
        },
        accent: {
          crimson: '#E32636',
          crimsonGlow: 'rgba(227, 38, 54, 0.15)',
          green: '#58B887',
          amber: '#E67E22',
          cyan: '#00E5FF',
        },
      },
      fontFamily: {
        heading: ['Space Grotesk', 'sans-serif'],
        sans: ['Inter', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
    },
  },
}
```

This enforces universal consistency, zero visual drift from Google Stitch specs, and strict dark-mode readability across all 13 application screens.

