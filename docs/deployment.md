# Production deployment (free tier)

Live since 2026-12-16. Everything runs on free plans that **cannot bill you**: none
of the three services has a payment method on file, and free plans stop or sleep
instead of charging.

| Part | Service / plan | Address | Notes |
|---|---|---|---|
| Website | Vercel Hobby | https://nourishnet-delta.vercel.app | Builds on every push; previews for PRs |
| API | Render free web service (Docker, Singapore) | https://nourishnet-api-ahsj.onrender.com (`/docs` for OpenAPI) | Tracks `main`, but pushes do **not** trigger a deploy yet (see Redeploying); 512 MB RAM, shared CPU |
| Database | Neon free PostgreSQL 16 (aws-ap-southeast-1) | project `nourishnet` | 0.5 GB storage; auto-suspends when idle; does not expire |
| Keep-awake | GitHub Actions (`keep-awake.yml`) | scheduled every 10 min, **but GitHub runs it far less often** (2 runs in the first 18 h) | Free; `/livez` does not touch the database. Do not rely on it, see below |

## Configuration

Render environment (dashboard → nourishnet-api → Environment): `APP_ENV=production`,
`DATABASE_URL` (Neon), `JWT_SECRET` (48 random chars, same as Vercel),
`ADMIN_EMAIL` / `ADMIN_PASSWORD` (first administrator, created on first start),
`CORS_ORIGINS=https://nourishnet-delta.vercel.app`, `CREATE_TABLES_ON_START=false`
(Alembic runs on every start), `SEED_NETWORK=true` (17-site pilot network, 4 vans),
`SEED_DEMO_ACCOUNTS=false`, `ENFORCE_SHIFT_IN_INSERTION=true`.

Vercel environment: `NOURISHNET_API_URL` and `NEXT_PUBLIC_API_PUBLIC_URL` (the Render
URL), `JWT_SECRET`, `NEXT_PUBLIC_SHOW_DEMO_PASSWORD=0`. `NEXT_PUBLIC_*` values are
baked in at build time: redeploy the website after changing them.

Secrets are never in git. To rotate `JWT_SECRET`, change it on Render and Vercel,
then redeploy both (everyone is signed out).

## Accounts

* The first administrator comes from `ADMIN_EMAIL` / `ADMIN_PASSWORD`. Add your own
  admin account under **Users**, then change or remove the bootstrap one.
* Donor kitchens and NGOs sign up at `/signup`; a dispatcher approves or rejects them
  under **Users**. Until approved they cannot sign in and their site is inactive.
* Staff (dispatchers, drivers, admins) are created by an admin and get a one-time
  temporary password; they must choose their own at first sign-in.
* Forgotten password: an admin uses **Reset password** (there is no email service).

## Limits of the free plans (and what happens at them)

* **Cold start**: the API sleeps after 15 idle minutes and the first request takes up to
  about a minute; the sign-in page shows "starting the server". GitHub throttles
  scheduled workflows on quiet repositories, so the keep-awake job does **not** keep the
  API awake in practice (measured: 2 runs in 18 hours instead of ~108). Before a demo,
  open the site 2-3 minutes early. For a reliable ping, add a free external monitor
  (for example UptimeRobot or cron-job.org, 5-minute interval) on `/livez`; this needs
  an account in your name, so it was not set up automatically.
* **Render 750 free instance-hours/month**: one always-on service uses ~744. Do not add
  a second free Render service, or both will be suspended late in the month.
* **Neon free**: 0.5 GB storage (years of this project's data) and a monthly compute
  allowance; the database suspends after 5 idle minutes, so idle time is free.
* **Pipeline speed**: a full run takes ~15-20 s on the free CPU (about 1 s on a laptop).
  The website allows up to 60 s.
* **Vercel Hobby** is for non-commercial use. For a commercial launch move the website
  to Vercel Pro (or any Node host, see `Dockerfile.web`) and the API to a paid instance.

## Keeping it up for 6-7 months

Nothing expires on these plans. Check once a month: Render dashboard (service live),
Neon console (storage well under 0.5 GB), GitHub Actions (CI green; keep-awake runs, however rarely).
Scheduled workflows only run from the default branch, so `keep-awake.yml` starts once
it is merged into `main`. GitHub disables scheduled workflows after 60 days without
commits to the repository: re-enable it under Actions if that happens.

## Redeploying

* API: Render tracks `main`, but in the release audit a push to `main` did **not**
  start a deploy (the service is not linked to the repository through the Render
  GitHub app, so Render gets no push notification). Until that is fixed, after each
  push open the Render dashboard -> the `nourishnet-api` service -> **Manual Deploy**
  -> **Deploy latest commit** (or call `POST /v1/services/<id>/deploys` with a Render
  API key). Permanent fix: Render -> Settings -> Build & Deploy -> connect the
  repository through GitHub, then auto-deploy on commit works.
* Website: Vercel deploys `main` to production automatically once the Vercel GitHub
  app is connected (it is); or run `vercel deploy --prod`.
* Database migrations run automatically when the API starts (`alembic upgrade head`).
