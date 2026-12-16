"""
Re-run Phase D scenarios 1-9 with each opt-in research flag and report the diff
against the audited proposed-pipeline rows (results/phase_d/csv/
phase_d_scenario_comparison.csv). New files only:
    results/v2/min_drop/min_drop_runs.csv,        min_drop_diff.csv
    results/v2/shift_enforced/shift_enforced_runs.csv, shift_enforced_diff.csv
"""

import pandas as pd

from v2_common import out_dir
from src.pipeline.orchestrator import NourishNetIntegratedPipeline
from src.pipeline.scenarios import get_scenario

KEYS = [("shipment_safe_delivered_kg", "shipment_safe_delivered_kg"), ("unserved_allocated_kg", "unserved_allocated_kg"),
        ("total_allocated_kg", "allocated_kg"), ("jains_fairness_index", "jains_fairness_index"),
        ("total_route_distance_km", "route_distance_km"), ("max_individual_vehicle_duration_min", "max_vehicle_tour_min"),
        ("shift_violations_count", "shift_violations_count"), ("total_shipments_count", "total_shipments_count")]


def run(flag: str, folder: str):
    pipe = NourishNetIntegratedPipeline(**{flag: True})
    audited = pd.read_csv("results/phase_d/csv/phase_d_scenario_comparison.csv")
    audited = audited[audited.pipeline.str.startswith("Proposed")].set_index("scenario_id")
    runs, diffs = [], []
    for sid in range(1, 10):
        scen = get_scenario(sid)
        res = pipe.run(scen)
        m = res.integrated_metrics
        small = sum(1 for a in res.stage_2_allocation.allocations if a.allocated_kg < 5.0)
        row = {"scenario_id": scen.scenario_id, "flag": flag, "status": res.status, "sub_5kg_drops": small,
               **{k: m[k] for k, _ in KEYS}, "all_invariants_pass": all(res.invariants_verified.values())}
        runs.append(row)
        ref = audited.loc[scen.scenario_id]
        d = {"scenario_id": scen.scenario_id}
        for k, ck in KEYS:
            d[f"{ck}_audited"] = ref[ck]
            d[f"{ck}_flag"] = m[k]
            d[f"{ck}_delta"] = round(float(m[k]) - float(ref[ck]), 4)
        diffs.append(d)
    od = out_dir(folder)
    pd.DataFrame(runs).to_csv(f"{od}/{folder}_runs.csv", index=False)
    df = pd.DataFrame(diffs)
    df.to_csv(f"{od}/{folder}_diff.csv", index=False)
    tot = {ck: round(df[f"{ck}_delta"].sum(), 2) for _, ck in KEYS}
    print(f"{flag}: total deltas vs audited: {tot}")


if __name__ == "__main__":
    run("enforce_min_drop_size", "min_drop")
    run("enforce_shift_limit_in_insertion", "shift_enforced")
