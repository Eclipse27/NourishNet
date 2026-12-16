"""
Allocator x router decomposition: each allocator (PAPS 2.0, FCFS, HPF, Proportional)
paired with the same PA-VRP router on Phase D scenarios 1-9.

Question answered: how much of the safety result comes from the router, and how
much from the allocator? Writes (new files only):
    results/v2/allocator_router/allocator_router_matrix.csv   (36 rows)
    results/v2/allocator_router/allocator_router_summary.csv  (4 rows)
"""

import pandas as pd

from v2_common import allocate, build_entities, out_dir, pavrp, plan_metrics
from src.pipeline.prediction_service import Stage1PredictiveIntelligenceService
from src.pipeline.scenarios import get_scenario
from src.routing.distance_matrix import DistanceMatrixManager
from src.routing.interface import load_node_lookup
from src.routing.network import ChennaiRoadNetwork
from src.pipeline.orchestrator import DisruptedDistanceManager

ALLOCATORS = [("PAPS", "PAPS 2.0"), ("FCFS", "FCFS"), ("HPF", "Priority-first (HPF)"), ("PROP", "Proportional")]


def main():
    ps = Stage1PredictiveIntelligenceService()
    base_dm = DistanceMatrixManager()
    lookup = load_node_lookup()
    rows = []
    for sid in range(1, 10):
        scen = get_scenario(sid)
        dm = base_dm
        if scen.road_disruption_pair:
            net = ChennaiRoadNetwork()
            net.apply_disruption([scen.road_disruption_pair])
            dm = DisruptedDistanceManager(net)
        for key, label in ALLOCATORS:
            donations, ngos = build_entities(ps, scen)
            alloc = allocate(key, scen.scenario_id, donations, ngos, dm)
            _, plan = pavrp(scen, alloc, dm, lookup)
            rows.append({"scenario_id": scen.scenario_id, "allocator": label, "router": "PA-VRP", **plan_metrics(alloc, plan)})
        print(f"S{sid} done")
    df = pd.DataFrame(rows)
    d = out_dir("allocator_router")
    df.to_csv(f"{d}/allocator_router_matrix.csv", index=False)
    summ = df.groupby("allocator", sort=False).agg(
        allocated_kg=("allocated_kg", "sum"),
        shipment_safe_delivered_kg=("shipment_safe_delivered_kg", "sum"),
        expired_delivered_kg=("expired_delivered_kg", "sum"),
        unserved_allocated_kg=("unserved_allocated_kg", "sum"),
        jains_fairness_mean=("jains_fairness_index", "mean"),
        max_vehicle_tour_min=("max_vehicle_tour_min", "max"),
        shift_violations_count=("shift_violations_count", "sum"),
    ).reset_index().round(4)
    summ.to_csv(f"{d}/allocator_router_summary.csv", index=False)
    print(summ.to_string(index=False))
    # sanity: PAPS row must reproduce the audited proposed pipeline
    audited = pd.read_csv("results/phase_d/csv/phase_d_summary_metrics.csv")
    ref = audited[audited.pipeline.str.startswith("Proposed")].iloc[0]
    got = summ[summ.allocator == "PAPS 2.0"].iloc[0]
    assert abs(got.shipment_safe_delivered_kg - ref.shipment_safe_delivered_kg) < 0.05, (got, ref)
    print("PAPS 2.0 + PA-VRP reproduces audited safe kg:", ref.shipment_safe_delivered_kg)


if __name__ == "__main__":
    main()
