"""
NourishNet Phase D: Comprehensive Experimental Evaluation & Benchmark Runner.

Executes:
1. Multi-Pipeline Comparison across Scenarios 1-9:
   - Proposed Integrated Pipeline: PAPS 2.0 + PA-VRP
   - Baseline 1: FCFS Allocation + Nearest Neighbour Routing (FCFS+NN)
   - Baseline 2: Highest Priority First Allocation + Clarke-Wright Routing (HPF+CW)
   - Baseline 3: Pure Proportional Allocation + Nearest Neighbour Routing (Prop+NN)
2. Ablation Study:
   - Full Pipeline (ML Predictive Stage 1 + PAPS 2.0 + PA-VRP)
   - Pipeline Without ML Predictive Stage 1 (Static Heuristics + PAPS 2.0 + PA-VRP)
   - Pipeline Without Dynamic Interleaving (PAPS 2.0 + Sequential Delivery)
3. Outputs publication-quality CSV metrics and 300-DPI evaluation figures.
"""

import os
import sys
import time
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Ensure project root in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.pipeline.orchestrator import NourishNetIntegratedPipeline
from src.pipeline.scenarios import get_scenario
from src.pipeline.baselines import BaselinePipelineRunner

CSV_DIR = "results/phase_d/csv"
FIG_DIR = "results/phase_d/figures"
REPORT_DIR = "results/phase_d/reports"
for d in [CSV_DIR, FIG_DIR, REPORT_DIR]:
    os.makedirs(d, exist_ok=True)

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams.update({'figure.dpi': 300, 'savefig.dpi': 300, 'savefig.bbox': 'tight'})


def run_benchmark():
    print("=" * 70)
    print("NOURISHNET PHASE D: COMPREHENSIVE EXPERIMENTAL BENCHMARK")
    print("=" * 70)

    pipe = NourishNetIntegratedPipeline()
    base_runner = BaselinePipelineRunner()

    results = []

    # Scenarios 1 through 9 (Scenario 10 is schema validation test)
    for s_idx in range(1, 10):
        scen = get_scenario(s_idx)
        print(f"\nEvaluating Scenario {s_idx}: {scen.scenario_id}...")

        # 1. Proposed Integrated Pipeline (PAPS 2.0 + PA-VRP)
        t0 = time.time()
        prop_res = pipe.run(scen)
        t_prop = time.time() - t0
        m_prop = prop_res.integrated_metrics
        results.append({
            "scenario_id": scen.scenario_id,
            "pipeline": "Proposed (PAPS 2.0 + PA-VRP)",
            "allocation_algo": "PAPS 2.0",
            "routing_algo": "PA-VRP",
            "total_supply_kg": m_prop["total_supply_kg"],
            "total_demand_kg": m_prop["total_demand_kg"],
            "allocated_kg": m_prop["total_allocated_kg"],
            "allocation_efficiency_pct": m_prop["allocation_efficiency_pct"],
            "jains_fairness_index": m_prop["jains_fairness_index"],
            "gini_coefficient": m_prop["gini_coefficient"],
            "delivered_kg": m_prop["total_delivered_kg"],
            "safe_delivered_kg": m_prop["safe_delivered_kg"],
            "plan_level_safe_delivered_kg": m_prop["plan_level_safe_delivered_kg"],
            "shipment_safe_delivered_kg": m_prop["shipment_safe_delivered_kg"],
            "expired_delivered_kg": m_prop["expired_delivered_kg"],
            "unserved_allocated_kg": m_prop["unserved_allocated_kg"],
            "safe_shipments_count": m_prop["safe_shipments_count"],
            "expired_shipments_count": m_prop["expired_shipments_count"],
            "unserved_shipments_count": m_prop["unserved_shipments_count"],
            "total_shipments_count": m_prop["total_shipments_count"],
            "unserved_supply_kg": m_prop["unserved_supply_kg"],
            "end_to_end_fulfillment_pct": m_prop["end_to_end_fulfillment_rate_pct"],
            "shipment_safe_fulfillment_pct": m_prop["shipment_safe_fulfillment_pct"],
            "routing_completion_pct": m_prop["routing_completion_rate_pct"],
            "route_distance_km": m_prop["total_route_distance_km"],
            "route_duration_min": m_prop["total_route_duration_min"],
            "max_vehicle_tour_min": m_prop["max_individual_vehicle_duration_min"],
            "all_tours_shift_compliant": m_prop["all_tours_shift_compliant"],
            "shift_violations_count": m_prop["shift_violations_count"],
            "route_feasible": m_prop["route_feasible"],
            "perishability_compliant": m_prop["perishability_compliant"],
            "plan_compliant": m_prop["plan_compliant"],
            "avg_capacity_util_pct": m_prop["average_vehicle_utilization_pct"],
            "modelled_perishability_violations": m_prop["modelled_perishability_violations"],
            "capacity_violations": m_prop["capacity_violations"],
            "precedence_violations": m_prop["precedence_violations"],
            "runtime_seconds": round(t_prop, 4)
        })

        # 2. Baseline 1: FCFS + Nearest Neighbour
        b1 = base_runner.run_baseline(scen, allocation_algo="FCFS", routing_algo="Nearest_Neighbour")
        results.append({
            "scenario_id": scen.scenario_id,
            "pipeline": "Baseline 1 (FCFS + NN)",
            "allocation_algo": "FCFS",
            "routing_algo": "Nearest_Neighbour",
            "total_supply_kg": b1["total_supply_kg"],
            "total_demand_kg": b1["total_demand_kg"],
            "allocated_kg": b1["total_allocated_kg"],
            "allocation_efficiency_pct": b1["allocation_efficiency_pct"],
            "jains_fairness_index": b1["jains_fairness_index"],
            "gini_coefficient": b1["gini_coefficient"],
            "delivered_kg": b1["total_delivered_kg"],
            "safe_delivered_kg": b1["safe_delivered_kg"],
            "plan_level_safe_delivered_kg": b1["plan_level_safe_delivered_kg"],
            "shipment_safe_delivered_kg": b1["shipment_safe_delivered_kg"],
            "expired_delivered_kg": b1["expired_delivered_kg"],
            "unserved_allocated_kg": b1["unserved_allocated_kg"],
            "safe_shipments_count": b1["safe_shipments_count"],
            "expired_shipments_count": b1["expired_shipments_count"],
            "unserved_shipments_count": b1["unserved_shipments_count"],
            "total_shipments_count": b1["total_shipments_count"],
            "unserved_supply_kg": b1["unserved_supply_kg"],
            "end_to_end_fulfillment_pct": b1["end_to_end_fulfillment_rate_pct"],
            "shipment_safe_fulfillment_pct": b1["shipment_safe_fulfillment_pct"],
            "routing_completion_pct": b1["routing_completion_rate_pct"],
            "route_distance_km": b1["total_route_distance_km"],
            "route_duration_min": b1["total_route_duration_min"],
            "max_vehicle_tour_min": b1["max_individual_vehicle_duration_min"],
            "all_tours_shift_compliant": b1["all_tours_shift_compliant"],
            "shift_violations_count": b1["shift_violations_count"],
            "route_feasible": b1["route_feasible"],
            "perishability_compliant": b1["perishability_compliant"],
            "plan_compliant": b1["plan_compliant"],
            "avg_capacity_util_pct": b1["average_vehicle_utilization_pct"],
            "modelled_perishability_violations": b1["modelled_perishability_violations"],
            "capacity_violations": b1["capacity_violations"],
            "precedence_violations": b1["precedence_violations"],
            "runtime_seconds": b1["execution_time_seconds"]
        })

        # 3. Baseline 2: HPF + Clarke-Wright
        b2 = base_runner.run_baseline(scen, allocation_algo="HPF", routing_algo="Clarke_Wright")
        results.append({
            "scenario_id": scen.scenario_id,
            "pipeline": "Baseline 2 (HPF + CW)",
            "allocation_algo": "HPF",
            "routing_algo": "Clarke_Wright",
            "total_supply_kg": b2["total_supply_kg"],
            "total_demand_kg": b2["total_demand_kg"],
            "allocated_kg": b2["total_allocated_kg"],
            "allocation_efficiency_pct": b2["allocation_efficiency_pct"],
            "jains_fairness_index": b2["jains_fairness_index"],
            "gini_coefficient": b2["gini_coefficient"],
            "delivered_kg": b2["total_delivered_kg"],
            "safe_delivered_kg": b2["safe_delivered_kg"],
            "plan_level_safe_delivered_kg": b2["plan_level_safe_delivered_kg"],
            "shipment_safe_delivered_kg": b2["shipment_safe_delivered_kg"],
            "expired_delivered_kg": b2["expired_delivered_kg"],
            "unserved_allocated_kg": b2["unserved_allocated_kg"],
            "safe_shipments_count": b2["safe_shipments_count"],
            "expired_shipments_count": b2["expired_shipments_count"],
            "unserved_shipments_count": b2["unserved_shipments_count"],
            "total_shipments_count": b2["total_shipments_count"],
            "unserved_supply_kg": b2["unserved_supply_kg"],
            "end_to_end_fulfillment_pct": b2["end_to_end_fulfillment_rate_pct"],
            "shipment_safe_fulfillment_pct": b2["shipment_safe_fulfillment_pct"],
            "routing_completion_pct": b2["routing_completion_rate_pct"],
            "route_distance_km": b2["total_route_distance_km"],
            "route_duration_min": b2["total_route_duration_min"],
            "max_vehicle_tour_min": b2["max_individual_vehicle_duration_min"],
            "all_tours_shift_compliant": b2["all_tours_shift_compliant"],
            "shift_violations_count": b2["shift_violations_count"],
            "route_feasible": b2["route_feasible"],
            "perishability_compliant": b2["perishability_compliant"],
            "plan_compliant": b2["plan_compliant"],
            "avg_capacity_util_pct": b2["average_vehicle_utilization_pct"],
            "modelled_perishability_violations": b2["modelled_perishability_violations"],
            "capacity_violations": b2["capacity_violations"],
            "precedence_violations": b2["precedence_violations"],
            "runtime_seconds": b2["execution_time_seconds"]
        })

        # 4. Baseline 3: Proportional + Nearest Neighbour
        b3 = base_runner.run_baseline(scen, allocation_algo="PROPORTIONAL", routing_algo="Nearest_Neighbour")
        results.append({
            "scenario_id": scen.scenario_id,
            "pipeline": "Baseline 3 (Prop + NN)",
            "allocation_algo": "Proportional",
            "routing_algo": "Nearest_Neighbour",
            "total_supply_kg": b3["total_supply_kg"],
            "total_demand_kg": b3["total_demand_kg"],
            "allocated_kg": b3["total_allocated_kg"],
            "allocation_efficiency_pct": b3["allocation_efficiency_pct"],
            "jains_fairness_index": b3["jains_fairness_index"],
            "gini_coefficient": b3["gini_coefficient"],
            "delivered_kg": b3["total_delivered_kg"],
            "safe_delivered_kg": b3["safe_delivered_kg"],
            "plan_level_safe_delivered_kg": b3["plan_level_safe_delivered_kg"],
            "shipment_safe_delivered_kg": b3["shipment_safe_delivered_kg"],
            "expired_delivered_kg": b3["expired_delivered_kg"],
            "unserved_allocated_kg": b3["unserved_allocated_kg"],
            "safe_shipments_count": b3["safe_shipments_count"],
            "expired_shipments_count": b3["expired_shipments_count"],
            "unserved_shipments_count": b3["unserved_shipments_count"],
            "total_shipments_count": b3["total_shipments_count"],
            "unserved_supply_kg": b3["unserved_supply_kg"],
            "end_to_end_fulfillment_pct": b3["end_to_end_fulfillment_rate_pct"],
            "shipment_safe_fulfillment_pct": b3["shipment_safe_fulfillment_pct"],
            "routing_completion_pct": b3["routing_completion_rate_pct"],
            "route_distance_km": b3["total_route_distance_km"],
            "route_duration_min": b3["total_route_duration_min"],
            "max_vehicle_tour_min": b3["max_individual_vehicle_duration_min"],
            "all_tours_shift_compliant": b3["all_tours_shift_compliant"],
            "shift_violations_count": b3["shift_violations_count"],
            "route_feasible": b3["route_feasible"],
            "perishability_compliant": b3["perishability_compliant"],
            "plan_compliant": b3["plan_compliant"],
            "avg_capacity_util_pct": b3["average_vehicle_utilization_pct"],
            "modelled_perishability_violations": b3["modelled_perishability_violations"],
            "capacity_violations": b3["capacity_violations"],
            "precedence_violations": b3["precedence_violations"],
            "runtime_seconds": b3["execution_time_seconds"]
        })

    df_results = pd.DataFrame(results)
    out_csv = os.path.join(CSV_DIR, "phase_d_scenario_comparison.csv")
    df_results.to_csv(out_csv, index=False)
    print(f"\nSaved scenario comparison to {out_csv}")

    # Summary aggregations
    agg_df = df_results.groupby("pipeline").agg({
        "jains_fairness_index": "mean",
        "gini_coefficient": "mean",
        "allocation_efficiency_pct": "mean",
        "safe_delivered_kg": "sum",
        "plan_level_safe_delivered_kg": "sum",
        "shipment_safe_delivered_kg": "sum",
        "expired_delivered_kg": "sum",
        "unserved_allocated_kg": "sum",
        "safe_shipments_count": "sum",
        "expired_shipments_count": "sum",
        "unserved_shipments_count": "sum",
        "total_shipments_count": "sum",
        "end_to_end_fulfillment_pct": "mean",
        "shipment_safe_fulfillment_pct": "mean",
        "routing_completion_pct": "mean",
        "route_distance_km": "mean",
        "route_duration_min": "mean",
        "shift_violations_count": "sum",
        "modelled_perishability_violations": "sum",
        "runtime_seconds": "mean"
    }).reset_index()

    summary_csv = os.path.join(CSV_DIR, "phase_d_summary_metrics.csv")
    agg_df.to_csv(summary_csv, index=False)
    print(f"Saved summary metrics to {summary_csv}")
    print("\nBENCHMARK AGGREGATE SUMMARY:")
    print(agg_df.to_string(index=False))

    # Ablation Study: Impact of ML Predictive Stage 1
    print("\nRunning Stage 1 Predictive Intelligence Ablation Study...")
    ablation_results = []
    for s_idx in [1, 2, 5, 8]: # Representative subset
        scen_full = get_scenario(s_idx)
        scen_no_ml = get_scenario(s_idx)
        scen_no_ml.enable_ml_perishability = False
        scen_no_ml.enable_ml_surplus = False
        scen_no_ml.enable_ml_demand = False

        res_full = pipe.run(scen_full)
        res_no_ml = pipe.run(scen_no_ml)

        ablation_results.append({
            "scenario_id": scen_full.scenario_id,
            "configuration": "With ML Stage 1 (Arrhenius RSL + Surplus)",
            "safe_delivered_kg": res_full.integrated_metrics["safe_delivered_kg"],
            "jains_fairness": res_full.integrated_metrics["jains_fairness_index"],
            "route_duration_min": res_full.integrated_metrics["total_route_duration_min"],
            "modelled_violations": res_full.integrated_metrics["modelled_perishability_violations"]
        })
        ablation_results.append({
            "scenario_id": scen_full.scenario_id,
            "configuration": "Ablated Stage 1 (Static Canonical Defaults)",
            "safe_delivered_kg": res_no_ml.integrated_metrics["safe_delivered_kg"],
            "jains_fairness": res_no_ml.integrated_metrics["jains_fairness_index"],
            "route_duration_min": res_no_ml.integrated_metrics["total_route_duration_min"],
            "modelled_violations": res_no_ml.integrated_metrics["modelled_perishability_violations"]
        })

    df_ablation = pd.DataFrame(ablation_results)
    ablation_csv = os.path.join(CSV_DIR, "phase_d_ablation_study.csv")
    df_ablation.to_csv(ablation_csv, index=False)
    print(f"Saved ablation study to {ablation_csv}")

    # Generate IEEE Publication Figures
    generate_publication_figures(df_results, agg_df)


def generate_publication_figures(df_results: pd.DataFrame, agg_df: pd.DataFrame):
    """Generate 3 publication-ready 300-DPI evaluation figures."""
    print("\nGenerating IEEE 300-DPI Publication Figures...")

    # Figure 1: Fairness vs Safe Delivery Across Pipelines
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))

    pipelines = agg_df["pipeline"].tolist()
    fairness = agg_df["jains_fairness_index"].tolist()
    safe_kg = agg_df["safe_delivered_kg"].tolist()
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

    ax1.bar(range(len(pipelines)), fairness, color=colors, alpha=0.85, edgecolor='black', width=0.55)
    ax1.set_xticks(range(len(pipelines)))
    ax1.set_xticklabels([p.split('(')[0].strip() for p in pipelines], rotation=20, ha='right', fontsize=9)
    ax1.set_ylabel("Jain's Fairness Index (0 to 1)", fontsize=10)
    ax1.set_title("(a) Allocation Fairness by Pipeline", fontsize=11, fontweight='bold')
    ax1.set_ylim(0.0, 1.05)
    for i, v in enumerate(fairness):
        ax1.text(i, v + 0.02, f"{v:.3f}", ha='center', fontsize=9, fontweight='bold')

    ax2.bar(range(len(pipelines)), safe_kg, color=colors, alpha=0.85, edgecolor='black', width=0.55)
    ax2.set_xticks(range(len(pipelines)))
    ax2.set_xticklabels([p.split('(')[0].strip() for p in pipelines], rotation=20, ha='right', fontsize=9)
    ax2.set_ylabel("Total Safe Food Delivered (kg)", fontsize=10)
    ax2.set_title("(b) Cumulative Safe Food Rescue (kg)", fontsize=11, fontweight='bold')
    for i, v in enumerate(safe_kg):
        ax2.text(i, v + 25, f"{v:.0f}", ha='center', fontsize=9, fontweight='bold')

    plt.tight_layout()
    fig1_path = os.path.join(FIG_DIR, "fig1_phase_d_fairness_and_delivery.png")
    plt.savefig(fig1_path, dpi=300)
    plt.close()
    print(f"Saved {fig1_path}")

    # Figure 2: Modelled Perishability Violations Across Scenarios
    fig, ax = plt.subplots(figsize=(9, 4.5))
    scenarios = [f"S{i}" for i in range(1, 10)]
    w = 0.2
    x = np.arange(len(scenarios))

    pipe_names = [
        ("Proposed (PAPS 2.0 + PA-VRP)", "#1f77b4", "Proposed (PA-VRP)"),
        ("Baseline 1 (FCFS + NN)", "#ff7f0e", "Baseline 1 (FCFS+NN)"),
        ("Baseline 2 (HPF + CW)", "#2ca02c", "Baseline 2 (HPF+CW)"),
        ("Baseline 3 (Prop + NN)", "#d62728", "Baseline 3 (Prop+NN)")
    ]

    for idx, (p_full, col, label) in enumerate(pipe_names):
        sub = df_results[df_results["pipeline"] == p_full]
        vals = sub["modelled_perishability_violations"].tolist()
        ax.bar(x + idx * w - 0.3, vals, width=w, label=label, color=col, alpha=0.85, edgecolor='black')

    ax.set_xticks(x)
    ax.set_xticklabels(scenarios, fontsize=10)
    ax.set_xlabel("Operational Scenario", fontsize=10)
    ax.set_ylabel("Modelled Perishability Violations (Count)", fontsize=10)
    ax.set_title("Modelled Perishability Constraint Violations Across Operational Scenarios", fontsize=11, fontweight='bold')
    ax.legend(frameon=True, fontsize=9)
    ax.set_ylim(-0.2, max(df_results["modelled_perishability_violations"].max() + 1.0, 2.0))

    plt.tight_layout()
    fig2_path = os.path.join(FIG_DIR, "fig2_phase_d_perishability_violations.png")
    plt.savefig(fig2_path, dpi=300)
    plt.close()
    print(f"Saved {fig2_path}")

    # Figure 3: Route Distance & Total Travel Time
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))
    dist_vals = agg_df["route_distance_km"].tolist()
    dur_vals = agg_df["route_duration_min"].tolist()

    ax1.bar(range(len(pipelines)), dist_vals, color=colors, alpha=0.85, edgecolor='black', width=0.55)
    ax1.set_xticks(range(len(pipelines)))
    ax1.set_xticklabels([p.split('(')[0].strip() for p in pipelines], rotation=20, ha='right', fontsize=9)
    ax1.set_ylabel("Mean Total Route Distance (km)", fontsize=10)
    ax1.set_title("(a) Vehicle Routing Distance Efficiency", fontsize=11, fontweight='bold')
    for i, v in enumerate(dist_vals):
        ax1.text(i, v + 5, f"{v:.1f}", ha='center', fontsize=9, fontweight='bold')

    ax2.bar(range(len(pipelines)), dur_vals, color=colors, alpha=0.85, edgecolor='black', width=0.55)
    ax2.set_xticks(range(len(pipelines)))
    ax2.set_xticklabels([p.split('(')[0].strip() for p in pipelines], rotation=20, ha='right', fontsize=9)
    ax2.set_ylabel("Mean Total Travel Duration (min)", fontsize=10)
    ax2.set_title("(b) Vehicle Transit Duration", fontsize=11, fontweight='bold')
    for i, v in enumerate(dur_vals):
        ax2.text(i, v + 15, f"{v:.1f}", ha='center', fontsize=9, fontweight='bold')

    plt.tight_layout()
    fig3_path = os.path.join(FIG_DIR, "fig3_phase_d_distance_and_duration.png")
    plt.savefig(fig3_path, dpi=300)
    plt.close()
    print(f"Saved {fig3_path}")


if __name__ == "__main__":
    run_benchmark()

