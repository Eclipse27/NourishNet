# Submission checklist

Tick each item yourself. Items marked **(owner)** need the project owner; nothing in the
repository can do them.

## Before submitting

- [ ] **(owner)** Change the passwords of the five review accounts (they were shared in a
      chat during development): sign in as each, **My account** -> change password. Keep
      the new ones in a private note, not in the repository or the report.
- [ ] **(owner)** Decide whether to keep public **Sign up** open during the evaluation
      period (`ALLOW_SELF_SIGNUP` on Render). Pending sign-ups cannot do anything until
      approved, but someone could create pending accounts.
- [ ] **(owner)** Optional but recommended: add a free external uptime monitor (for
      example UptimeRobot or cron-job.org, 5-minute interval) on
      `https://nourishnet-api-ahsj.onrender.com/livez`. The GitHub keep-awake job is
      throttled and does not keep the API awake.
- [ ] **(owner)** Test camera scanning on a real phone once (see
      `docs/FINAL_TEST_RESULTS.md` section 8). Automated tests cover the manual-entry
      path only.
- [ ] **(owner)** Fix Render auto-deploy (Render -> Settings -> Build & Deploy -> connect
      the GitHub repository) **or** remember: after every push to `main`, press
      **Manual Deploy -> Deploy latest commit** in Render. Vercel deploys by itself.
- [ ] Check that CI on `main` is green (GitHub -> Actions -> CI).
- [ ] Re-read `docs/KNOWN_LIMITATIONS.md` and make sure the report and slides do not claim
      anything listed under "Things not to claim" in `docs/FINAL_DEMO_SCRIPT.md`.

## What to submit

- [ ] Repository link (branch `main`) and the commit hash you submit.
- [ ] Live website: https://nourishnet-delta.vercel.app
- [ ] IEEE manuscript: `paper/paper.tex` (source) / `paper/paper.md`. It covers the
      machine-learning study only; the audit found no factual errors in it.
- [ ] Release audit: `docs/FINAL_RELEASE_AUDIT.md`
- [ ] Test record: `docs/FINAL_TEST_RESULTS.md`
- [ ] Limitations: `docs/KNOWN_LIMITATIONS.md`
- [ ] Architecture and design: `docs/architecture.md`, `docs/er_diagram.md`,
      `docs/sequence_diagrams.md`, `docs/use_cases.md`, `docs/api_reference.md`
- [ ] Setup and use: `docs/setup_guide.md`, `docs/user_manual.md`, `docs/deployment.md`
- [ ] Research outputs: `results/` (audited, unchanged) and `results/v2/` (later
      experiments, including the deterministic baseline rerun)

## Demo day

- [ ] Open the website 10 minutes early and sign in once to wake the API.
- [ ] Four signed-in windows: dispatcher, donor, driver (phone if possible), NGO.
- [ ] Laptop fallback ready: repository installed, `docker compose up` or
      `uvicorn api.main:app` + `npm run dev` tested the day before.
- [ ] `pytest tests/http_api/test_api.py -k live_cycle -q` runs on the laptop (shows
      tamper detection).
- [ ] Follow `docs/FINAL_DEMO_SCRIPT.md`.

## Free-plan upkeep (6-7 months)

- [ ] Once a month: Render service live, Neon storage well under 0.5 GB, CI green.
- [ ] GitHub disables scheduled workflows after 60 days without commits; re-enable
      **Keep API awake** under Actions if needed.
- [ ] Do not add a second free Render service (the 750 free hours a month cover one).
