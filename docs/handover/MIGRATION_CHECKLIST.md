# Migration completeness checklist

Status as prepared on 2026-12-20. [x] = done and checked by the previous agent;
[ ] = needs the owner or the new agent.

## Package contents

- [x] `PROJECT_MASTER_CONTEXT.md`: description, objectives, problem, constraints, decisions, status
- [x] `ARCHITECTURE.md`: stack with versions, directory tree, module relations, all 47 API endpoints with access rules, web route handlers, database schema, data flows, security model
- [x] `DEVELOPMENT_HISTORY.md`: phases, commits, bugs and fixes, failed approaches, lessons
- [x] `ENVIRONMENT_SETUP.md`: OS/runtimes, dependencies, install, env var names (code + production), DB init, run, test, deploy
- [x] `CURRENT_STATUS.md`: working/partial/broken features, known issues, latest results, Git state, stopping point
- [x] `ROADMAP.md`: prioritised tasks with acceptance criteria, future phases, next steps
- [x] `AGENTS.md` (repository root): rules, preferences, Git workflow, testing matrix, Codex notes
- [x] `HANDOVER.md`: reading order, critical facts, resume steps, unknowns
- [x] `CONNECTIONS.md`: services, identifiers, permissions, config without secrets, Claude-only tooling
- [x] `pip-freeze-verified.txt`: exact Python package versions of the verified environment
- [x] ZIP of the project (tracked files at the migration commit; see below)

## Repository completeness

- [x] Source code: `api/`, `src/`, `app/`, `components/`, `lib/`, `middleware.ts`, `scripts/`
- [x] Dependency manifests and lockfile: `requirements.txt`, `api/requirements.txt`, `requirements-research.txt`, `package.json`, `package-lock.json`
- [x] Database migrations: `api/alembic/` + `api/alembic.ini`
- [x] Tests: `tests/`, `e2e/`, `playwright.config.ts`, `pytest.ini`
- [x] Configuration templates: `.env.example`, `docker-compose.yml`, `Dockerfile.api`, `Dockerfile.web`, `render.yaml`, `vercel.json`, `railway.json`, `.vercelignore`, `.github/workflows/`
- [x] Documentation: `docs/` (incl. release audit, test results, limitations, demo script, submission checklist)
- [x] Research artifacts (frozen): `data/`, `models/`, `results/`, `paper/`, `notebooks/`, `experiments/`, `archive/`
- [x] Generated web data committed: `lib/generated/*.json`
- [x] Nothing uncommitted; no stashes; all work pushed to GitHub

## Excluded on purpose (verified)

- [x] No passwords, API keys, `JWT_SECRET`, `DATABASE_URL` values anywhere in the repo or its Git history (checked against the real production values on 2026-12-17)
- [x] No `.env`, `node_modules/`, `.venv/`, `.next/`, `test-results/`, `*.db`, `__pycache__/` in the ZIP (it is built from tracked files only)

## For the owner

- [ ] Keep a private copy of: admin and review-account passwords (change them first), and know where `JWT_SECRET` / `DATABASE_URL` live (Render, Vercel, Neon dashboards)
- [ ] Revoke the API tokens that were given to the Claude environment (Render API key, Vercel token, Neon API key) once you stop using Claude; create new ones only if the new agent needs them
- [ ] Give the new agent access to the GitHub repository
- [ ] Point the new agent to `AGENTS.md` and `docs/handover/HANDOVER.md`
- [ ] Decide on the open owner actions in `ROADMAP.md` (passwords, Render auto-deploy, phone camera test, uptime monitor)
- [ ] Optional: save the 34-page Word guide from 2026-12-16, remembering its two outdated statements (keep-awake, auto-deploy)

## For the new agent (first session)

- [ ] Clone the repository and read `AGENTS.md` + `docs/handover/HANDOVER.md`
- [ ] Reproduce the baseline: 71 pytest, 6 Playwright, audit PASS, export check OK, lint/tsc/build clean
- [ ] Confirm `git status -- results data models paper` is empty after running the checks
- [ ] Confirm the live site and `/health` respond
- [ ] Only then start on `ROADMAP.md` items

## Known gaps in this package

- The conversation of a second Claude session (commits `9d1a9af`, `66b8ab1`, `88b56bc`) was not available; only the diffs.
- No direct database session on production was opened; schema state is inferred from the API's start-up migration and `/health`.
- Camera scanning and map tiles were not verifiable inside the agent sandbox.
