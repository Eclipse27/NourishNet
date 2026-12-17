# Final demonstration script (12-15 minutes)

Website: https://nourishnet-delta.vercel.app. Sign-in emails are in
`docs/user_manual.md`; passwords are kept privately by the project owner and are not
in this repository.

## Before you start (10 minutes before)

1. **Wake the API.** Open the website and go to **Sign in**. The free API sleeps after
   15 idle minutes and the first request can take about a minute ("starting the
   server"). Wait until the sign-in form is enabled.
2. Open **four browser profiles or windows** (or one normal + private windows), one
   each for dispatcher, donor, driver and NGO, and sign in to each. Use a phone for the
   driver if you want to show the camera.
3. Print or keep open one shipment QR code from **Traceability** (dispatcher) in case
   you scan with a camera.
4. **Fallbacks ready:** a laptop with the repository, `pip install -r requirements.txt
   -r api/requirements.txt` done and `npm ci` done (see `docs/setup_guide.md`); and
   the screenshots in `docs/screenshots/`. If the live site is down, start everything
   locally with `docker compose up` or with `uvicorn api.main:app` + `npm run dev`
   (the local API seeds demo accounts when `SEED_DEMO_ACCOUNTS=true`).

## The demo

| # | Time | Page | Action | What the audience should see | If it fails |
|---|---|---|---|---|---|
| 1 | 1 min | Home `/` | Scroll the top section. | The problem (food spoils, unfair sharing, no trust) and the headline: 1,867.94 kg delivered safely, 0 kg past the 60-minute margin, mean Jain 0.9738 over 9 scenarios. | Use `docs/screenshots/01-home.png`. The home page does not need the API. |
| 2 | 1.5 min | **System** `/system` | Walk through the four stages. | Prediction -> PAPS 2.0 allocation -> PA-VRP routing -> verification and custody chain. Mention the stack: Next.js on Vercel, FastAPI + PostgreSQL on Render and Neon. | Draw the four boxes; `docs/architecture.md` has the diagram. |
| 3 | 1.5 min | **Models** `/models` | Show the shelf-life table, then the surplus row. | Random Forest shelf life MAE 0.1573 h (about 9 min), R² 0.999 on synthetic data; **say** it fails on unseen categories (bakery left out R² −500.2). Surplus best R² 0.0966, so donors' declared quantities are used. | Static page; no API needed. |
| 4 | 2 min | **Allocation** `/allocation` | Move the priority / fairness sliders. | NGO shares change live; explain the PAPS weight (priority x fairness debt x starvation boost x distance friction) and that the most urgent food is shared first. Show the scarcity table: PAPS 0% starvation vs 50% FCFS and 75% HPF. | Static page with in-browser calculation; no API needed. |
| 5 | 1.5 min | **Routing** `/routing` | Pick a scenario and show the map and timeline. | Van routes on the map, 15-minute stops, every drop clears the 60-minute buffer. Say PA-VRP drives longer routes and holds food back rather than deliver it late. | Map tiles need internet; markers and routes still draw without tiles. |
| 6 | 1 min | Donor app `/m/donor` (donor) | **Post surplus**: Cooked meals, 20 kg, cooked 0.5 h ago. | The shelf-life model's estimate appears immediately and the donation shows as OPEN. | If the API is asleep, wait for "starting the server"; if it stays down, switch to the local fallback. |
| 7 | 1.5 min | Operations `/app` (dispatcher) | Input **Open donations in the database (live cycle)**, keep "Enforce the 8-hour shift" ticked, press **Run pipeline**. | "Run #N: pipeline ~15-20 s on the server ... Status OK/PARTIAL". Then **Allocation** shows who gets what and the fairness index; **Routes** shows the vans. Alternative: choose **Scenario 1** to reproduce the audited 291.09 kg, J 0.9974. | If it takes long, it is the free CPU (up to 60 s). If it errors, open **research view** from the sign-in page and show recorded Scenario 1 (labelled "recorded run"). |
| 8 | 1.5 min | Driver app `/m/driver` (driver, ideally a phone) | Open the first stop, **Scan QR with camera** (or type the hand-off code), confirm pickup, then the delivery. | The stop turns to picked up, then delivered. A driver only sees their own van. | No camera permission or no HTTPS camera: use the manual code field (same request). |
| 9 | 0.5 min | NGO app `/m/ngo` (NGO) | **Confirm receipt** on the delivered shipment. | Status RECEIVED. | Dispatcher can confirm on the NGO's behalf. |
| 10 | 1.5 min | **Traceability** `/app/trace` (dispatcher) | Select the shipment, press **Re-check chain in this browser**. | "✓ chain intact": POSTED -> ALLOCATED -> PICKED_UP -> DELIVERED -> RECEIVED, each with its SHA-256 hash and the previous hash; the browser recomputes it independently of the server. To show **tamper detection**, run on the laptop: `pytest tests/http_api/test_api.py -k live_cycle -q`. That test edits record 2 in the database and checks that verification fails at record 2. | Research view: Traceability also re-verifies a recorded chain in the browser with no API. |
| 11 | 1 min | **Results** `/results` | Show the four-pipeline table. | Proposed: 0 kg past margin, 100% safe shipments, longest tour 5.82 h. Baselines: 360-1,281 kg past margin. Explain shipment-level vs plan-level safe (see `docs/KNOWN_LIMITATIONS.md` section 1). | Static page. |
| 12 | 1 min | **Limitations** `/limitations` | Read three items aloud. | No field trial; synthetic shelf-life data; safety comes from the router (FCFS + PA-VRP also has 0 past margin) and PA-VRP leaves food OR-Tools can deliver (2,214.65 vs 1,867.94 kg). | Static page. |
| 13 | 0.5 min | (talk) | Conclusion. | Safe and fair redistribution with a verifiable custody record, built on honest, reproducible numbers; next steps are a pilot, real shelf-life measurements, and a stronger router. | |

Optional, 1 minute, shows it is a real product: open **Sign up** in a private window,
register a new NGO, then as admin open **Users** and approve it.

## Things not to claim

* That the shelf-life model is validated for real food safety (it learns a synthetic formula).
* That PAPS 2.0 makes deliveries safe (PA-VRP does; PAPS adds fairness).
* That the custody chain cannot be tampered with (it is tamper-evident only).
* That the system was tested in the field, or that route times are measured.
* That the proposed pipeline delivers significantly more safe food than HPF + Clarke-Wright
  at shipment level (p = 0.195); its clear wins are zero past-margin food and fairness.
