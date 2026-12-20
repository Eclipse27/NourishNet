# AGENTS.md — instructions for coding agents (OpenAI Codex and others)

NourishNet is a BTech research project **and** a deployed web product. Read
`docs/handover/HANDOVER.md` first; it links everything else
(`docs/handover/PROJECT_MASTER_CONTEXT.md`, `ARCHITECTURE.md`, `ENVIRONMENT_SETUP.md`,
`CURRENT_STATUS.md`, `ROADMAP.md`, `DEVELOPMENT_HISTORY.md`, `CONNECTIONS.md`).

## Non-negotiable rules

1. **Never modify or delete audited research artifacts:** `results/` (except new
   subfolders under `results/v2/`), `data/raw/`, `data/processed/`, `models/`, `paper/`,
   `notebooks/`, `experiments/`, `archive/`. New experiment output goes to a NEW folder,
   e.g. `results/v2/<experiment_name>/`, with a README explaining it.
2. **Never run scripts that write into `results/` in place.** In particular
   `scripts/final_numerical_consistency_audit.py` overwrites audited CSVs; use
   `scripts/verify_audit_reproduces.py` instead. Model training scripts
   (`src/models/*/train_*.py`) overwrite `models/` and `results/csv/...`: run them only in
   a throwaway clone.
3. **Do not change PAPS 2.0, PA-VRP or the prediction models to improve metrics.** Any
   research change must be an opt-in flag that defaults to the audited behaviour, with
   tests proving the default is unchanged.
4. **No invented numbers.** Every figure shown in the UI or docs must come from code or
   audited CSVs. The web reads research data only from `lib/generated/*.json`, produced by
   `python scripts/export_frontend_data.py` (CI runs `--check`). Replayed data must be
   labelled "recorded run".
5. **Generic names only in anything user-facing or shipped to the browser.** Real NGO
   names and real institutional emails (e.g. `srmist.edu.in`) must not appear in the UI,
   API seed data, `lib/generated/`, or demo accounts. Use the labels in
   `src/pipeline/display.py`. The research CSVs keep their original names.
6. **No secrets in Git.** Use `.env.example` with placeholders. Never print or commit
   passwords, `JWT_SECRET`, `DATABASE_URL`, API keys. Never send the owner's personal email
   or data to external services.
7. **No paid services or paid APIs.** Hosting must stay on free plans (Vercel Hobby,
   Render free, Neon free).
8. **Do not break tests.** Current baseline: `pytest -q` = 71 passed (44 research incl. the
   original 38, 27 API); Playwright = 6 passed; lint, `tsc --noEmit`, `npm run build` clean;
   `verify_audit_reproduces.py` PASS; `export_frontend_data.py --check` OK.
9. **Honesty:** never claim something works without running it. Mark anything not
   verified as such. Keep limitations visible (`docs/KNOWN_LIMITATIONS.md`); do not hide
   or exaggerate them.
10. **Preserve the design and logo:** IBM Plex Sans/Mono, background `#F6F6F3`, teal
    `#0F766E` (safe), orange `#E8590C`/`#B8460A` (urgent), "§ NN" section labels,
    "Fig. N —" captions, no emoji in the UI. Logo files in `public/branding/`.

## Owner preferences

* Plain, simple English in explanations and docs; short and concrete; no hype.
* "Be brutally honest": say what works, what does not, what is unverified.
* Do not add features just to make the project look bigger; prefer correctness,
  reproducibility, security and stability.
* The owner presents this to professors (viva); demo reliability matters.
* Ask before anything hard to reverse or outward-facing (pushing to `main`, deploying,
  changing production settings, deleting data).

## Git workflow

* Default branch: `main` (protected only by convention). History has never been
  rewritten; **never force-push, never rebase shared branches, never amend pushed
  commits.**
* Work on a feature branch, small logical commits with clear messages
  (`fix(scope): ...`, `feat(scope): ...`, `docs: ...`, `test(...)`), open a pull request,
  let CI pass, and let the owner merge — unless the owner explicitly tells you to push to
  `main` (they did once, for the release audit).
* Before committing: run the relevant tests, inspect `git diff`, check for secrets and
  generated junk (`.env`, `*.db`, `test-results/`, `.next/`, `node_modules/`), and run
  `git status -- results data models paper` (must be empty).
* After pushing a change to `api/` or `src/`: **Render does not auto-deploy at present**;
  tell the owner to press Manual Deploy (or fix the integration, see ROADMAP item 2).
  Vercel deploys `main` automatically.

## Testing requirements by change type

| You changed | Run at least |
|---|---|
| `src/` (research) | `pytest -q tests --ignore=tests/http_api`, `python scripts/verify_audit_reproduces.py`, `python scripts/export_frontend_data.py --check` |
| `api/` | `pytest -q tests/http_api` (SQLite) and, if possible, with `TEST_DATABASE_URL` on PostgreSQL; if models changed: new Alembic revision + `alembic -c api/alembic.ini check` |
| `app/`, `components/`, `lib/`, `middleware.ts` | `npm run lint`, `npx tsc --noEmit`, `npm run build`, `npx playwright test --trace off` |
| Research data shown on the site | `python scripts/export_frontend_data.py` then `--check`; commit the regenerated `lib/generated/*.json` |
| Docker / CI files | `docker compose build` (if Docker is available) |
| Anything | `pytest -q` (all 71) before pushing |

## Commands

```bash
pip install -r requirements.txt -r api/requirements.txt pytest && npm ci
uvicorn api.main:app --reload --port 8000                 # API (SQLite, seeds demo data)
NOURISHNET_API_URL=http://localhost:8000 npm run dev      # web on :3000
pytest -q                                                 # 71 tests
npx playwright install chromium && npx playwright test --trace off   # 6 e2e
```

## Instructions specific to OpenAI Codex

* Codex reads this file automatically at the repository root. Keep it current when
  rules change.
* Codex cloud sandboxes may have **no network after setup**. Install dependencies in the
  environment setup step (`pip install -r requirements.txt -r api/requirements.txt pytest`,
  `npm ci`, `npx playwright install --with-deps chromium`). Tests do not need the
  internet: the API tests use SQLite and the OSRM matrices are in the repo. Map tiles and
  the public OSRM server are only needed in a real browser.
* `scikit-learn` must stay at `1.9.1`; upgrading breaks loading of `models/*.joblib`.
* Use Python 3.13 and Node 22 to match CI.
* Do not try to log in to Render, Vercel or Neon from the sandbox; you have no
  credentials there. Production changes are done by the owner in the dashboards
  (`docs/handover/CONNECTIONS.md`).
* Long-running servers: Playwright starts its own API (port 8010) and web server (3010);
  do not start others on those ports first.
