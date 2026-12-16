# Setup guide

## Requirements

* Python 3.12+ (tested 3.13) and Node.js 20+ (tested 22)
* Optional: Docker with Compose v2 for the full stack
* `scikit-learn` must be **1.9.1**: the models in `models/` were pickled with it and fail
  to load with 1.10 (`requirements.txt` pins it).

## 1. Research pipeline only

```bash
pip install -r requirements.txt
pytest tests --ignore=tests/http_api        # research + flag tests
python scripts/verify_audit_reproduces.py   # audit re-run, writes only to a temp dir
```

## 2. API + web locally (SQLite)

```bash
pip install -r requirements.txt -r api/requirements.txt
export JWT_SECRET=$(python -c "import secrets;print(secrets.token_urlsafe(48))")
uvicorn api.main:app --reload --port 8000          # creates nourishnet.db and seeds demo data

npm ci
NOURISHNET_API_URL=http://localhost:8000 JWT_SECRET=$JWT_SECRET npm run dev   # http://localhost:3000
```

Sign in at `/signin` with a demo account (password `demo1234` unless `DEMO_PASSWORD`
was set before the first seed). Without the API, use **Browse recorded runs**.

Reset the dev database: `python -m api.seed --reset`.

## 3. Full stack with Docker

```bash
cp .env.example .env     # set JWT_SECRET, POSTGRES_PASSWORD, DEMO_PASSWORD
docker compose up --build
# web http://localhost:3000 · API http://localhost:8000/docs
```

The API container runs `alembic upgrade head`, then seeds (idempotent) and serves.

## 4. Deploy (not done by this branch; instructions only)

**API on Render**: New > Blueprint > this repository (`render.yaml`). It creates a
PostgreSQL database and a Docker web service from `Dockerfile.api`. Set `JWT_SECRET`,
`DEMO_PASSWORD` and `CORS_ORIGINS=https://<your-vercel-domain>` in the dashboard.
Railway works the same with `railway.json` plus a PostgreSQL plugin (`DATABASE_URL`).

**Web on Vercel**: import the repository (framework Next.js, `vercel.json`). Set
environment variables `NOURISHNET_API_URL=https://<render-service>.onrender.com` and
the same `JWT_SECRET` as the API. Do not set `COOKIE_INSECURE` on HTTPS.

## Environment variables

| Variable | Where | Default | Purpose |
|---|---|---|---|
| `DATABASE_URL` | API | `sqlite:///nourishnet.db` | PostgreSQL URL in production (`postgres://` and `postgresql://` accepted) |
| `JWT_SECRET` | API + web | random per process | HS256 signing key; web verifies session cookies with it. **Must be set in production.** |
| `JWT_EXPIRE_MINUTES` | API | 480 | token lifetime |
| `CORS_ORIGINS` | API | `http://localhost:3000` | comma-separated |
| `CREATE_TABLES_ON_START` | API | true | set false when Alembic manages the schema |
| `SEED_ON_START` | API | true | seed demo data if missing |
| `DEMO_PASSWORD` | API | `demo1234` | password for seeded demo accounts |
| `ENFORCE_MIN_DROP`, `ENFORCE_SHIFT_IN_INSERTION` | API | false | defaults for the research flags in live runs |
| `NOURISHNET_API_URL` | web | `http://localhost:8000` | where the web server reaches the API |
| `COOKIE_INSECURE` | web | unset | `1` only for plain-http local Docker |
| `NEXT_PUBLIC_SHOW_DEMO_PASSWORD` | web | `1` | `0` hides the demo-password hint |
| `NEXT_PUBLIC_OSRM_URL` | web | public OSRM demo server | road geometry for drawn routes |

No paid API keys are needed. Map tiles come from OpenStreetMap (attribution shown).
For heavy use, follow the OSM tile usage policy or point at your own tile/OSRM server.

## Regenerating web data

```bash
python scripts/export_frontend_data.py          # writes lib/generated/*.json
python scripts/export_frontend_data.py --check  # CI: fails if stale
```

## Reproducing the v2 experiments

```bash
cd scripts
python run_allocator_router_matrix.py
python run_flag_experiments.py
python run_multiseed_stats.py --seeds 20
python run_scalability.py --repeats 3 --timeout 300
pip install ortools && python run_ortools_comparison.py --time-limit 10
cd .. && python scripts/export_frontend_data.py
```
