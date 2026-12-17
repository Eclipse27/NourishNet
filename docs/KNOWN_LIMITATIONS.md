# Known limitations

Plain statements of what NourishNet does not show or does not do, with the numbers
behind them. The tracked list with status is in `docs/limitations_and_future_work.md`;
this page explains the ones examiners ask about most.

## 1. Shipment-level vs plan-level safe delivery

The project reports two different "safe delivered" numbers. They answer different
questions, and mixing them up makes the baselines look much better or much worse.

* **Shipment-level safe kg** (`shipment_safe_delivered_kg`): add up every individual
  shipment that arrived with at least 60 minutes of shelf life left. Shipments that
  arrived too late are counted separately as "past margin".
* **Plan-level safe kg** (`plan_level_safe_delivered_kg`): for each scenario, count all
  delivered food as safe **only if the whole route plan has zero spoilage violations**;
  if even one shipment arrives past the margin, that scenario counts **0**. This is
  the stricter, "would an operator accept this plan?" measure
  (`src/pipeline/orchestrator.py`, line 344).

Over scenarios 1-9 (committed audit):

| Pipeline | Shipment-level safe kg | Past margin kg | Plan-level safe kg |
|---|---:|---:|---:|
| Proposed (PAPS 2.0 + PA-VRP) | 1,867.94 | 0.00 | 1,867.94 |
| FCFS + NN | 1,855.00 | 415.00 | 1,050.00 |
| HPF + Clarke-Wright | 1,830.00 | 360.00 | 480.00 |
| Proportional + NN | 1,058.88 | 1,281.13 | 0.00 |

For the proposed pipeline the two numbers are equal, because it never delivers past the
margin. On shipment-level safe kg the proposed pipeline is only slightly ahead of FCFS+NN
and HPF+CW, and in the multi-seed study the difference against HPF+CW is **not
statistically significant** (p = 0.195). The clear wins are zero past-margin food and
plan-level safety.

## 2. Why the surplus prediction R² is only 0.0966

Surplus is how much a shop has left unsold. In the bakery data it is small, noisy and
mostly random: on many days a few items are left over for reasons the data does not
record (weather, a cancelled order, a staff decision). With only the information
available before the day starts, no model beat the average (best R² −0.0286). Adding
the morning order quantity helps a little: Gradient Boosting reaches R² 0.0966, WAPE
85.58%, meaning the error is almost as large as the surplus itself. Retraining during
the audit reproduced these numbers exactly. Because the forecast is not useful, the
live system uses the **quantity the donor declares**, and the forecast is reported as a
negative result.

## 3. Why the perishability model uses synthetic data

There is no public dataset of measured remaining shelf life for Indian cooked food at
different temperatures and times. Measuring it needs microbiology or sensory testing.
So the project generated 2,500 samples from the Arrhenius equation (reactions speed up
with temperature), anchored to USDA FoodKeeper storage ranges, with ±1.5 °C sensor
noise. The Random Forest then learns that formula very well (MAE 0.1573 h, R² 0.999),
but this mainly proves it can recover the formula that made the data. Tests outside
that data show the limits: leaving bakery out gives R² −500.2, leaving produce out
gives 0.0579, and above 30 °C the error grows 3.6 times. It is a working, honest
benchmark, not a validated food-safety model.

## 4. Why UK NGO data and bakery sales are proxies

* **NGO profiles** come from 1,025 UK food banks (GiveFood open data), because no open,
  geocoded dataset of Indian NGOs with their capacities exists. They are used only to
  find NGO "types" by clustering. The 8 Chennai NGOs in the scenarios have real
  locations, but their capacities and priority weights are **assumed**.
* **Demand** is modelled on one European bakery chain's daily sales, as a stand-in for
  how much an NGO will need. Real NGO intake records would be needed for real
  forecasts.

## 5. Why PA-VRP can leave some food unserved

PA-VRP is a fast constructive heuristic. It takes shipments one at a time in urgency
order and puts each into the cheapest **safe** position on some van. It never goes back
to rearrange earlier decisions. If no safe position exists when a shipment's turn comes,
the food is held back (472.08 kg over scenarios 1-9) rather than sent late. Some of that
food could have been delivered with a better arrangement: Google OR-Tools, given the
same shipments and the same 60-minute rule but 10 s per instance and a "maximise kg"
objective, safely delivered 2,214.65 kg against PA-VRP's 1,867.94 kg (PA-VRP took 1.33 s
in total). So PA-VRP is safe and fast, not optimal. A local-search improvement step
is the obvious next step.

## 6. Why the hash chain is tamper-evident, not tamper-proof

Each custody record stores the SHA-256 hash of the previous record, so changing any old
record breaks every hash after it, and **Verify** shows exactly where (this is tested).
But the chain lives in the same database as everything else. Someone with full write
access to the database could recompute and rewrite a whole chain so it verifies again.
To make that detectable too, the latest hash must be published somewhere the database
owner cannot change (for example a signed daily digest sent to partners). That is not
built.

## 7. Why the anti-starvation boost has limited measured effect

PAPS 2.0 has two fairness terms. The **fairness-debt** term raises an NGO's weight when
it has received a smaller share of its need so far. The **anti-starvation boost** adds
extra weight after consecutive rounds with nothing. In the ablation, removing fairness
debt drops mean Jain fairness from 0.9521 to 0.7944, but removing the boost changes it
only to 0.9520, and the mean longest starvation streak stays at 0.6 rounds with or
without it (`results/paps2_validation/paps2_ablation_results.csv`). Starvation streaks
in these runs are short, so a term that only grows with the streak length (β = 0.5 per
round) adds little on top of fairness debt. The ablation shows the effect is small; it
does not prove why, and longer or harsher scarcity runs might show a difference. On the
evidence we have, the boost is close to redundant and should not be claimed as a
contribution.

## 8. Other limitations

* **No field trial.** 9 designed scenarios on 17 sites; no food was moved.
* **Route times are planned, not measured.** No GPS or vehicle telemetry.
* **Free hosting sleeps.** The API on Render's free plan sleeps after 15 idle minutes.
  The scheduled keep-awake job is throttled by GitHub (2 runs in 18 hours), so the first
  request after a quiet period can take about a minute.
* **PAPS stalls on very large networks.** At 250 synthetic sites it allocated about
  98 kg of about 6,052 kg because of a first-round minimum-drop rule.
* **Prop+NN baseline value changed after the determinism fix**: 1,110.88 kg safe instead
  of the committed 1,058.88 kg (see `results/v2/deterministic_baselines/`). The paper
  manuscript does not use this number; the website and the committed audit still show
  the committed value.
* **Accounts:** no email service (admins reset passwords by hand); no token revocation
  list (disabling a user takes effect on the next request, but changing a password does
  not end other sessions until they expire after 8 hours).
* **Rate limiting** is in memory, per process, and trusts the first `X-Forwarded-For`
  address, which a client calling the API directly can fake. The per-email login limit
  still applies.
