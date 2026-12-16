# Architecture

NourishNet has three layers. The research pipeline in `src/` is unchanged in
behaviour; the API wraps it and the web app talks only to the API (or, when the API
is unavailable, to recorded runs exported from the audited CSVs).

```mermaid
flowchart LR
  subgraph Browser
    SC[Showcase pages<br/>/ /system /models /allocation<br/>/routing /results /data /limitations /paper]
    APP[Dispatcher app<br/>/app/*]
    MOB[Mobile apps<br/>/m/donor /m/ngo /m/driver]
  end
  subgraph Web["Next.js 14 (web)"]
    MW[middleware.ts<br/>role guard]
    RH[Route handlers<br/>/api/auth/* /api/nn/* /api/status]
    GEN[(lib/generated/*.json<br/>audited CSVs + recorded runs)]
  end
  subgraph API["FastAPI (api/)"]
    AUTH[auth: PBKDF2 + JWT HS256]
    PIPE[pipeline_service]
    CRUD[donors / ngos / donations /<br/>shipments / custody]
    CUS[custody.py<br/>SHA-256 hash chain]
  end
  subgraph Research["Research pipeline (src/)"]
    S1[Stage 1 prediction<br/>prediction_service.py]
    S2[Stage 2 PAPS 2.0<br/>allocation/engine.py]
    S3[Stage 3 PA-VRP<br/>routing/engine.py]
    S4[Stage 4 verify<br/>orchestrator.py]
  end
  DB[(PostgreSQL<br/>SQLite in dev)]
  OSM[(OpenStreetMap tiles)]
  OSRM[(OSRM demo server<br/>optional geometry)]
  MAT[(results/phase_c/matrices<br/>OSRM distance/time)]

  SC --> GEN
  APP --> MW --> RH
  MOB --> MW
  APP -. fallback .-> GEN
  RH -->|Bearer JWT from httpOnly cookie| AUTH
  RH --> CRUD
  RH --> PIPE
  PIPE --> S1 --> S2 --> S3 --> S4
  S2 --> MAT
  S3 --> MAT
  PIPE --> DB
  CRUD --> DB
  CRUD --> CUS
  APP --> OSM
  APP -. toggle .-> OSRM
```

## Components

| Layer | Path | Responsibility |
|---|---|---|
| Research | `src/pipeline/orchestrator.py` | Stage 1-4 orchestration; two opt-in flags (`enforce_min_drop_size`, `enforce_shift_limit_in_insertion`), both default `False` |
| Research | `src/pipeline/serialization.py` | Full-plan JSON view (lots, allocations, shipments, routes with arrival times and margins) |
| Research | `src/pipeline/display.py` | Generic site labels for UIs (no real organisation names) |
| API | `api/main.py` | FastAPI app, lifespan (create tables, seed) |
| API | `api/services/pipeline_service.py` | Builds an `OperationalScenario` from a scenario id, a custom payload, or the open donations in the DB; runs the pipeline; persists run, shipments and the first custody records |
| API | `api/custody.py` | Pure hash-chain functions, mirrored in `lib/custody.ts` for in-browser verification |
| API | `api/alembic/` | Migrations (PostgreSQL in production) |
| Web | `middleware.ts`, `lib/session.ts` | Session from cookie, role guard per path |
| Web | `app/api/nn/[...path]` | Proxy to FastAPI that adds the bearer token (token never reaches JS) |
| Web | `components/RunProvider.tsx` | Chooses what every app screen shows: latest live run, or a recorded run (always labelled) |
| Web | `components/SiteMapInner.tsx` | Leaflet + OSM; straight segments, optional OSRM road geometry with fallback |
| Web | `components/QrScanner.tsx` | Camera scanning (jsQR) with manual entry |
| Data | `scripts/export_frontend_data.py` | CSV -> JSON export; re-runs scenarios 1-9 and refuses to export if they do not reproduce |

## Distances for new sites

The OSRM matrix covers the 17 research sites. Donors and NGOs created through the
API get haversine x 1.166 (the research code's median circuity) and 25 km/h
(`SiteAwareDistanceManager`). A lot posted by a research site (id `DON_03#12`) reuses
that site's OSRM row, so API runs of the canonical scenarios reproduce the audited
numbers exactly (tested in `tests/http_api`).

## Deployment topology

```mermaid
flowchart LR
  U[Users] --> V[Vercel: Next.js]
  V -->|NOURISHNET_API_URL| R[Render/Railway: Dockerfile.api]
  R --> P[(Managed PostgreSQL)]
```

Local: `docker compose up --build` runs PostgreSQL, API (port 8000) and web (port 3000).
