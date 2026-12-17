# Deterministic baseline rerun (release audit, 2026-12-17)

**Why:** the nearest-neighbour baseline router (`src/routing/baselines.py`) broke ties in
travel time (several requests at the same donor) in Python `set` order, which changes
with `PYTHONHASHSEED`. Over 8 hash seeds the committed audit's baselines moved:

| Pipeline | Shipment-safe kg across seeds | Past-margin kg across seeds |
|---|---|---|
| FCFS + NN | 1,855.00 or 1,780.00 | 415.00 or 490.00 |
| HPF + Clarke-Wright | 1,830.00 (stable) | 360.00 (stable) |
| Proportional + NN | 1,016.78 to 1,128.00 | 1,212.01 to 1,323.23 |
| Proposed (PAPS 2.0 + PA-VRP) | 1,867.94 (stable) | 0.00 (stable) |

**Fix:** ties are now broken by move type and request id. With the fix, 6 different hash
seeds give identical output.

**Files:** produced by `python scripts/verify_audit_reproduces.py` (which redirects the
audit's writes to a temp folder) and copied here:

* `numerical_consistency_audit_matrix.csv`: per scenario and pipeline.
* `reconciled_benchmark_summary.csv`: totals over scenarios 1-9.

**Result against the committed audit** (`results/phase_d/final_audit/`, unchanged):

| Pipeline | Committed safe / past margin kg | Deterministic safe / past margin kg |
|---|---|---|
| Proposed | 1,867.94 / 0.00 | 1,867.94 / 0.00 (identical) |
| FCFS + NN | 1,855.00 / 415.00 | 1,855.00 / 415.00 (identical) |
| HPF + CW | 1,830.00 / 360.00 | 1,830.00 / 360.00 (identical) |
| Proportional + NN | 1,058.88 / 1,281.13 | 1,110.88 / 1,229.13 (differs) |

Proportional + NN also changes in plan-level safe kg (0 -> 210), shipment compliance
(45.04% -> 47.33%) and longest tour (21.26 h -> 21.28 h). The conclusions do not change:
the proposed pipeline is the only one with 0 kg past the margin, and it delivers the
most shipment-safe food. The original audited files and the paper were not modified.
