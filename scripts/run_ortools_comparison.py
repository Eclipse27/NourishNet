"""
Optional benchmark: PA-VRP vs Google OR-Tools (pickup-and-delivery with time windows)
on the same shipment requests (PAPS 2.0 allocations of Phase D scenarios 1-9).

OR-Tools model: one pickup node and one delivery node per shipment; pickup before
delivery on the same van; van capacity; each delivery must satisfy
arrival + 15 min service + 60 min buffer <= shelf life (the PA-VRP feasibility rule),
i.e. a hard time window; tour length <= the vehicle shift (480 min). Shipments may be
dropped with a penalty proportional to kg, so the solver maximises kg served first and
then minimises distance. Guided local search, fixed time limit per instance.

Note the models are not identical: OR-Tools enforces the shift during search (PA-VRP
only checks it afterwards by default), and OR-Tools optimises globally while PA-VRP is
a constructive heuristic. Output: results/v2/ortools/ortools_comparison.csv
Usage: python scripts/run_ortools_comparison.py [--time-limit 10]
"""

import argparse
import time

import pandas as pd

from v2_common import allocate, build_entities, out_dir, pavrp
from src.pipeline.orchestrator import DisruptedDistanceManager
from src.pipeline.prediction_service import Stage1PredictiveIntelligenceService
from src.pipeline.scenarios import get_scenario
from src.routing.distance_matrix import DistanceMatrixManager
from src.routing.interface import load_node_lookup
from src.routing.network import ChennaiRoadNetwork

SERVICE = 15
BUFFER = 60


def solve_ortools(scen, reqs, dm, time_limit: int):
    from ortools.constraint_solver import pywrapcp, routing_enums_pb2
    nodes = [scen.depot_node_id]
    for r in reqs:
        nodes += [r.donor_id, r.recipient_id]
    n = len(nodes)
    dist = [[int(round(dm.get_distance_km(a, b) * 1000)) for b in nodes] for a in nodes]
    dur = [[int(round(dm.get_duration_min(a, b))) for b in nodes] for a in nodes]
    vehicles = scen.vehicles
    mgr = pywrapcp.RoutingIndexManager(n, len(vehicles), 0)
    routing = pywrapcp.RoutingModel(mgr)
    dcb = routing.RegisterTransitCallback(lambda i, j: dist[mgr.IndexToNode(i)][mgr.IndexToNode(j)])
    routing.SetArcCostEvaluatorOfAllVehicles(dcb)

    def t(i, j):
        a, b = mgr.IndexToNode(i), mgr.IndexToNode(j)
        return dur[a][b] + (SERVICE if a != 0 else 0)
    tcb = routing.RegisterTransitCallback(t)
    horizon = int(max(v.max_shift_hours for v in vehicles) * 60)
    routing.AddDimension(tcb, horizon, horizon, True, "Time")
    time_dim = routing.GetDimensionOrDie("Time")
    for k, v in enumerate(vehicles):
        time_dim.CumulVar(routing.End(k)).SetMax(int(v.max_shift_hours * 60))
    demand = [0] + [x for r in reqs for x in (int(round(r.quantity_kg * 100)), -int(round(r.quantity_kg * 100)))]
    qcb = routing.RegisterUnaryTransitCallback(lambda i: demand[mgr.IndexToNode(i)])
    routing.AddDimensionWithVehicleCapacity(qcb, 0, [int(v.capacity_kg * 100) for v in vehicles], True, "Load")
    for k, r in enumerate(reqs):
        p, d = mgr.NodeToIndex(1 + 2 * k), mgr.NodeToIndex(2 + 2 * k)
        routing.AddPickupAndDelivery(p, d)
        routing.solver().Add(routing.VehicleVar(p) == routing.VehicleVar(d))
        routing.solver().Add(time_dim.CumulVar(p) <= time_dim.CumulVar(d))
        latest = int(r.remaining_shelf_life_hours * 60 - SERVICE - BUFFER)
        if latest < 0:
            latest = 0
        time_dim.CumulVar(d).SetMax(max(0, latest))
        pen = int(r.quantity_kg * 1_000_000)
        routing.AddDisjunction([p], pen)
        routing.AddDisjunction([d], pen)
    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
    params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    params.time_limit.seconds = time_limit
    t0 = time.perf_counter()
    sol = routing.SolveWithParameters(params)
    rt = time.perf_counter() - t0
    if sol is None:
        return {"ortools_status": "NO_SOLUTION", "ortools_runtime_sec": round(rt, 3)}
    served_kg, km, used, max_tour, min_spare = 0.0, 0.0, 0, 0, None
    float_min_spare, float_violations, float_safe_kg = None, 0, 0.0
    for k in range(len(vehicles)):
        idx = routing.Start(k)
        if routing.IsEnd(sol.Value(routing.NextVar(idx))):
            continue
        used += 1
        # Replay the sequence with the unrounded OSRM durations (PA-VRP's clock).
        seq, j = [], idx
        while True:
            seq.append(mgr.IndexToNode(j))
            if routing.IsEnd(j):
                break
            j = sol.Value(routing.NextVar(j))
        tf = 0.0
        for a, b in zip(seq, seq[1:]):
            tf += dm.get_duration_min(nodes[a], nodes[b]) + (SERVICE if a != 0 else 0)
            if b > 0 and b % 2 == 0:
                r = reqs[b // 2 - 1]
                sp = r.remaining_shelf_life_hours * 60 - (tf + SERVICE) - BUFFER
                float_min_spare = sp if float_min_spare is None else min(float_min_spare, sp)
                if sp < 0:
                    float_violations += 1
                else:
                    float_safe_kg += r.quantity_kg
        while not routing.IsEnd(idx):
            nxt = sol.Value(routing.NextVar(idx))
            km += dist[mgr.IndexToNode(idx)][mgr.IndexToNode(nxt)] / 1000
            node = mgr.IndexToNode(nxt)
            if node > 0 and node % 2 == 0:
                r = reqs[node // 2 - 1]
                served_kg += r.quantity_kg
                arr = sol.Value(time_dim.CumulVar(nxt))
                spare = r.remaining_shelf_life_hours * 60 - (arr + SERVICE) - BUFFER
                min_spare = spare if min_spare is None else min(min_spare, spare)
            idx = nxt
        max_tour = max(max_tour, sol.Value(time_dim.CumulVar(routing.End(k))))
    return {"ortools_status": "OK", "ortools_runtime_sec": round(rt, 3), "ortools_served_kg": round(served_kg, 2),
            "ortools_distance_km": round(km, 2), "ortools_vehicles_used": used, "ortools_max_tour_min": max_tour,
            "ortools_min_spare_after_buffer_min": None if min_spare is None else round(min_spare, 1),
            "ortools_float_replay_min_spare_min": None if float_min_spare is None else round(float_min_spare, 2),
            "ortools_float_replay_violations": float_violations,
            "ortools_float_replay_safe_kg": round(float_safe_kg, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--time-limit", type=int, default=10)
    args = ap.parse_args()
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
        donations, ngos = build_entities(ps, scen)
        alloc = allocate("PAPS", scen.scenario_id, donations, ngos, dm)
        t0 = time.perf_counter()
        reqs, plan = pavrp(scen, alloc, dm, lookup)
        pa_rt = time.perf_counter() - t0
        safe = [r for r in plan.served_requests if (r.remaining_margin_min or -1) >= 0]
        row = {"scenario_id": scen.scenario_id, "shipments": len(reqs), "allocated_kg": round(sum(r.quantity_kg for r in reqs), 2),
               "pavrp_served_kg": round(sum(r.quantity_kg for r in safe), 2), "pavrp_distance_km": round(plan.total_distance_km, 2),
               "pavrp_vehicles_used": plan.total_vehicles_used,
               "pavrp_max_tour_min": round(max([r.total_duration_min for r in plan.routes], default=0), 1),
               "pavrp_runtime_sec": round(pa_rt, 3), "ortools_time_limit_sec": args.time_limit}
        row.update(solve_ortools(scen, reqs, dm, args.time_limit))
        rows.append(row)
        print(row, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(f"{out_dir('ortools')}/ortools_comparison.csv", index=False)
    print(df[["scenario_id", "shipments", "pavrp_served_kg", "ortools_served_kg", "pavrp_distance_km", "ortools_distance_km"]].to_string(index=False))
    print("totals: PA-VRP", round(df.pavrp_served_kg.sum(), 2), "kg; OR-Tools", round(df.ortools_served_kg.sum(), 2),
          "kg; OR-Tools safe under float replay", round(df.ortools_float_replay_safe_kg.sum(), 2), "kg;",
          "float-replay violations", int(df.ortools_float_replay_violations.sum()))


if __name__ == "__main__":
    main()
