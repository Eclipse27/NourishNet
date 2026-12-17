"""
Multi-seed statistics for the four Phase D pipelines.

The canonical scenarios are deterministic, so variation comes from seeded input
perturbation (scripts/v2_common.perturb_scenario: donor kg x U(0.85,1.15), prep time
+/-0.5 h, ambient temperature +/-2 C, NGO demand x U(0.85,1.15)). For each seed the
nine scenarios are run through all four pipelines.

Outputs (new files only), results/v2/stats/:
    multiseed_runs.csv      one row per seed x scenario x pipeline
    multiseed_summary.csv   per pipeline: mean and 95% t-interval over seeds of the
                            9-scenario totals (safe kg, past-margin kg, held kg) and
                            mean J
    wilcoxon_tests.csv      paired Wilcoxon signed-rank tests, proposed vs each
                            baseline, paired by (seed, scenario)

Usage: python scripts/run_multiseed_stats.py [--seeds 20]
"""

import argparse

import numpy as np
import pandas as pd
from scipy import stats

from v2_common import PIPELINE_LABELS, out_dir, perturb_scenario
from src.pipeline.baselines import BaselinePipelineRunner
from src.pipeline.orchestrator import NourishNetIntegratedPipeline
from src.pipeline.scenarios import get_scenario

METRICS = ["shipment_safe_delivered_kg", "expired_delivered_kg", "unserved_allocated_kg",
           "plan_level_safe_delivered_kg", "jains_fairness_index"]


def run_all(seeds: int) -> pd.DataFrame:
    pipe = NourishNetIntegratedPipeline()
    base = BaselinePipelineRunner(prediction_service=pipe.prediction_service)
    rows = []
    for seed in range(1, seeds + 1):
        for sid in range(1, 10):
            scen = perturb_scenario(get_scenario(sid), seed)
            m = pipe.run(scen).integrated_metrics
            rows.append({"seed": seed, "scenario_id": scen.scenario_id, "pipeline": PIPELINE_LABELS["proposed"],
                         **{k: m[k] for k in METRICS}})
            for key, a, r in (("fcfs_nn", "FCFS", "Nearest_Neighbour"), ("hpf_cw", "HPF", "Clarke_Wright"),
                              ("prop_nn", "PROPORTIONAL", "Nearest_Neighbour")):
                b = base.run_baseline(scen, a, r)
                rows.append({"seed": seed, "scenario_id": scen.scenario_id, "pipeline": PIPELINE_LABELS[key],
                             **{k: b[k] for k in METRICS}})
        print(f"seed {seed}/{seeds} done", flush=True)
    return pd.DataFrame(rows)


def ci95(x: np.ndarray):
    x = np.asarray(x, dtype=float)
    m = x.mean()
    if len(x) < 2:
        return m, m, m
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return m, m - h, m + h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--out", default="stats", help="folder under results/v2 (default: stats)")
    args = ap.parse_args()
    df = run_all(args.seeds)
    d = out_dir(args.out)
    df.to_csv(f"{d}/multiseed_runs.csv", index=False)

    per_seed = df.groupby(["pipeline", "seed"]).agg(
        safe_kg=("shipment_safe_delivered_kg", "sum"), past_margin_kg=("expired_delivered_kg", "sum"),
        held_kg=("unserved_allocated_kg", "sum"), plan_safe_kg=("plan_level_safe_delivered_kg", "sum"),
        jain=("jains_fairness_index", "mean")).reset_index()
    summ = []
    for p, g in per_seed.groupby("pipeline"):
        row = {"pipeline": p, "seeds": len(g)}
        for col in ["safe_kg", "past_margin_kg", "held_kg", "plan_safe_kg", "jain"]:
            m, lo, hi = ci95(g[col].values)
            row[f"{col}_mean"], row[f"{col}_ci95_low"], row[f"{col}_ci95_high"] = round(m, 4), round(lo, 4), round(hi, 4)
        summ.append(row)
    pd.DataFrame(summ).to_csv(f"{d}/multiseed_summary.csv", index=False)

    tests = []
    prop = df[df.pipeline == PIPELINE_LABELS["proposed"]].set_index(["seed", "scenario_id"])
    for key in ("fcfs_nn", "hpf_cw", "prop_nn"):
        b = df[df.pipeline == PIPELINE_LABELS[key]].set_index(["seed", "scenario_id"])
        for metric in METRICS:
            x, y = prop[metric].align(b[metric], join="inner")
            diff = (x - y).values
            nz = np.count_nonzero(np.abs(diff) > 1e-9)
            if nz == 0:
                stat, pval = float("nan"), 1.0
            else:
                res = stats.wilcoxon(x.values, y.values, zero_method="wilcox", alternative="two-sided")
                stat, pval = float(res.statistic), float(res.pvalue)
            tests.append({"baseline": PIPELINE_LABELS[key], "metric": metric, "n_pairs": len(diff), "nonzero_pairs": nz,
                          "median_diff_proposed_minus_baseline": round(float(np.median(diff)), 4),
                          "mean_diff_proposed_minus_baseline": round(float(diff.mean()), 4),
                          "wilcoxon_statistic": stat, "p_value": pval, "significant_0_05": pval < 0.05})
    pd.DataFrame(tests).to_csv(f"{d}/wilcoxon_tests.csv", index=False)
    print(pd.DataFrame(summ).to_string(index=False))
    print(pd.DataFrame(tests)[["baseline", "metric", "median_diff_proposed_minus_baseline", "p_value"]].to_string(index=False))


if __name__ == "__main__":
    main()
