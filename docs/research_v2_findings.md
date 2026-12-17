# Research findings from the v2 experiments

All outputs are new files under `results/v2/`; nothing in `results/` outside `v2/`
was modified. Scripts are in `scripts/` and listed in `docs/setup_guide.md`.

## 1. Which part does the work? (`results/v2/allocator_router/`)

Each allocator paired with the same PA-VRP router, scenarios 1-9 (2,340 kg allocated):

| Allocator + PA-VRP | Safe kg | Past margin kg | Held back kg | Mean Jain |
|---|---:|---:|---:|---:|
| PAPS 2.0 | 1,867.94 | 0 | 472.08 | 0.9738 |
| FCFS | 2,255.00 | 0 | 85.00 | 0.8665 |
| Priority-first (HPF) | 2,200.00 | 0 | 140.00 | 0.8644 |
| Proportional | 1,947.06 | 0 | 392.95 | 0.9984 |

The PAPS row reproduces the audited proposed result exactly. **The zero-past-margin
property comes from PA-VRP**, not from PAPS. PAPS spreads food over more NGOs (higher
Jain than FCFS/HPF), which creates more, smaller, farther drops, which the router then
cannot always serve safely. The paper should present the allocator and the router as
separate contributions.

## 2. Multi-seed statistics (`results/v2/stats/`)

20 seeded input perturbations (donor kg and NGO demand x U(0.85, 1.15), preparation
time +/-0.5 h, temperature +/-2 C) x 9 scenarios x 4 pipelines. Totals over the 9
scenarios, mean and 95% t-interval over seeds:

| Pipeline | Safe kg | Past-margin kg | Held kg | Mean Jain |
|---|---|---:|---:|---:|
| Proposed (PAPS 2.0 + PA-VRP) | 1,937.6 [1,909.1, 1,966.1] | 0.0 | 336.3 | 0.9682 |
| FCFS + NN | 1,709.0 [1,671.1, 1,746.9] | 428.3 | 135.1 | 0.8530 |
| HPF + Clarke-Wright | 1,920.0 [1,880.6, 1,959.5] | 216.8 | 135.6 | 0.8509 |
| Proportional + NN | 1,061.6 [1,035.3, 1,087.9] | 1,212.1 | 0.0 | 0.9979 |

Paired Wilcoxon signed-rank tests (proposed vs baseline, 180 seed x scenario pairs):
past-margin kg is lower than every baseline (p < 1e-10); plan-level safe kg is higher
than every baseline (p < 1e-19). **Shipment-level safe kg vs HPF + Clarke-Wright is not
significantly different (mean +1.95 kg per pair, p = 0.19).** Baseline numbers inherit
the set-ordering nondeterminism described in section 6.

## 3. Opt-in flags (`results/v2/min_drop/`, `results/v2/shift_enforced/`)

* `enforce_min_drop_size` (5 kg): summed over scenarios 1-9, safe kg +75.15, held-back
  kg -75.32, 5 fewer shipments, summed Jain -0.1428, longest-tour sum +71.8 min. Fewer
  tiny drops let the router serve more food, at a cost in fairness.
* `enforce_shift_limit_in_insertion`: no change on scenarios 1-9 (every audited tour
  is already under 480 min). It matters for live cycles: with all 8 NGOs active the
  default router produced a 533-min tour, which the verify stage flagged; with the flag
  on the longest tour was 466 min and all invariants passed.

Both default to off, so audited numbers and the 38 original tests are unchanged.

## 4. PA-VRP vs OR-Tools (`results/v2/ortools/`)

Same PAPS shipments, same 60-min buffer and 15-min service; OR-Tools pickup-and-delivery
with time windows, 480-min shift, droppable shipments penalised by kg, guided local
search with a 10 s limit per instance. OR-Tools plans were re-timed with the exact
(unrounded) OSRM durations.

| | Safe kg (9 scenarios) | Distance km | Runtime |
|---|---:|---:|---:|
| PA-VRP | 1,867.94 | 1,601.96 | 1.33 s total |
| OR-Tools | 2,214.65 | 1,079.41 | 90 s total (time limit) |

0 buffer violations in the OR-Tools plans under exact re-timing. PA-VRP is fast and
safe but leaves 346.7 kg (about 16%) of safely deliverable food unserved on these
instances. OR-Tools results depend on the time limit and CPU.

## 5. Scalability (`results/v2/scalability/`)

Synthetic networks, 3 seeds each:

| Sites | Shipments | Allocated / supply kg | PAPS s | PA-VRP s |
|---:|---:|---|---:|---:|
| 17 | ~60 | ~405 / ~406 | 0.003 | 0.10 |
| 50 | ~500 | ~1,164 / ~1,180 | 0.012 | 3.3 |
| 100 | ~1,470 | ~1,844 / ~2,414 | 0.027 | 25.2 |
| 250 | 125-250 | **~98 / ~6,052** | 0.039 | 1.7 |

PA-VRP time grows quickly with the number of shipments (insertion over all positions
with deep copies). At 250 sites **PAPS allocates almost nothing**: with ~125 eligible
NGOs every first-round proportional share is below 2 kg, the first-iteration
minimum-drop rule in `src/allocation/engine.py` zeroes all of them, nothing is
allocated in that iteration and the loop exits. At 100 sites 16-19 of 49 lots got
nothing for the same reason. This does not affect the 17-site study but limits the
algorithm as written.

## 6. Reproducibility of the baselines

`scripts/final_numerical_consistency_audit.py` re-runs all pipelines. The proposed
pipeline reproduces the committed audit exactly. FCFS + NN and Prop + NN rows change
between runs because `src/routing/baselines.py` iterates a Python `set` of request ids
(order depends on `PYTHONHASHSEED`). Recommendation: sort before iterating and
regenerate baseline rows into `results/v2/`; do not edit the audited files in place.

**Update (release audit, 2026-12-17): done.** Ties in the nearest-neighbour router are
now broken by request id, and 6 hash seeds give identical output. FCFS + NN and HPF + CW
then match the committed audit exactly; Prop + NN differs (1,110.88 kg safe / 1,229.13 kg
past margin vs committed 1,058.88 / 1,281.13). The deterministic rerun is in
`results/v2/deterministic_baselines/` and the multi-seed statistics were rerun into
`results/v2/stats_deterministic/` (all Wilcoxon outcomes unchanged; HPF + CW still
p = 0.195). The committed audit files were not edited. Sections 1, 4 and 5 used only
PA-VRP and are unaffected.

## 7. Is the OR-Tools comparison like for like? (release audit)

| Aspect | Same? | Detail |
|---|---|---|
| Input shipments | yes | the same PAPS 2.0 allocations for scenarios 1-9 |
| Safety rule | yes | arrival + 15 min service + 60 min buffer <= shelf life, as a hard time window |
| Vehicles and capacity | yes | the scenario's fleet and capacities; pickup before delivery on the same van |
| Shift limit | no | OR-Tools enforces 480 min during search; PA-VRP checks it afterwards by default (no audited tour exceeds it) |
| Objective | no | OR-Tools maximises kg served (drop penalty proportional to kg) then minimises distance; PA-VRP inserts by urgency at least added cost |
| Time budget | no | OR-Tools 10 s per instance (90 s total); PA-VRP has no budget and took 1.33 s total |
| Travel times | nearly | OR-Tools uses whole minutes in search; its plans were re-timed with exact durations (0 buffer violations) |
| Determinism | no | guided local search under a wall-clock limit can return different plans on a different CPU |

So the comparison is fair on inputs and on the safety rule, and deliberately unequal on
compute and objective. It supports "PA-VRP is fast and safe but leaves food a stronger
optimiser can still deliver safely"; it does not support a claim that either method is
optimal. It was not rerun because the baseline fix does not touch PAPS or PA-VRP.
