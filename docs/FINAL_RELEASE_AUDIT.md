# Final release audit

**Date:** 2026-12-16/17. **Scope:** branch `main`, starting at `d2e2580` (merge of
PR #2). **Code tested and deployed:** `704db16`; the documentation commit after it changes
no code. Full commands and counts: `docs/FINAL_TEST_RESULTS.md`.

## A. Verdict: READY WITH LIMITATIONS

The system does what it claims, end to end, in automated tests and on the live site:
sign-up with approval, donations, a real pipeline run on the server, QR hand-offs, NGO
confirmation and a verifiable custody chain. The research numbers reproduce from a
clean install, including retraining the three Stage 1 models. You can demonstrate it
to professors with confidence **if** you present the limitations honestly (no field
trial, a synthetic shelf-life model, safety coming from the router, a heuristic router)
and wake the free API before the demo.

The audit found and fixed four real problems (section E and F): baselines that were not
reproducible, real organisation names in public website data, a missing research
dependency, and stale or wrong documentation. It also found two operational facts that
earlier documents had stated wrongly: the GitHub keep-awake job does not keep the API
awake, and pushes to `main` do **not** redeploy the Render API automatically.

## B. Verified feature matrix

Legend: **V** = verified by this audit (automated test or a check it ran),
**P** = partly verified, **M** = needs manual verification, **R** = previously reported,
not re-run.

| Feature | Expected behaviour | Implementation | Test performed (this audit) | Result | Remaining issue |
|---|---|---|---|---|---|
| Public research site (9 pages + sign-in, sign-up, privacy) | Pages render audited numbers | Next.js static pages reading `lib/generated/*.json` | e2e test 1; production: 12 pages 200; link crawl 13/13; layout at 390 and 1360 px | **V** | Map tiles not visible in the test container (network policy) |
| Website numbers match audited CSVs | No invented figures | `scripts/export_frontend_data.py` (re-runs S1-S9, aborts on mismatch) | `--check` OK, 8/8 files | **V** | Shows the committed Prop+NN baseline, not the deterministic rerun (documented) |
| Sign-in and sessions | JWT in an httpOnly cookie, 8 h | FastAPI HS256 JWT; Next route handlers set the cookie | API tests; e2e; production: 5 roles sign in, cookie HttpOnly + Secure + SameSite=Lax, wrong password 401 | **V** | No refresh token or revocation on password change |
| Self sign-up with approval | Pending until approved; rejected users see the reason | `/auth/register`, `/users/{id}/approve|reject` | API tests (NGO and new donor test); e2e test 5 | **V** | |
| Staff accounts, temporary password, forced change, reset, disable | As described | `/users` (admin) | API tests; e2e test 6 | **V** | No email delivery (admin hands over passwords) |
| Role guards | Each role sees only its pages and data | Next middleware + `require_roles` + per-object checks | e2e test 2; API tests; production: no token 401, donor on `/users` 403, driver run 403, other van's shipment 403 | **V** | |
| Donor posts surplus | Shelf-life model runs at once | `POST /donations` + Stage 1 model | API tests; e2e test 4; production create + delete | **V** | |
| Pipeline run (live donations or scenario) | Runs Stage 1-4 on the server and stores shipments | `POST /pipeline/run` -> `src/pipeline` | API test (S1 = audited CSV); e2e test 4; Docker container S1 run; production S1 run 12.5 s, 291.09 kg, J 0.9974, 7/7 invariants | **V** | Free CPU: 15-20 s per run |
| Allocation and route views | Plan tables and map | `/app/allocation`, `/app/routes` | e2e visits routes; layout check; content rendered in recorded mode | **P** | Tile layer seen only in earlier walkthroughs (**R**) |
| QR codes for shipments | Printable QR per shipment | `GET /shipments/{code}/qr.png`, token from `secrets.token_urlsafe(12)` | API test (PNG); production: dispatcher gets payload, driver does not | **V** | |
| Driver pickup and delivery scan | Only own van, correct order, valid token | `POST /shipments/{code}/scan` state machine | API tests; e2e via manual entry; production: wrong token 403, other van 403, replay 409, pickup and delivery 200 | **V** (manual entry) / **M** (camera) | Camera scanning not testable headless |
| NGO confirms receipt | Only the addressed NGO | `POST /shipments/{code}/confirm` | API tests; e2e; production | **V** | |
| Custody chain verification and tamper detection | Any edit is detected | SHA-256 chain, server (`api/custody.py`) and browser (`lib/custody.ts`) | API test edits record 2 -> `/verify` fails at 2; e2e verifies in the browser; production chain of 5 verifies | **V** | Tamper-evident only (no external anchor) |
| Research view (recorded runs) | Works without the API, clearly labelled | cookies + bundled recorded data | e2e test 3; layout check of 22 pages | **V** | Role cookie is not authentication (public data only) |
| Fleet management | Add and edit vans | `/vehicles` | API test `test_vehicle_create_and_update` | **V** (API) / **P** (page) | Fleet page not covered by an e2e test |
| Alerts page | Shows verify-stage and shelf-life alerts | `/app/alerts` | renders in layout check (recorded mode) | **P** | No test of live alert content |
| API offline / asleep handling | Clear message, public pages still work | `useServerStatus`, 503 from route handlers | local run with the API down | **V** (local) | Real Render cold start not forced on demand |
| Database and migrations | Clean schema from empty, models match | Alembic, 2 revisions | upgrade, check, downgrade, upgrade on PostgreSQL 16 and SQLite | **V** | |
| Docker images | Build and run | `Dockerfile.api`, `Dockerfile.web`, `docker-compose.yml` | both built; both run on PostgreSQL; compose config valid | **V** | `docker compose up` + e2e only in an earlier run (**R**) |
| CI | All suites on every push | `.github/workflows/ci.yml`, 4 jobs | GitHub Actions on `704db16`: 4/4 success | **V** | |
| Keep API awake | Ping every 10 min | `.github/workflows/keep-awake.yml` | run history: 2 runs in ~18 h | **does not work as intended** | See H |
| Auto-deploy of the API | Render deploys each push to `main` | Render service set to auto-deploy | push of `704db16` did not start a deploy; deployed manually through the Render API | **does not work** | See H |
| Auto-deploy of the website | Vercel deploys each push to `main` | Vercel GitHub integration | `704db16` deployed automatically | **V** | |

## C. Test results (summary)

| Suite | Count | Result |
|---|---|---|
| Python, all (SQLite) | 71 | 71 passed |
| of which research | 44 | 44 passed (incl. the original 38) |
| of which API | 27 | 27 passed, also on PostgreSQL 16 |
| Playwright end-to-end | 6 | 6 passed |
| Audit reproduction | 8 hash seeds | PASS each time |
| Model retraining (surplus, demand, perishability) | 3 | all metrics identical to the committed CSVs |
| Export check | 8 files | OK |
| Lint / TypeScript / build | | clean / clean / success |
| Docker builds + container smoke test | 2 images | pass |
| Production checks | 31 | 31 passed (before and after deploying `704db16`) |
| GitHub Actions CI on `704db16` | 4 jobs | success |

The overview's earlier counts (69 Python, 6 Playwright) were correct for `d2e2580`; the
audit added 2 Python tests.

## D. Failed, blocked and manually unverified

* **Failed:** none of the automated checks.
* **Blocked in this environment:** OpenStreetMap tiles (network policy); reaching
  older Vercel preview URLs.
* **Manual verification required:** camera QR scanning on a real phone; map tiles in a
  normal browser; a real Render cold start during a demo.
* **Not performed:** load testing, a formal penetration test.

## E. Security findings and fixes

| # | Finding | Severity | Status |
|---|---|---|---|
| S1 | Six real organisation names from the research site table were shipped to every visitor inside PAPS explanation strings in the recorded-run data | Medium (privacy; broke the project's generic-names rule) | **Fixed** (`d3c9b1e`); verified in the deployed bundle |
| S2 | QR hand-off token compared with `!=` | Low | **Fixed**: `hmac.compare_digest` (`ed71bf4`) |
| S3 | Per-IP rate limits trust the first `X-Forwarded-For` address; a client calling the Render API directly can fake it and get around the per-IP login and sign-up limits | Medium-low (per-email login limit still applies; sign-ups stay pending) | **Open**. Fix: a shared secret header from the Vercel functions, and trust the forwarded address only when it is present |
| S4 | Rate limiter is in memory, per process, and resets when the API restarts or sleeps | Low | Open (documented) |
| S5 | No token revocation: changing a password does not end other sessions until they expire (8 h). Disabling a user does take effect on the next request (checked in `get_current_user`) | Low | Open (documented) |
| S6 | Custody chain is tamper-evident, not tamper-proof | Design limit | Open (documented) |
| S7 | Two simultaneous custody writes for one shipment would make one fail with a 500 (unique `(shipment_id, seq)` constraint prevents a forked chain) | Low | Open |
| S8 | Research-view cookies lack the `Secure` flag | Informational (not authentication, public data only) | Open |
| S9 | The review account passwords were shared in a chat during development | Medium (operational) | **Owner action**: change them (checklist) |

Checked with no problem found: passwords hashed with PBKDF2-SHA256 at 240,000 iterations
with a per-user salt and constant-time comparison; JWT HS256 with expiry, and production
refuses to start without a JWT secret of at least 32 characters; session cookie
HttpOnly, Secure, SameSite=Lax (CSRF: cookies are not sent on cross-site POSTs, and every
state change is a POST/PATCH/DELETE with a JSON body); CORS limited to configured
origins; security headers present on production (CSP, HSTS, X-Frame-Options DENY, nosniff,
Referrer-Policy, Permissions-Policy); SQL only through the SQLAlchemy ORM (the only raw
statement is `SELECT 1`); QR tokens 96-bit random and per shipment, with replay blocked by
the status state machine; error responses carry domain messages, not stack traces; no
secrets in tracked files or anywhere in Git history (checked against the actual
production secrets and common key patterns). This was a code review plus targeted
checks, **not** a penetration test.

## F. Documentation corrections

| File | Correction |
|---|---|
| `docs/testing_report.md` | Counts were 59 Python / 16 API / 4 e2e; now 71 / 27 / 6, with the full record moved to `FINAL_TEST_RESULTS.md`; baseline drift marked fixed |
| `docs/deployment.md` | Said the keep-awake job pings every 10 minutes; GitHub actually ran it twice in 18 hours. Now says so and recommends an external monitor |
| `docs/limitations_and_future_work.md` | L9 (baseline reproducibility) marked fixed, with the changed Prop+NN number |
| `docs/research_v2_findings.md` | Added the determinism result and a like-for-like table for the OR-Tools comparison |
| `docs/api_reference.md` | Added the missing endpoints: `/livez`, `/health`, `/auth/register`, `/auth/change-password`, `/auth/config` and all `/users` endpoints, plus rate limits and the forced password change |
| `docs/user_manual.md` | Described a "Live demo" role picker that only exists locally; now lists the production sign-in emails and how accounts work |
| `README.md` | Test count (59 -> 71), e2e count, release documents, `requirements-research.txt` |
| New | `FINAL_RELEASE_AUDIT.md`, `FINAL_TEST_RESULTS.md`, `FINAL_DEMO_SCRIPT.md`, `KNOWN_LIMITATIONS.md`, `SUBMISSION_CHECKLIST.md`, `results/v2/deterministic_baselines/README.md`, `results/v2/stats_deterministic/README.md` |

**Manuscript (`paper/`):** not modified. It covers only the machine-learning study.
Every decimal number in `paper.md` was checked: 121 of 127 match result CSVs
regenerated during the audit; the other 6 are physical constants (8.314, 298.15) or
pre-audit values (0.8089, 0.8157, 0.4776, 0.4964) traceable to
`docs/remediation_report.md` and `archive/`. **No manuscript corrections are needed.**
The baseline fix does not affect it.

**Corrections to earlier statements made to the owner outside the repository** (in the
plain-English Word guide and in chat): (1) "a GitHub Actions job keeps the API awake":
not true in practice; (2) "every push to main redeploys the API": not true for Render,
only for Vercel.

## G. Deployment status (checked 2026-12-17 06:51 UTC)

| Component | Where | Version | Status |
|---|---|---|---|
| Website | Vercel Hobby, https://nourishnet-delta.vercel.app | `704db16` (auto-deployed from GitHub) | up; 31/31 production checks pass |
| API | Render free web service (Docker, Singapore) | `704db16` (deployed manually through the Render API) | up; `/health` reports PostgreSQL |
| Database | Neon free PostgreSQL 16 (Singapore) | migrations at head | connected; data persisted across redeploys |
| CI | GitHub Actions | `704db16` | 4/4 jobs green |
| Keep-awake | GitHub Actions schedule | | runs only occasionally (throttled) |

The production checks used the review accounts. Each check run adds one pipeline run and
one completed shipment to the production database; the test donation is deleted.

## H. Remaining work, by severity

| Severity | Item | Who |
|---|---|---|
| Medium | Change the five review-account passwords | owner |
| Medium | **Render auto-deploy does not fire on push.** Until fixed, deploy the API by hand after each push (Render dashboard -> Manual Deploy -> Deploy latest commit). Fix: in Render, connect the service to the repository through the Render GitHub app (Settings -> Build & Deploy), or add a deploy hook called from CI | owner |
| Medium | API cold starts (up to about a minute). Open the site early before a demo; optionally add a free external uptime monitor on `/livez` | owner |
| Medium | Camera QR scan: one manual test on a real phone | owner |
| Medium-low | S3: rate-limit IP trust when the API is called directly | code |
| Low | S4, S5, S7, S8 | code |
| Low | Fleet and alerts pages have no dedicated e2e test | code |
| Research (future work) | Field pilot; measured shelf-life data; local-search improvement for PA-VRP (OR-Tools served 2,214.65 vs 1,867.94 kg); PAPS on large networks; real NGO demand data | research |

## I. Commits

| Commit | What |
|---|---|
| `d2e2580` | starting point (merge of PR #2), re-tested first |
| `946f55c` | nearest-neighbour tie-break, determinism test, `results/v2/deterministic_baselines/`, `results/v2/stats_deterministic/` |
| `d3c9b1e` | generic names in recorded-run data |
| `ed71bf4` | constant-time QR token comparison |
| `8344b10` | donor sign-up workflow test |
| `704db16` | `requirements-research.txt` -- **code tested and deployed** |
| next commit | documentation only (this file and the others listed in F) |

## J. Independently verified vs previously reported

**Verified by this audit** (it ran the command or check itself): everything marked **V**
in section B; all counts in section C; model retraining; the manuscript number check; the
security checks in E; the production checks in G (twice: on `d2e2580` and on `704db16`).

**Previously reported, not re-run in this audit:** map tiles and full-page screenshots
on the live site (earlier walkthrough, `docs/screenshots/`); Playwright against
`docker compose up` (earlier 4/4); the phone-layout fixes made during development
(re-checked here in recorded mode only); the v2 experiments other than the baseline
rerun and the multi-seed statistics (allocator x router, minimum drop, shift flag,
OR-Tools, scalability), which use only PAPS and PA-VRP and are unaffected by the fix.
