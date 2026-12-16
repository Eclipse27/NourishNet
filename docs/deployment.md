# Production deployment (free tier)

Live since 2026-12-16. Everything runs on free plans that **cannot bill you**: none
of the three services has a payment method on file, and free plans stop or sleep
instead of charging.

| Part | Service / plan | Address | Notes |
|---|---|---|---|
| Website | Vercel Hobby | https://nourishnet-delta.vercel.app | Builds on every push; previews for PRs |
| API | Render free web service (Docker, Singapore) | https://nourishnet-api-ahsj.onrender.com (`/docs` for OpenAPI) | Auto-deploys from git; 512 MB RAM, shared CPU |
| Database | Neon free PostgreSQL 16 (aws-ap-southeast-1) | project `nourishnet` | 0.5 GB storage; auto-suspends when idle; does not expire |
| Keep-awake | GitHub Actions (`keep-awake.yml`) | pings `/livez` every 10 min | Free on public repos; `/livez` does not touch the database |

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

* **Cold start**: if the keep-awake job is off, the API sleeps after 15 minutes and
  the first request takes about a minute; the sign-in page shows "starting the server".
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
Neon console (storage well under 0.5 GB), GitHub Actions (keep-awake runs green).
Scheduled workflows only run from the default branch, so `keep-awake.yml` starts once
it is merged into `main`. GitHub disables scheduled workflows after 60 days without
commits to the repository: re-enable it under Actions if that happens.

## Redeploying

* API: push to the branch Render tracks (currently `claude/complete-project`; switch
  it to `main` after the PR is merged: Render → Settings → Branch).
* Website: Vercel deploys `main` to production automatically once the Vercel GitHub
  app is connected (it is); or run `vercel deploy --prod`.
* Database migrations run automatically when the API starts (`alembic upgrade head`).
