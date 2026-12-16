# Sequence diagrams

## 1. End-to-end rescue cycle

```mermaid
sequenceDiagram
  autonumber
  actor Donor
  actor Dispatcher
  actor Driver
  actor NGO
  participant Web as Next.js
  participant API as FastAPI
  participant P as Pipeline (src/)
  participant DB as PostgreSQL

  Donor->>Web: Post surplus (category, kg, prepared, temp)
  Web->>API: POST /donations (Bearer JWT)
  API->>P: Stage 1 predict_shelf_life()
  API->>DB: INSERT donation (OPEN, predicted RSL)
  API-->>Donor: shelf life estimate

  Dispatcher->>Web: Run pipeline (open donations, flags)
  Web->>API: POST /pipeline/run {use_open_donations}
  API->>P: Stage 1 -> PAPS 2.0 -> PA-VRP -> verify
  P-->>API: IntegratedPipelineResult
  API->>DB: INSERT run, shipments, custody POSTED + ALLOCATED
  API-->>Web: run (metrics, invariants, runtime_seconds)

  Donor->>Web: Show label QR (NNSHIP:code:token)
  Driver->>Web: Scan label at pickup (camera or manual)
  Web->>API: POST /shipments/{code}/scan {pickup, qr_payload}
  API->>DB: status PICKED_UP, custody PICKED_UP (prev_hash = last hash)
  Driver->>Web: Scan label at drop
  Web->>API: POST /shipments/{code}/scan {deliver}
  API->>DB: status DELIVERED, custody DELIVERED
  NGO->>Web: Confirm receipt (optional scan)
  Web->>API: POST /shipments/{code}/confirm
  API->>DB: status RECEIVED, custody RECEIVED
  Dispatcher->>Web: Traceability: re-check chain
  Web->>Web: WebCrypto SHA-256 over canonical records
  Web->>API: GET /shipments/{code} (server chain_ok)
```

## 2. Sign-in and role guard

```mermaid
sequenceDiagram
  actor U as User
  participant B as Browser
  participant N as Next.js
  participant A as FastAPI
  U->>B: email + password
  B->>N: POST /api/auth/login
  N->>A: POST /auth/login
  A-->>N: access_token (JWT: role, site ids, exp)
  N-->>B: Set-Cookie nn_token (httpOnly, SameSite=Lax)
  B->>N: GET /app/routes
  N->>N: middleware: verify JWT (JWT_SECRET) and role
  alt allowed
    N-->>B: page
    B->>N: GET /api/nn/runs/latest
    N->>A: GET /runs/latest (Authorization: Bearer)
  else not signed in / wrong role
    N-->>B: 307 /signin or role home
  end
```

## 3. API unavailable (recorded fallback)

```mermaid
sequenceDiagram
  participant B as Browser (RunProvider)
  participant N as Next.js
  participant A as FastAPI
  B->>N: GET /api/nn/runs/latest
  N-xA: connection refused
  N-->>B: 503 api_unreachable
  B->>B: use lib/generated/recorded_runs.json (S1)
  B->>B: banner "API unreachable. Showing a recorded run."
```
