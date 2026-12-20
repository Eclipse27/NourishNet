# Connections, integrations and services

No credentials are written here. Where a value is shown it is a public identifier
(service name, project id, URL), read on 2026-12-20.

## 1. Services the product depends on

| Service | Used for | Account / identifiers | Plan | How it connects |
|---|---|---|---|---|
| **GitHub** | Code, issues/PRs, Actions CI and keep-awake schedule | repo `Eclipse27/NourishNet`, default branch `main`; workflows `ci.yml`, `keep-awake.yml` | Free | Vercel GitHub integration; Render pulls from `https://github.com/Eclipse27/NourishNet` |
| **Vercel** | Hosts the Next.js website | project `nourishnet` (id `prj_JBKHATRyJAkZfALt3s7Il26G027k`), team slug `rajat-pandeys-projects-8775e0e3` (from deployment URLs), production URL https://nourishnet-delta.vercel.app, Node 26.x setting, production branch `main` | Hobby (free, non-commercial) | GitHub app: auto-deploys `main` to production and builds previews for PRs |
| **Render** | Hosts the FastAPI API in Docker | web service `nourishnet-api` (id `srv-dch7jqqvcj2c73a6kmgg`), URL https://nourishnet-api-ahsj.onrender.com, region Singapore, health check `/livez`, branch `main`, config-as-code `render.yaml` | Free (sleeps after 15 idle minutes; 750 instance-hours/month) | Repo URL; auto-deploy is set to "commit" **but did not trigger on the last push**; deploy manually from the dashboard |
| **Neon** | PostgreSQL 16 database | project `nourishnet` (id `summer-moon-86749260`), region `aws-ap-southeast-1` (Singapore) | Free (0.5 GB storage, suspends when idle) | `DATABASE_URL` env var on Render |
| **OpenStreetMap tiles** | Map background in the browser | `tile.openstreetmap.org` (allowed in the CSP) | Free, usage policy applies | Leaflet in the browser |
| **OSRM public demo server** | Drawing road geometry on maps (optional) | `router.project-osrm.org` by default; override with `NEXT_PUBLIC_OSRM_URL` | Free, best effort | Browser fetch; the pipeline itself uses the committed OSRM matrices, not the live server |
| **Google Fonts** | IBM Plex fonts | fonts.googleapis.com / fonts.gstatic.com (allowed in the CSP) | Free | CSS |

Not used: no payment provider, no email/SMS provider, no analytics, no paid APIs, no
LLM API in the product.

## 2. Required permissions for whoever maintains it

* **GitHub:** write access to `Eclipse27/NourishNet` (push branches, open PRs); Actions
  enabled. Scheduled workflows are disabled by GitHub after 60 days without commits —
  re-enable under Actions.
* **Vercel:** member of the owner's team with access to project `nourishnet` (env vars,
  deployments).
* **Render:** access to service `nourishnet-api` (Manual Deploy, Environment, Logs).
* **Neon:** access to project `nourishnet` (connection string, branches, usage).
* **Application admin:** the bootstrap admin account (`admin@nourishnet.example`) can
  approve sign-ups, create staff, reset passwords. Passwords are held by the owner.

## 3. Configuration without credentials

Environment variable names and where each is set: `docs/handover/ENVIRONMENT_SETUP.md`
section 4. Summary:

* Render: `APP_ENV=production`, `DATABASE_URL` (Neon), `JWT_SECRET` (32+ chars),
  `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_NAME`, `CORS_ORIGINS` (the Vercel URL),
  `CREATE_TABLES_ON_START=false`, `SEED_NETWORK=true`, `SEED_DEMO_ACCOUNTS=false`,
  `ENFORCE_SHIFT_IN_INSERTION=true`.
* Vercel: `NOURISHNET_API_URL` (Render URL), `NEXT_PUBLIC_API_PUBLIC_URL` (Render URL,
  baked in at build time), `JWT_SECRET` (same value as Render),
  `NEXT_PUBLIC_SHOW_DEMO_PASSWORD` (unused by current code).
* GitHub Actions: optional repository variable `API_URL` for the keep-awake ping (the
  workflow falls back to the Render URL). No GitHub secrets are required by the
  workflows.

Rotating `JWT_SECRET`: change it on Render and Vercel together, then redeploy both;
everyone is signed out.

## 4. Claude-specific tooling used during development (will not carry over)

These existed only in the Claude Code cloud environment and are listed so nothing is
assumed to exist elsewhere:

| Item | What it was | Replacement for a new agent |
|---|---|---|
| Claude Code cloud environment "Default" | Sandbox with network allow-list (`nourishnet-delta.vercel.app`, `nourishnet-api-ahsj.onrender.com`, and two unrelated portfolio hosts) and **network secrets named "Render API key" (api.render.com), "Vercel token" (api.vercel.com), "Neon API key" (console.neon.tech)** injected by a proxy | Create your own tokens in each dashboard if an agent should manage deployments; store them in the new tool's secret store, never in the repo. Revoke the old tokens when the Claude subscription ends (Render -> Account -> API keys; Vercel -> Account -> Tokens; Neon -> Account -> API keys). |
| Claude environment "nourishnet" (`env_01CDQPCfqXzpkXSbCSiHCZV1`) | Created but not used | none |
| `claude-code-remote` MCP server | Session management, PR activity subscriptions, scheduled check-ins, credential requests | none needed |
| `gh` CLI via the Claude proxy (REST only) | PRs, CI status | GitHub CLI or web UI with your own login |
| Connectors present in the Claude account (Gmail, Google Calendar, Google Drive, Claude Docs) | **Not used by this project** | none |
| Claude Artifacts | A design reference page earlier in the project ("v3 Engineering" design) | Design tokens are in `styles/globals.css`; screenshots in `docs/screenshots/` |

The previous agent's temporary folder (deleted when the session ends) held copies of the
production secrets and the plain-English Word guide sent to the owner. Nothing in that
folder is needed: every secret is in the Render/Vercel/Neon dashboards.

## 5. MCP servers for the new agent

None are required. The project has no MCP server of its own. Useful optional
integrations for an agent: GitHub (repository access, CI status). Vercel/Render/Neon
access should only be given if the owner wants the agent to deploy.
