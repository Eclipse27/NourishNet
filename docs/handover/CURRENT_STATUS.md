# Current status (2026-12-20)

## Git

| Item | Value |
|---|---|
| Repository | `github.com/Eclipse27/NourishNet` (the GitHub API also accepts `eclipse27/nourishnet`) |
| Default / working branch | `main` |
| Latest commit before this package | `88b56bc` "Point portfolio links to rajatpandey27.vercel.app" (2026-12-18) |
| Last commit that changed application code | `704db16` (2026-12-17); later commits only touch README, docs and the keep-awake workflow |
| Other remote branch | `claude/complete-project` at `b7466e0` (old; fully merged into `main` via PR #2) |
| Pull requests | #1 and #2 merged; none open |
| Uncommitted changes | none in the repository except this migration package (`AGENTS.md`, `docs/handover/`), which is committed together with this file |
| CI on `88b56bc` | 4/4 jobs passed (research + audit, API on PostgreSQL, web lint/build/e2e, Docker build) |

## Deployed versions (checked 2026-12-20)

| Service | Version | State |
|---|---|---|
| Website, Vercel | `88b56bc` (auto-deploys `main`) | https://nourishnet-delta.vercel.app returns 200 |
| API, Render | `704db16` (last manual deploy; later commits do not change the API) | `/livez` ok, `/health` reports PostgreSQL (it had just woken up from sleep) |
| Database, Neon | schema at Alembic head `5bbc943aa361` (applied by the API at every start; not queried directly) | connected |

## Working features (verified by automated tests and/or production checks)

* Public research site: home, system, models, allocation (interactive PAPS explorer),
  routing, results, data, limitations, paper, privacy; numbers come from audited CSVs.
* Accounts: sign-in, self sign-up for donors/NGOs with admin/dispatcher approval or
  rejection (with reason), staff creation with temporary password and forced change,
  password change, admin reset, disable/enable, login and sign-up rate limits.
* Role-based access in the web middleware and the API (admin, dispatcher, donor, NGO,
  driver).
* Donor posts surplus; the shelf-life model runs at once.
* Dispatcher runs the real pipeline on open donations or on audited scenarios 1-10
  (10 is an intentionally invalid input stored as ERROR); scenario 1 reproduces the
  audited 291.09 kg / J 0.9974.
* Allocation and route views, maps (Leaflet + OSM tiles), route timelines.
* Shipments with QR codes (PNG), driver pickup/delivery scans (camera or manual code),
  state machine blocking wrong order and replays, NGO confirmation.
* SHA-256 custody chain, verified on the server and independently in the browser;
  tampering with a stored record is detected (tested).
* Research view (recorded runs) without the API.
* Fleet management (API tested), alerts page (renders).
* API-offline handling: clear 503 / "starting the server" messages; public pages work.
* Docker images, docker compose, Alembic migrations, CI.

## Partially implemented or partially verified

| Item | State |
|---|---|
| Camera QR scanning | Implemented with `jsqr`; never tested on a real phone (headless browsers have no camera). Manual entry is tested. |
| Fleet page, Alerts page | Work in manual use and render in checks, but have no dedicated end-to-end test. |
| Keep-awake | `.github/workflows/keep-awake.yml` runs on a 10-minute schedule, but GitHub runs it irregularly; of its last 20 runs 11 succeeded and 9 failed with HTTP 502 while Render was still waking. It does not keep the API warm. |
| Render auto-deploy | Set to auto-deploy `main` on commit, but the push of `704db16` did not start a deploy; deployed manually through the Render API. Likely cause: the service is not linked through the Render GitHub app (not confirmed). |
| Research flags | `enforce_min_drop_size`, `enforce_shift_limit` work and are tested; the audited study was not re-run with them on. |

## Broken features

None found by the release audit or by later checks. (The two items above are
operational problems, not broken application code.)

## Known issues (by severity; details in `docs/FINAL_RELEASE_AUDIT.md`, section E and H)

1. **Medium (owner action):** review-account passwords were shared in a chat; change them.
2. **Medium (owner action):** Render does not deploy on push; deploy manually after API
   changes, or link the repository in Render.
3. **Medium:** API cold start up to about a minute on the free plan; open the site early
   before demos; an external free uptime monitor would help.
4. **Medium-low (code):** per-IP rate limits trust the first `X-Forwarded-For` value, so a
   client calling the Render API directly can bypass them (per-email login limit still
   applies).
5. **Low (code):** in-memory rate limiter resets on restart; no token revocation on
   password change; concurrent custody writes for the same shipment can return 500
   (unique constraint prevents a forked chain); research-view cookies lack `Secure`.
6. **Research limitations** (not bugs): see `docs/KNOWN_LIMITATIONS.md` — no field trial,
   synthetic shelf-life data, weak surplus model, proxy datasets, safety comes from the
   router, PA-VRP leaves food OR-Tools can deliver, PAPS stalls at 250 sites, hash chain is
   tamper-evident only, starvation boost has little measured effect.
7. **Documentation drift to watch:** the website and the committed audit show the
   committed Prop+NN baseline (1,058.88 kg safe); the deterministic rerun gives
   1,110.88 kg (`results/v2/deterministic_baselines/`). Both are documented.

## Latest verified results

| Check | Result | When / where |
|---|---|---|
| `pytest -q` | 71 passed | 2026-12-17, fresh clone + fresh venv, commit `704db16` |
| API tests on PostgreSQL 16 | 27 passed | same |
| Original 38 research tests | 38 passed | same |
| `scripts/verify_audit_reproduces.py` | PASS under `PYTHONHASHSEED` 0-7 | same |
| Model retraining (surplus, demand, perishability) | identical to committed metrics | 2026-12-17 |
| `export_frontend_data.py --check` | 8/8 OK | same |
| Lint / tsc / build | clean / clean / success | same |
| Playwright | 6/6 passed | same |
| Docker images + container smoke test with a pipeline run | pass | same |
| Production functional checks (31) | 31/31 passed | 2026-12-16 16:34 UTC (`d2e2580`) and 2026-12-17 06:51 UTC (`704db16`) |
| GitHub Actions CI | success | `704db16`, `dab2228`, `88b56bc` |
| Live availability | web 200, API `/livez` ok, `/health` postgresql | 2026-12-20 |

Not re-run on 2026-12-20: the full local test suite (no application code changed since
`704db16`; CI ran it on `88b56bc`).

## Exact point where development stopped

1. The release audit was finished and pushed (`dab2228`); verdict READY WITH
   LIMITATIONS.
2. Another Claude session then polished the README and changed the keep-awake retries
   (`9d1a9af`, `66b8ab1`, `88b56bc`).
3. The owner asked for this migration package because the Claude subscription is ending.
   No feature work is in progress, and no half-finished branch or stash exists.

Next steps: `docs/handover/ROADMAP.md`. Resume procedure: `docs/handover/HANDOVER.md`.
