# Multi-seed statistics, rerun with deterministic baselines (2026-12-17)

`python scripts/run_multiseed_stats.py --out stats_deterministic` after the
nearest-neighbour tie-break fix (see `../deterministic_baselines/README.md`). Same 20
seeded perturbations x 9 scenarios x 4 pipelines as `../stats/`, which is kept as it was.

What changed compared with `../stats/`: only the two nearest-neighbour baselines.

| Pipeline | Safe kg mean (old -> new) | Past-margin kg mean (old -> new) |
|---|---|---|
| Proposed (PAPS 2.0 + PA-VRP) | 1,937.59 -> 1,937.59 | 0.00 -> 0.00 |
| FCFS + NN | 1,709.01 -> 1,714.13 | 428.32 -> 423.19 |
| HPF + Clarke-Wright | 1,920.03 -> 1,920.03 | 216.75 -> 216.75 |
| Proportional + NN | 1,061.60 -> 1,092.01 | 1,212.11 -> 1,181.70 |

Every Wilcoxon test keeps the same outcome. In particular shipment-safe kg against
HPF + Clarke-Wright is still **not** significantly different (p = 0.195).
