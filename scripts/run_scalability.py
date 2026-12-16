"""
Runtime scalability: PAPS 2.0 allocation and PA-VRP routing on synthetic networks of
17, 50, 100 and 250 sites (half donors, half NGOs, plus one depot) placed uniformly in
the GST Road corridor bounding box. Distances are haversine x 1.166 (the median OSRM
circuity used by src/routing/distance_matrix.py), times at 25 km/h. Cooked meals with
shelf life U(3, 8) h; donors 20-80 kg; NGO demand balanced to supply; vans of 250 kg,
one per 8 sites. Runtime is driven by the number of shipments PAPS creates, so the
CSV also records supply, allocated kg and lots left unallocated. Each (size, repeat) runs in a child process with a time limit; runs
that exceed it are recorded as timeouts, not dropped.

Output: results/v2/scalability/scalability_runtime.csv
Usage:  python scripts/run_scalability.py [--sizes 17 50 100 250] [--repeats 3] [--timeout 300]
"""

import argparse
import math
import multiprocessing as mp
import random
import time

import pandas as pd

from v2_common import out_dir

LAT0, LAT1, LON0, LON1 = 12.70, 13.00, 79.98, 80.20


def hav(a, b):
    r = 6371.0
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    x = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(x))


def instance(n_sites: int, seed: int):
    from src.allocation.models import NGO, DietaryType, Donation, FoodCategory
    from src.routing.models import Vehicle
    rng = random.Random(seed)
    n_d = (n_sites - 1) // 2
    n_n = n_sites - 1 - n_d
    pts = {"DEPOT_01": (12.8230, 80.0442)}
    donations, ngos = [], []
    for i in range(n_d):
        nid = f"SD_{i:03d}"
        pts[nid] = (rng.uniform(LAT0, LAT1), rng.uniform(LON0, LON1))
        donations.append(Donation(f"DON_{nid}", nid, nid, *pts[nid], FoodCategory.COOKED_MEALS, DietaryType.ANY,
                                  round(rng.uniform(20, 80), 1), round(rng.uniform(3, 8), 2)))
    supply = sum(d.quantity_kg for d in donations)
    for i in range(n_n):
        nid = f"SN_{i:03d}"
        pts[nid] = (rng.uniform(LAT0, LAT1), rng.uniform(LON0, LON1))
        ngos.append(NGO(nid, nid, *pts[nid], daily_demand_kg=round(supply / n_n, 1), storage_capacity_kg=500.0,
                        vulnerability_weight=round(rng.uniform(1.0, 2.0), 2)))
    vehicles = [Vehicle(f"VEH_{i:02d}", f"van {i}", 250.0) for i in range(max(1, n_sites // 8))]
    return pts, donations, ngos, vehicles


def worker(n_sites, seed, q):
    from src.allocation.engine import PAPS2AllocationEngine
    from src.routing.distance_matrix import DistanceMatrixManager
    from src.routing.engine import PerishabilityAwareRoutingEngine
    from src.routing.interface import bridge_paps_to_routing_requests
    pts, donations, ngos, vehicles = instance(n_sites, seed)
    dm = DistanceMatrixManager(distance_csv="/nonexistent", duration_csv="/nonexistent", haversine_csv="/nonexistent")
    for a, pa in pts.items():
        for b, pb in pts.items():
            d = 0.0 if a == b else round(hav(pa, pb) * 1.166, 3)
            dm.dist_matrix.setdefault(a, {})[b] = d
            dm.dur_matrix.setdefault(a, {})[b] = round(d / 25.0 * 60.0, 2)
    lookup = {k: {"name": k, "lat": v[0], "lon": v[1]} for k, v in pts.items()}
    t0 = time.perf_counter()
    alloc = PAPS2AllocationEngine().allocate("A", donations, ngos, dm.dist_matrix)
    t_alloc = time.perf_counter() - t0
    reqs = bridge_paps_to_routing_requests(alloc, node_lookup=lookup)
    q.put({"stage": "alloc", "alloc_sec": t_alloc, "shipments": len(reqs),
           "supply_kg": round(sum(d.quantity_kg for d in donations), 1),
           "allocated_kg": round(alloc.total_allocated_kg, 1),
           "donations_with_no_allocation": sum(1 for d in donations if not any(a.donation_id == d.donation_id for a in alloc.allocations))})
    t1 = time.perf_counter()
    plan = PerishabilityAwareRoutingEngine(distance_manager=dm).solve("R", reqs, vehicles)
    q.put({"stage": "done", "routing_sec": time.perf_counter() - t1, "served": len(plan.served_requests),
           "vehicles_used": plan.total_vehicles_used, "violations": plan.perishability_violations})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", type=int, nargs="+", default=[17, 50, 100, 250])
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--timeout", type=float, default=300.0)
    args = ap.parse_args()
    ctx = mp.get_context("fork")
    rows = []
    for n in args.sizes:
        for rep in range(args.repeats):
            q = ctx.Queue()
            p = ctx.Process(target=worker, args=(n, 42 + rep, q))
            t0 = time.perf_counter()
            p.start()
            p.join(args.timeout)
            row = {"sites": n, "repeat": rep, "seed": 42 + rep, "timeout_sec": args.timeout}
            msgs = []
            while not q.empty():
                msgs.append(q.get())
            for m in msgs:
                row.update({k: v for k, v in m.items() if k != "stage"})
            if p.is_alive():
                p.terminate()
                p.join()
                row["status"] = "TIMEOUT"
            else:
                row["status"] = "OK" if any(m.get("stage") == "done" for m in msgs) else "ERROR"
            row["wall_sec"] = round(time.perf_counter() - t0, 3)
            rows.append(row)
            print(row, flush=True)
    df = pd.DataFrame(rows)
    for c in ("alloc_sec", "routing_sec"):
        if c in df:
            df[c] = df[c].round(4)
    df.to_csv(f"{out_dir('scalability')}/scalability_runtime.csv", index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
