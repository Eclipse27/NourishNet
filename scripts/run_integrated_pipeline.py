"""
NourishNet Phase D: Command-Line Interface for Integrated Pipeline Execution.

Usage:
    python scripts/run_integrated_pipeline.py --scenario 1
    python scripts/run_integrated_pipeline.py --all-scenarios
    python scripts/run_integrated_pipeline.py --custom-json path/to/scenario.json
"""

import os
import sys
import argparse
import json
import time

# Ensure project root in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.pipeline.orchestrator import NourishNetIntegratedPipeline
from src.pipeline.scenarios import get_scenario
from src.pipeline.contracts import SchemaValidationError


def format_summary_table(metrics: dict) -> str:
    lines = [
        "+" + "-" * 42 + "+" + "-" * 22 + "+",
        f"| {'METRIC':<40} | {'VALUE':<20} |",
        "+" + "-" * 42 + "+" + "-" * 22 + "+",
        f"| {'Total Donated Food Supply (kg)':<40} | {metrics['total_supply_kg']:>18.1f} kg |",
        f"| {'Total Recipient NGO Demand (kg)':<40} | {metrics['total_demand_kg']:>18.1f} kg |",
        f"| {'Stage 2 Allocated Quantity (kg)':<40} | {metrics['total_allocated_kg']:>18.1f} kg |",
        f"| {'Stage 2 Allocation Efficiency (%)':<40} | {metrics['allocation_efficiency_pct']:>19.1f}% |",
        f"| {'Stage 2 Jain Fairness Index':<40} | {metrics['jains_fairness_index']:>20.4f} |",
        f"| {'Stage 2 Gini Coefficient':<40} | {metrics['gini_coefficient']:>20.4f} |",
        f"| {'Stage 3 Delivered Quantity (kg)':<40} | {metrics['total_delivered_kg']:>18.1f} kg |",
        f"| {'Stage 3 Safe Delivery (kg)':<40} | {metrics['safe_delivered_kg']:>18.1f} kg |",
        f"| {'Unserved Food Supply (kg)':<40} | {metrics['unserved_supply_kg']:>18.1f} kg |",
        f"| {'End-to-End Fulfillment Rate (%)':<40} | {metrics['end_to_end_fulfillment_rate_pct']:>19.1f}% |",
        f"| {'Routing Completion Rate (%)':<40} | {metrics['routing_completion_rate_pct']:>19.1f}% |",
        f"| {'Total Route Road Distance (km)':<40} | {metrics['total_route_distance_km']:>18.2f} km |",
        f"| {'Total Route Travel Duration (min)':<40} | {metrics['total_route_duration_min']:>17.1f} min |",
        f"| {'Max Individual Vehicle Tour (min)':<40} | {metrics['max_individual_vehicle_duration_min']:>17.1f} min |",
        f"| {'Average Vehicle Capacity Util (%)':<40} | {metrics['average_vehicle_utilization_pct']:>19.1f}% |",
        f"| {'Vehicles Deployed Count':<40} | {metrics['total_vehicles_deployed']:>20d} |",
        f"| {'Modelled Perishability Violations':<40} | {metrics['modelled_perishability_violations']:>20d} |",
        f"| {'Vehicle Capacity Violations':<40} | {metrics['capacity_violations']:>20d} |",
        f"| {'Precedence Order Violations':<40} | {metrics['precedence_violations']:>20d} |",
        f"| {'Total Pipeline Runtime (sec)':<40} | {metrics['execution_time_seconds']:>18.3f} s  |",
        "+" + "-" * 42 + "+" + "-" * 22 + "+"
    ]
    return "\n".join(lines)


def run_single_scenario(scenario_num: int, pipeline: NourishNetIntegratedPipeline, output_dir: str = "results/phase_d/reports"):
    print("\n" + "=" * 70)
    print(f"EXECUTING OPERATIONAL SCENARIO {scenario_num}")
    print("=" * 70)

    try:
        scenario = get_scenario(scenario_num)
    except Exception as e:
        print(f"Error loading scenario {scenario_num}: {e}")
        return

    print(f"Scenario ID:   {scenario.scenario_id}")
    print(f"Description:   {scenario.description}")
    print(f"Donors: {len(scenario.donors)} | NGOs: {len(scenario.ngos)} | Vehicles: {len(scenario.vehicles)}")

    try:
        result = pipeline.run(scenario)
        print(f"\nExecution Status: {result.status}")
        print("\nINVARIANT INTEGRITY CHECKS:")
        for inv_name, passed in result.invariants_verified.items():
            mark = "PASSED" if passed else "FAILED"
            print(f"  - {inv_name:<42} : {mark}")

        print("\nINTEGRATED PIPELINE METRICS:")
        print(format_summary_table(result.integrated_metrics))

        if result.warnings:
            print("\nWARNINGS & NOTICES:")
            for w in result.warnings:
                print(f"  * {w}")

        # Save Report
        os.makedirs(output_dir, exist_ok=True)
        report_path = os.path.join(output_dir, f"{scenario.scenario_id}_report.json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(result.to_dict(), f, indent=2)
        print(f"\nSaved structured JSON report to: {report_path}")

    except SchemaValidationError as e:
        print(f"\n[EXPECTED VALIDATION CATCH] Scenario failed schema validation as intended: {e}")
    except Exception as e:
        print(f"\nPipeline Execution Error: {e}")
        import traceback
        traceback.print_exc()


def main():
    parser = argparse.ArgumentParser(description="NourishNet Phase D Integrated Pipeline Runner")
    parser.add_argument("--scenario", type=int, choices=range(1, 11), help="Run a specific scenario (1-10)")
    parser.add_argument("--all-scenarios", action="store_true", help="Run all 10 scenarios sequentially")
    parser.add_argument("--out-dir", type=str, default="results/phase_d/reports", help="Directory to save JSON reports")

    args = parser.parse_args()
    pipeline = NourishNetIntegratedPipeline()

    if args.scenario:
        run_single_scenario(args.scenario, pipeline, args.out_dir)
    elif args.all_scenarios:
        for s_idx in range(1, 11):
            run_single_scenario(s_idx, pipeline, args.out_dir)
    else:
        # Default run Scenario 1
        run_single_scenario(1, pipeline, args.out_dir)


if __name__ == "__main__":
    main()

