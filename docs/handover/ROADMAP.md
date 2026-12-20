# Roadmap

Ordered by priority. Items 1-4 need the project owner (accounts or devices only they
have). Nothing here is required for the BTech submission except item 1; the project
was judged READY WITH LIMITATIONS on 2026-12-17.

## Priority 0: owner actions before the evaluation

| # | Task | Acceptance criteria |
|---|---|---|
| 1 | Change the five review-account passwords (sign in -> **My account**). | Old passwords from the chat no longer work; new ones are stored privately, not in Git. |
| 2 | Fix Render auto-deploy: Render -> service `nourishnet-api` -> Settings -> Build & Deploy -> connect the GitHub repository through the Render GitHub app (or add a deploy hook called from CI). | A push to `main` that changes `api/` or `src/` starts a Render deploy without manual action. |
| 3 | Test camera QR scanning on a real phone (driver app over HTTPS, print a QR from `/app/trace`). | Pickup recorded from a camera scan; result written into `docs/FINAL_TEST_RESULTS.md` section 8. |
| 4 | Optional: free external uptime monitor (e.g. UptimeRobot or cron-job.org, 5-minute interval) on `https://nourishnet-api-ahsj.onrender.com/livez`. | API answers in under 5 s at random times of day. Note: keeping the service always on uses ~744 of Render's 750 free hours per month; do not add another free Render service. |

## Priority 1: small, safe code improvements

| # | Task | Acceptance criteria |
|---|---|---|
| 5 | Rate-limit IP trust (audit finding S3): only trust `X-Forwarded-For` when a shared secret header from the Vercel route handlers is present; otherwise use the socket address. Needs a new env var on Render and Vercel. | New API test: spoofed header without the secret is limited by the real client address; existing 27 API tests and 6 e2e tests pass. |
| 6 | Keep-awake workflow: stop marking it failed when Render is still waking (e.g. treat 502 after all retries as a warning), or remove it once an external monitor exists. | Workflow no longer produces red runs for a normal cold start; documented in `docs/deployment.md`. |
| 7 | Remove or re-use the unused `NEXT_PUBLIC_SHOW_DEMO_PASSWORD` variable (`.env.example`, Vercel). | grep finds no unused env names; docs updated. |
| 8 | End-to-end tests for the Fleet and Alerts pages. | Two new Playwright tests pass locally and in CI. |
| 9 | Return 409 instead of 500 when two custody writes race on one shipment. | API test with a simulated conflict gets 409; chain stays valid. |
| 10 | Token revocation on password change (e.g. a `password_changed_at` claim check). | After a password change, old tokens get 401; test added; Alembic migration added and `alembic check` clean. |

## Priority 2: research follow-ups (as new, opt-in work; never overwrite audited results)

| # | Task | Acceptance criteria |
|---|---|---|
| 11 | Local-search improvement phase for PA-VRP (relocate/exchange moves under the same 60-minute rule), behind an opt-in flag. | On S1-S9 with the flag on: 0 kg past margin, more safe kg than 1,867.94; flag off reproduces the audit exactly; results in `results/v2/<new>/`. |
| 12 | PAPS on large networks: limit each donation to the k nearest eligible NGOs, or apply the minimum-drop rule after redistribution (opt-in). | At 250 synthetic sites allocates most supply (currently ~98 of ~6,052 kg); S1-S9 unchanged with the flag off. |
| 13 | Re-run the Phase D study with the shift flag on, into `results/v2/`. | New CSVs + a short note in `docs/research_v2_findings.md`. |
| 14 | Decide whether to keep the anti-starvation boost (little measured effect), e.g. longer horizons. | Ablation over more cycles reported; paper text adjusted only with evidence. |
| 15 | Anchor custody hashes externally (signed daily digest). | A daily job publishes the latest hash per day; verification can compare against it. |

## Priority 3: real-world readiness (future phases)

| Phase | Content |
|---|---|
| Pilot | One campus kitchen and two NGOs; log real hand-off times; driver GPS pings and actual arrival times in the custody log. |
| Data | Measured shelf-life data for common dishes (microbial/sensory); donor leftover logging to replace the weak surplus model; real Chennai NGO intake records. |
| Operations | Email/SMS notifications, password reset by email, paid hosting tier for always-on API, backups/monitoring. Vercel Hobby is non-commercial: move to Pro or another host for commercial use. |

## Recommended next steps for a new agent

1. Read `AGENTS.md`, then `docs/handover/HANDOVER.md`.
2. Set up the environment (`docs/handover/ENVIRONMENT_SETUP.md`) and run the full
   verification list; confirm 71 pytest + 6 Playwright pass before changing anything.
3. Ask the owner which of items 1-4 are done.
4. Then take items 5-10 one at a time, each with tests, in small commits.
