"""
NourishNet Phase D: Benchmark Comparability Audit Script.

Computes:
1. Shipment-level safe delivered kg vs Expired delivered kg vs Unserved kg.
2. Counts of safe, expired, and unserved shipments.
3. Plan-level safe delivery vs Shipment-level safe delivery.
4. Modelled eight-hour shift constraint compliance per vehicle and per scenario.
5. Feasibility status: route feasibility (shift, capacity, precedence) vs perishability compliance.
6. Consistent denominators across all metrics.
"""

import os
import sys
import json
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.pipeline.orchestrator import NourishNetIntegratedPipeline
from src.pipeline.scenarios import get_scenario
from src.pipeline.baselines import BaselinePipelineRunner


def run_comparability_audit():
    pipe = NourishNetIntegratedPipeline()
    base_runner = BaselinePipelineRunner()

    all_records = []

    for s_idx in range(1, 10):
        scen = get_scenario(s_idx)
        print(f"Auditing Scenario {s_idx} ({scen.scenario_id})...")

        # 1. Proposed Pipeline
        prop_res = pipe.run(scen)
        m_prop = prop_res.integrated_metrics
        all_records.append({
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
            "total_delivered_kg": m_prop["total_delivered_kg"],
            "shipment_safe_delivered_kg": m_prop.get("shipment_safe_delivered_kg", m_prop["safe_delivered_kg"]),
            "expired_delivered_kg": m_prop.get("expired_delivered_kg", 0.0),
            "unserved_allocated_kg": m_prop.get("unserved_allocated_kg", m_prop["unserved_supply_kg"]),
            "plan_level_safe_delivered_kg": m_prop.get("plan_level_safe_delivered_kg", m_prop["safe_delivered_kg"]),
            "safe_shipments_count": m_prop.get("safe_shipments_count", 0),
            "expired_shipments_count": m_prop.get("expired_shipments_count", 0),
            "unserved_shipments_count": m_prop.get("unserved_shipments_count", 0),
            "total_shipments_count": m_prop.get("total_shipments_count", 0),
            "all_tours_shift_compliant": m_prop.get("all_tours_shift_compliant", True),
            "shift_violations_count": m_prop.get("shift_violations_count", 0),
            "route_feasible": m_prop.get("route_feasible", True),
            "perishability_compliant": m_prop.get("perishability_compliant", True),
            "plan_compliant": m_prop.get("plan_compliant", True),
            "route_distance_km": m_prop["total_route_distance_km"],
            "route_duration_min": m_prop["total_route_duration_min"],
            "max_vehicle_tour_min": m_prop["max_individual_vehicle_duration_min"],
            "max_vehicle_tour_hours": round(m_prop["max_individual_vehicle_duration_min"] / 60.0, 2),
            "modelled_perishability_violations": m_prop["modelled_perishability_violations"],
            "capacity_violations": m_prop["capacity_violations"],
            "precedence_violations": m_prop["precedence_violations"]
        })

        # 2. Baseline 1: FCFS + Nearest Neighbour
        b1 = base_runner.run_baseline(scen, "FCFS", "Nearest_Neighbour")
        all_records.append({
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
            "total_delivered_kg": b1["total_delivered_kg"],
            "shipment_safe_delivered_kg": b1.get("shipment_safe_delivered_kg", b1["safe_delivered_kg"]),
            "expired_delivered_kg": b1.get("expired_delivered_kg", 0.0),
            "unserved_allocated_kg": b1.get("unserved_allocated_kg", b1["unserved_supply_kg"]),
            "plan_level_safe_delivered_kg": b1.get("plan_level_safe_delivered_kg", b1["safe_delivered_kg"]),
            "safe_shipments_count": b1.get("safe_shipments_count", 0),
            "expired_shipments_count": b1.get("expired_shipments_count", 0),
            "unserved_shipments_count": b1.get("unserved_shipments_count", 0),
            "total_shipments_count": b1.get("total_shipments_count", 0),
            "all_tours_shift_compliant": b1.get("all_tours_shift_compliant", True),
            "shift_violations_count": b1.get("shift_violations_count", 0),
            "route_feasible": b1.get("route_feasible", True),
            "perishability_compliant": b1.get("perishability_compliant", True),
            "plan_compliant": b1.get("plan_compliant", True),
            "route_distance_km": b1["total_route_distance_km"],
            "route_duration_min": b1["total_route_duration_min"],
            "max_vehicle_tour_min": b1["max_individual_vehicle_duration_min"],
            "max_vehicle_tour_hours": round(b1["max_individual_vehicle_duration_min"] / 60.0, 2),
            "modelled_perishability_violations": b1["modelled_perishability_violations"],
            "capacity_violations": b1["capacity_violations"],
            "precedence_violations": b1["precedence_violations"]
        })

        # 3. Baseline 2: HPF + Clarke-Wright
        b2 = base_runner.run_baseline(scen, "HPF", "Clarke_Wright")
        all_records.append({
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
            "total_delivered_kg": b2["total_delivered_kg"],
            "shipment_safe_delivered_kg": b2.get("shipment_safe_delivered_kg", b2["safe_delivered_kg"]),
            "expired_delivered_kg": b2.get("expired_delivered_kg", 0.0),
            "unserved_allocated_kg": b2.get("unserved_allocated_kg", b2["unserved_supply_kg"]),
            "plan_level_safe_delivered_kg": b2.get("plan_level_safe_delivered_kg", b2["safe_delivered_kg"]),
            "safe_shipments_count": b2.get("safe_shipments_count", 0),
            "expired_shipments_count": b2.get("expired_shipments_count", 0),
            "unserved_shipments_count": b2.get("unserved_shipments_count", 0),
            "total_shipments_count": b2.get("total_shipments_count", 0),
            "all_tours_shift_compliant": b2.get("all_tours_shift_compliant", True),
            "shift_violations_count": b2.get("shift_violations_count", 0),
            "route_feasible": b2.get("route_feasible", True),
            "perishability_compliant": b2.get("perishability_compliant", True),
            "plan_compliant": b2.get("plan_compliant", True),
            "route_distance_km": b2["total_route_distance_km"],
            "route_duration_min": b2["total_route_duration_min"],
            "max_vehicle_tour_min": b2["max_individual_vehicle_duration_min"],
            "max_vehicle_tour_hours": round(b2["max_individual_vehicle_duration_min"] / 60.0, 2),
            "modelled_perishability_violations": b2["modelled_perishability_violations"],
            "capacity_violations": b2["capacity_violations"],
            "precedence_violations": b2["precedence_violations"]
        })

        # 4. Baseline 3: Proportional + Nearest Neighbour
        b3 = base_runner.run_baseline(scen, "PROPORTIONAL", "Nearest_Neighbour")
        all_records.append({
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
            "total_delivered_kg": b3["total_delivered_kg"],
            "shipment_safe_delivered_kg": b3.get("shipment_safe_delivered_kg", b3["safe_delivered_kg"]),
            "expired_delivered_kg": b3.get("expired_delivered_kg", 0.0),
            "unserved_allocated_kg": b3.get("unserved_allocated_kg", b3["unserved_supply_kg"]),
            "plan_level_safe_delivered_kg": b3.get("plan_level_safe_delivered_kg", b3["safe_delivered_kg"]),
            "safe_shipments_count": b3.get("safe_shipments_count", 0),
            "expired_shipments_count": b3.get("expired_shipments_count", 0),
            "unserved_shipments_count": b3.get("unserved_shipments_count", 0),
            "total_shipments_count": b3.get("total_shipments_count", 0),
            "all_tours_shift_compliant": b3.get("all_tours_shift_compliant", True),
            "shift_violations_count": b3.get("shift_violations_count", 0),
            "route_feasible": b3.get("route_feasible", True),
            "perishability_compliant": b3.get("perishability_compliant", True),
            "plan_compliant": b3.get("plan_compliant", True),
            "route_distance_km": b3["total_route_distance_km"],
            "route_duration_min": b3["total_route_duration_min"],
            "max_vehicle_tour_min": b3["max_individual_vehicle_duration_min"],
            "max_vehicle_tour_hours": round(b3["max_individual_vehicle_duration_min"] / 60.0, 2),
            "modelled_perishability_violations": b3["modelled_perishability_violations"],
            "capacity_violations": b3["capacity_violations"],
            "precedence_violations": b3["precedence_violations"]
        })

    df = pd.DataFrame(all_records)
    out_csv = "results/phase_d/csv/phase_d_comparability_matrix.csv"
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    df.to_csv(out_csv, index=False)
    print(f"\nSaved comparability matrix to {out_csv}")

    # Summary table
    summary = df.groupby("pipeline").agg({
        "total_shipments_count": "sum",
        "safe_shipments_count": "sum",
        "expired_shipments_count": "sum",
        "unserved_shipments_count": "sum",
        "allocated_kg": "sum",
        "shipment_safe_delivered_kg": "sum",
        "expired_delivered_kg": "sum",
        "unserved_allocated_kg": "sum",
        "plan_level_safe_delivered_kg": "sum",
        "jains_fairness_index": "mean",
        "gini_coefficient": "mean",
        "allocation_efficiency_pct": "mean",
        "route_distance_km": "mean",
        "route_duration_min": "mean",
        "max_vehicle_tour_hours": "max",
        "shift_violations_count": "sum",
        "modelled_perishability_violations": "sum"
    }).reset_index()

    print("\n" + "=" * 90)
    print("PHASE D BENCHMARK COMPARABILITY SUMMARY (CUMULATIVE ACROSS SCENARIOS 1-9)")
    print("=" * 90)
    print(summary.to_string(index=False))

    summary_csv = "results/phase_d/csv/phase_d_comparability_summary.csv"
    summary.to_csv(summary_csv, index=False)
    print(f"\nSaved comparability summary to {summary_csv}")


if __name__ == "__main__":
    run_comparability_audit()
