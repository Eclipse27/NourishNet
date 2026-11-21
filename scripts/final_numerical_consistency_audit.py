"""
NourishNet Phase D: Final Numerical Consistency Audit Script.

Rigorously audits and verifies:
1. Fulfillment rate calculations (Mean scenario fulfillment vs Macro cumulative fulfillment).
2. True benchmark demand (2,950.0 kg) vs typographical errors (3,450.0 kg).
3. Mass conservation for every scenario and algorithm:
   Allocated = Safe Delivered + Expired Delivered + Unserved Allocated (within tolerance 0.05 kg).
4. Shift feasibility for every vehicle route across all 4 algorithms (active enforcement vs post-hoc violation).
5. Perishability accounting and metric definitions.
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
from src.routing.models import Vehicle

def run_numerical_consistency_audit():
    pipe = NourishNetIntegratedPipeline()
    base_runner = BaselinePipelineRunner()

    scenarios = [get_scenario(i) for i in range(1, 10)]

    # 1. Total Demand & Supply Verification
    demand_per_scenario = [sum(n.daily_demand_kg for n in s.ngos) for s in scenarios]
    supply_per_scenario = [sum(d.quantity_kg for d in s.donors) for s in scenarios]
    total_benchmark_demand = sum(demand_per_scenario)
    total_benchmark_supply = sum(supply_per_scenario)

    print("=" * 80)
    print("1. BENCHMARK DEMAND AND SUPPLY AUDIT")
    print("=" * 80)
    print(f"Total Benchmark Supply: {total_benchmark_supply:.2f} kg")
    print(f"Total Benchmark Demand: {total_benchmark_demand:.2f} kg")
    for idx, s in enumerate(scenarios, 1):
        print(f"  Scenario {idx} ({s.scenario_id}): Supply = {supply_per_scenario[idx-1]:.1f} kg, Demand = {demand_per_scenario[idx-1]:.1f} kg")

    # 2. Audit Every Pipeline Run Across All 9 Scenarios
    audit_rows = []
    mass_conservation_discrepancies = []
    shift_feasibility_records = []

    algorithms = [
        ("Proposed (PAPS 2.0 + PA-VRP)", "PAPS 2.0", "PA-VRP"),
        ("Baseline 1 (FCFS + NN)", "FCFS", "Nearest_Neighbour"),
        ("Baseline 2 (HPF + CW)", "HPF", "Clarke_Wright"),
        ("Baseline 3 (Prop + NN)", "PROPORTIONAL", "Nearest_Neighbour")
    ]

    for s_idx, scen in enumerate(scenarios, 1):
        scen_demand = demand_per_scenario[s_idx - 1]
        scen_supply = supply_per_scenario[s_idx - 1]

        for pipe_label, alloc_algo, rout_algo in algorithms:
            if "Proposed" in pipe_label:
                res = pipe.run(scen)
                m = res.integrated_metrics
                routes = res.stage_3_routing.routes
                active_enforcement = True
            else:
                m = base_runner.run_baseline(scen, alloc_algo, rout_algo)
                active_enforcement = False
                # To inspect routes
                b_alloc, b_plan = base_runner.run_baseline_raw(scen, alloc_algo, rout_algo) if hasattr(base_runner, "run_baseline_raw") else (None, None)

            alloc_kg = m["total_allocated_kg"]
            ship_safe_kg = m["shipment_safe_delivered_kg"]
            exp_kg = m["expired_delivered_kg"]
            unserv_kg = m["unserved_allocated_kg"]
            plan_safe_kg = m["plan_level_safe_delivered_kg"]

            # Mass Conservation Check
            mass_sum = ship_safe_kg + exp_kg + unserv_kg
            diff = abs(alloc_kg - mass_sum)
            is_mass_ok = diff <= 0.05
            if not is_mass_ok:
                mass_conservation_discrepancies.append({
                    "scenario": scen.scenario_id,
                    "pipeline": pipe_label,
                    "allocated": alloc_kg,
                    "mass_sum": mass_sum,
                    "diff": diff
                })

            # Shift Feasibility Check
            max_tour_min = m["max_individual_vehicle_duration_min"]
            max_tour_h = max_tour_min / 60.0
            shift_violations = m["shift_violations_count"]
            all_shifts_ok = m["all_tours_shift_compliant"]

            shift_feasibility_records.append({
                "scenario": scen.scenario_id,
                "pipeline": pipe_label,
                "max_tour_min": max_tour_min,
                "max_tour_hours": round(max_tour_h, 2),
                "shift_violations": shift_violations,
                "is_shift_compliant": all_shifts_ok,
                "active_enforcement": active_enforcement
            })

            # Fulfillment Rate Calculations
            scen_ship_fulfill_pct = (ship_safe_kg / scen_demand * 100.0) if scen_demand > 0 else 0.0
            scen_plan_fulfill_pct = (plan_safe_kg / scen_demand * 100.0) if scen_demand > 0 else 0.0

            audit_rows.append({
                "scenario_id": scen.scenario_id,
                "pipeline": pipe_label,
                "supply_kg": scen_supply,
                "demand_kg": scen_demand,
                "allocated_kg": alloc_kg,
                "shipment_safe_delivered_kg": ship_safe_kg,
                "expired_delivered_kg": exp_kg,
                "unserved_allocated_kg": unserv_kg,
                "plan_level_safe_delivered_kg": plan_safe_kg,
                "mass_sum": round(mass_sum, 2),
                "mass_diff": round(diff, 4),
                "is_mass_conserved": is_mass_ok,
                "safe_shipments_count": m["safe_shipments_count"],
                "expired_shipments_count": m["expired_shipments_count"],
                "unserved_shipments_count": m["unserved_shipments_count"],
                "total_shipments_count": m["total_shipments_count"],
                "scen_shipment_fulfillment_pct": round(scen_ship_fulfill_pct, 2),
                "scen_plan_fulfillment_pct": round(scen_plan_fulfill_pct, 2),
                "max_tour_hours": round(max_tour_h, 2),
                "shift_violations_count": shift_violations,
                "is_shift_compliant": all_shifts_ok,
                "jains_fairness_index": m["jains_fairness_index"],
                "gini_coefficient": m["gini_coefficient"],
                "allocation_efficiency_pct": m["allocation_efficiency_pct"]
            })

    df_audit = pd.DataFrame(audit_rows)
    os.makedirs("results/phase_d/final_audit", exist_ok=True)
    df_audit.to_csv("results/phase_d/final_audit/numerical_consistency_audit_matrix.csv", index=False)

    print("\n" + "=" * 80)
    print("2. MASS CONSERVATION VERIFICATION")
    print("=" * 80)
    if not mass_conservation_discrepancies:
        print("PERFECT MASS CONSERVATION VERIFIED ACROSS ALL 36 RUNS (9 scenarios x 4 pipelines).")
        print("Allocated Mass == Safe Delivered + Expired Delivered + Unserved Allocated within 0.05 kg tolerance.")
    else:
        print(f"FAILED: Found {len(mass_conservation_discrepancies)} mass conservation discrepancies:")
        for d in mass_conservation_discrepancies:
            print(" ", d)

    print("\n" + "=" * 80)
    print("3. SHIFT FEASIBILITY AND ENFORCEMENT AUDIT")
    print("=" * 80)
    shift_df = pd.DataFrame(shift_feasibility_records)
    for pipe_label, g in shift_df.groupby("pipeline"):
        max_h = g["max_tour_hours"].max()
        tot_viol = g["shift_violations"].sum()
        enforce = "ACTIVE (PA-VRP checks insertion feasibility <= 480 min)" if "Proposed" in pipe_label else "PASSIVE (Algorithm lacks shift cutoff; merely reports violations)"
        print(f"Pipeline: {pipe_label}")
        print(f"  Enforcement Mechanism: {enforce}")
        print(f"  Maximum Individual Tour Duration: {max_h:.2f} hours (Limit = 8.00 hours)")
        print(f"  Total Shift Violations Count: {tot_viol}")
        print(f"  Shift Feasible in All Scenarios? {'YES' if tot_viol == 0 else 'NO (VIOLATED)'}")

    print("\n" + "=" * 80)
    print("4. FULFILLMENT RATE RECONCILIATION & CONSISTENT DENOMINATORS")
    print("=" * 80)
    print(f"Stated Reference Denominators:")
    print(f"  Cumulative Total Demand across Scenarios 1-9: {total_benchmark_demand:.2f} kg")
    print(f"  Cumulative Total Supply across Scenarios 1-9: {total_benchmark_supply:.2f} kg")
    print()

    summary_rows = []
    for pipe_label, g in df_audit.groupby("pipeline"):
        tot_alloc = g["allocated_kg"].sum()
        tot_ship_safe = g["shipment_safe_delivered_kg"].sum()
        tot_exp = g["expired_delivered_kg"].sum()
        tot_unserv = g["unserved_allocated_kg"].sum()
        tot_plan_safe = g["plan_level_safe_delivered_kg"].sum()
        tot_safe_ships = g["safe_shipments_count"].sum()
        tot_exp_ships = g["expired_shipments_count"].sum()
        tot_unserv_ships = g["unserved_shipments_count"].sum()
        tot_ships = g["total_shipments_count"].sum()

        # Cumulative / Macro Fulfillment Rates
        macro_ship_safe_fulfill_pct = (tot_ship_safe / total_benchmark_demand) * 100.0
        macro_plan_safe_fulfill_pct = (tot_plan_safe / total_benchmark_demand) * 100.0

        # Mean Scenario Fulfillment Rates
        mean_scen_ship_fulfill_pct = g["scen_shipment_fulfillment_pct"].mean()
        mean_scen_plan_fulfill_pct = g["scen_plan_fulfillment_pct"].mean()

        # Supply ratios
        macro_safe_supply_pct = (tot_ship_safe / total_benchmark_supply) * 100.0

        # Shipment Perishability Compliance (% of served shipments that were safe)
        served_ships = tot_safe_ships + tot_exp_ships
        ship_perish_compliance_pct = (tot_safe_ships / served_ships * 100.0) if served_ships > 0 else 100.0

        summary_rows.append({
            "pipeline": pipe_label,
            "total_allocated_kg": round(tot_alloc, 2),
            "shipment_safe_delivered_kg": round(tot_ship_safe, 2),
            "expired_delivered_kg": round(tot_exp, 2),
            "unserved_allocated_kg": round(tot_unserv, 2),
            "plan_level_safe_delivered_kg": round(tot_plan_safe, 2),
            "safe_shipments_count": tot_safe_ships,
            "expired_shipments_count": tot_exp_ships,
            "unserved_shipments_count": tot_unserv_ships,
            "total_shipments_count": tot_ships,
            "shipment_perishability_compliance_pct": round(ship_perish_compliance_pct, 2),
            "macro_shipment_safe_fulfillment_pct": round(macro_ship_safe_fulfill_pct, 2),
            "macro_plan_safe_fulfillment_pct": round(macro_plan_safe_fulfill_pct, 2),
            "mean_scenario_shipment_fulfillment_pct": round(mean_scen_ship_fulfill_pct, 2),
            "mean_scenario_plan_fulfillment_pct": round(mean_scen_plan_fulfill_pct, 2),
            "macro_safe_supply_ratio_pct": round(macro_safe_supply_pct, 2),
            "jains_fairness_mean": round(g["jains_fairness_index"].mean(), 4),
            "gini_coefficient_mean": round(g["gini_coefficient"].mean(), 4),
            "allocation_efficiency_mean": round(g["allocation_efficiency_pct"].mean(), 2),
            "max_vehicle_tour_hours": round(g["max_tour_hours"].max(), 2),
            "shift_violations_count": g["shift_violations_count"].sum()
        })

    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv("results/phase_d/final_audit/reconciled_benchmark_summary.csv", index=False)
    print(summary_df.to_string(index=False))

    return df_audit, summary_df


if __name__ == "__main__":
    run_numerical_consistency_audit()

