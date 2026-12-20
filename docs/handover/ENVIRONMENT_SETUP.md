# Environment setup

Everything below was run successfully during the release audit (2026-12-17) unless it
says otherwise. Secret values are never written here; see section 5 for where they live.

## 1. Platform used for development and verification

| Item | Value |
|---|---|
| OS | Ubuntu 24.04.5 LTS (Linux container, x86_64) |
| Python | 3.13.18 (CI and the API Docker image use Python 3.13) |
| Node.js | 22.23.5 (CI and the web Docker image use Node 22); npm 10.9.9 |
| PostgreSQL | 16.15 locally; `postgres:16-alpine` in docker compose and CI; Neon PostgreSQL 16 in production |
| Docker | 29.9.3 (Compose v2) |
| Browser for e2e | Playwright Chromium (`@playwright/test` 1.63.0) |

Windows/macOS were not tested. The commands are standard and should work there with
`python`/`py` in place of `python3` and `venv\Scripts\activate` on Windows.

## 2. Dependencies

* **Python research stack:** `requirements.txt` (numpy, pandas, scipy,
  `scikit-learn==1.9.1` — **must stay pinned**, the pickled models in `models/` fail to
  load with 1.10 — joblib, networkx, matplotlib, seaborn, openpyxl, requests, psutil).
* **API:** `api/requirements.txt` (fastapi, uvicorn[standard], sqlalchemy, alembic,
  psycopg[binary], PyJWT, httpx, qrcode[pil], networkx, scikit-learn==1.9.1).
* **Optional research extras:** `requirements-research.txt` (xgboost, ortools) — only
  for retraining models (`src/models/*/train_*.py`) and `scripts/run_ortools_comparison.py`.
* **Exact versions** of the environment where all checks passed:
  `docs/handover/pip-freeze-verified.txt` (reference only; install from the requirement
  files).
* **Web:** `package.json` + `package-lock.json` (always install with `npm ci`). Resolved
  key versions: next 14.2.35, react 18.3.1, typescript 5.9.3, tailwindcss 3.4.19, leaflet
  1.9.4, react-leaflet 4.2.1, jose 5.9.6, qrcode 1.5.4, jsqr 1.4.0, @playwright/test
  1.63.0, eslint 8.57.1, eslint-config-next 14.2.20.

## 3. Installation

```bash
git clone https://github.com/Eclipse27/NourishNet.git && cd NourishNet

# Python (research + API + tests)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r api/requirements.txt pytest
# optional, only for model retraining / OR-Tools benchmark
pip install -r requirements-research.txt

# Web
npm ci
npx playwright install chromium      # only for e2e tests (add --with-deps on a fresh Linux box)

cp .env.example .env                  # then edit values (never commit .env)
```

## 4. Environment variables (names only)

### API (`api/config.py`)

| Name | Default | Purpose |
|---|---|---|
| `APP_ENV` | `development` | `production` turns off demo accounts and requires `JWT_SECRET` (min 32 chars) |
| `DATABASE_URL` | `sqlite:///<repo>/nourishnet.db` | PostgreSQL URL in production (`postgresql://...`, rewritten to psycopg 3) |
| `JWT_SECRET` | random per process (dev only) | HS256 signing key; **same value on the web server** |
| `JWT_EXPIRE_MINUTES` | `480` | token lifetime |
| `CORS_ORIGINS` | `http://localhost:3000` | comma-separated allowed origins |
| `CREATE_TABLES_ON_START` | `true` | create tables at start (set `false` when Alembic manages schema, as in production) |
| `SEED_ON_START` | `true` | run the seeder at start |
| `SEED_NETWORK` | `true` | seed the 17 sites and 4 vans if missing |
| `SEED_DEMO_ACCOUNTS` | `true` unless `APP_ENV=production` | seed `*@demo.nourishnet.local` accounts |
| `DEMO_PASSWORD` | `demo1234` | password of seeded demo accounts (local only) |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_NAME` | unset / unset / `Administrator` | bootstrap administrator created on first start |
| `ALLOW_SELF_SIGNUP` | `true` | allow public donor/NGO sign-up |
| `ENFORCE_MIN_DROP` | `false` | research flag default for live runs |
| `ENFORCE_SHIFT_IN_INSERTION` | `false` | research flag default for live runs (`true` in production) |
| `PORT` | `8000` | port used by the Docker command |

### Web (Next.js)

| Name | Purpose |
|---|---|
| `NOURISHNET_API_URL` | server-side base URL of the API (route handlers and proxy) |
| `JWT_SECRET` | verifies the session JWT in `middleware.ts` / `lib/session.ts` (must equal the API's) |
| `NEXT_PUBLIC_API_PUBLIC_URL` | public API URL the browser pings at `/livez` to wake it (build-time) |
| `NEXT_PUBLIC_OSRM_URL` | optional own OSRM server for drawn road geometry (default: public demo server) |
| `COOKIE_INSECURE` | `1` only when serving over plain http in production mode (local docker / e2e) |
| `NEXT_PUBLIC_SHOW_DEMO_PASSWORD` | set on Vercel and in `.env.example`, but **no code reads it any more** (checked with grep on 2026-12-20) |
| `E2E_API_PORT`, `E2E_WEB_PORT` | Playwright ports (defaults 8010 / 3010) |

### docker compose

`POSTGRES_PASSWORD` (default `nourishnet-local` if unset), plus the API/web variables
above via `.env`.

### What is configured in production (names only, read on 2026-12-20)

* **Render service `nourishnet-api`:** `ADMIN_EMAIL`, `ADMIN_NAME`, `ADMIN_PASSWORD`,
  `APP_ENV`, `CORS_ORIGINS`, `CREATE_TABLES_ON_START`, `DATABASE_URL`,
  `ENFORCE_SHIFT_IN_INSERTION`, `JWT_SECRET`, `SEED_DEMO_ACCOUNTS`, `SEED_NETWORK`.
* **Vercel project `nourishnet` (production + preview):** `JWT_SECRET` (sensitive),
  `NEXT_PUBLIC_API_PUBLIC_URL`, `NEXT_PUBLIC_SHOW_DEMO_PASSWORD`, `NOURISHNET_API_URL`.

## 5. Where the secret values are

Not in Git (verified: no production secret appears anywhere in Git history). They are in:
* Render dashboard -> `nourishnet-api` -> Environment (`DATABASE_URL`, `JWT_SECRET`,
  `ADMIN_PASSWORD`, ...).
* Vercel dashboard -> `nourishnet` -> Settings -> Environment Variables (`JWT_SECRET` is
  "sensitive": write-only, cannot be read back; copy it from Render if needed).
* Neon console -> project `nourishnet` -> Connection details (`DATABASE_URL`).
* Review-account passwords: given to the owner in the Claude chat on 2026-12-16; the
  owner was advised to change them. They are not stored in the repository.
* The previous agent kept copies in a temporary session folder that will be deleted
  when the Claude session ends. **Do not rely on it.**

## 6. Database initialization

* **Local quick start (SQLite):** nothing to do; `uvicorn api.main:app` creates
  `nourishnet.db`, tables, the 17-site network, vans and demo accounts.
* **PostgreSQL (recommended for anything shared):**
  ```bash
  export DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/nourishnet
  export CREATE_TABLES_ON_START=false
  alembic -c api/alembic.ini upgrade head     # creates/updates the schema
  alembic -c api/alembic.ini check            # should print "No new upgrade operations detected."
  uvicorn api.main:app --port 8000            # seeds network (+ admin if ADMIN_* set)
  ```
* **New migration after changing `api/models.py`:**
  `alembic -c api/alembic.ini revision --autogenerate -m "<what>"`, review the file, then
  `upgrade head`. Run `alembic check` on both PostgreSQL and SQLite.

## 7. Running the app

```bash
# Backend (from the repository root)
uvicorn api.main:app --reload --port 8000              # http://localhost:8000/docs

# Frontend (second terminal)
NOURISHNET_API_URL=http://localhost:8000 npm run dev   # http://localhost:3000
#   for the role guard to verify tokens, also export the same JWT_SECRET in both terminals

# Everything in Docker (PostgreSQL + API + web on http://localhost:3000)
cp .env.example .env   # set JWT_SECRET, POSTGRES_PASSWORD, DEMO_PASSWORD
docker compose up --build
```

Local demo sign-ins (only when demo accounts are seeded): `dispatch@`, `donor.d03@`,
`ngo.n03@`, `driver.v04@`, `admin@demo.nourishnet.local`, password = `DEMO_PASSWORD`.

Production-mode web server: `npm run build && node .next/standalone/server.js`
(`next start` warns because the config uses `output: "standalone"`; it still works for
tests).

## 8. Testing and verification

```bash
pytest -q                                              # 71 tests (44 research + 27 API), SQLite
TEST_DATABASE_URL=postgresql://USER:PW@HOST:5432/DB pytest -q tests/http_api   # API on PostgreSQL (27)
pytest tests/test_integrated_pipeline.py tests/test_paps_allocation.py \
       tests/test_paps_validation_edge_cases.py tests/test_routing_engine.py      # original 38
python scripts/verify_audit_reproduces.py              # must end "RESULT: PASS"; writes only to a temp dir
python scripts/export_frontend_data.py --check         # web data matches audited CSVs (8 x OK)
npm run lint && npx tsc --noEmit && npm run build
npx playwright test --trace off                        # 6 e2e tests; starts API (8010) + web (3010) itself
docker compose build                                   # images build
git status -- results data models paper                # must show nothing (audited files untouched)
```

CI (`.github/workflows/ci.yml`) runs all of these on every push and pull request in four
jobs: research tests + audit + export check + "results untouched"; API tests on
PostgreSQL and SQLite + Alembic migration; lint, tsc, build, Playwright; Docker build.

## 9. Deployment (summary; full guide `docs/deployment.md`)

* **Website:** Vercel project `nourishnet`, linked to GitHub, production branch `main`,
  deploys automatically on push.
* **API:** Render web service `nourishnet-api` (`srv-dch7jqqvcj2c73a6kmgg`), Docker,
  free plan, region Singapore, branch `main`, health check `/livez`. **Pushes do not
  trigger a deploy at present**: Render dashboard -> Manual Deploy -> Deploy latest commit.
  Config as code: `render.yaml`.
* **Database:** Neon project `nourishnet` (`summer-moon-86749260`), PostgreSQL 16,
  `aws-ap-southeast-1`.
* **Migrations** run automatically at API start (Docker `CMD`).
