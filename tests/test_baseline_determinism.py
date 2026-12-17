"""Regression test: the nearest-neighbour baseline must not depend on PYTHONHASHSEED.

Before the release-audit fix, ties in travel time (several requests at one donor) were
broken by Python set order, so FCFS+NN and Prop+NN results changed between processes.
"""

import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

SCRIPT = r"""
from src.routing.baselines import solve_nearest_neighbour_routing
from src.routing.distance_matrix import DistanceMatrixManager
from src.routing.interface import create_default_vehicle_fleet
from src.routing.models import ShipmentRequest

# Six requests at the same donor: every pickup is a tie on travel time and distance.
dests = [("REC_02", 12.847, 80.065), ("REC_03", 12.915, 80.112), ("REC_04", 12.931, 80.134),
         ("REC_07", 12.818, 80.038), ("REC_01", 12.7001, 79.9864), ("REC_05", 12.9675, 80.1491)]
reqs = [ShipmentRequest(request_id=f"REQ_{i:02d}", donor_id="DON_03", donor_name="D03",
                        donor_lat=12.8278, donor_lon=80.049, recipient_id=r, recipient_name=r,
                        recipient_lat=lat, recipient_lon=lon, food_category="Cooked_Meals",
                        quantity_kg=30.0, remaining_shelf_life_hours=4.0, mandatory_safety_buffer_hours=1.0)
        for i, (r, lat, lon) in enumerate(dests)]
plan = solve_nearest_neighbour_routing("P", reqs, create_default_vehicle_fleet(num_vehicles=1, vehicle_capacity_kg=120.0),
                                       DistanceMatrixManager())
seq = [a["request_id"] + a["action_type"][0] for r in plan.routes for s in r.stops for a in s.actions]
print("|".join(seq), round(plan.total_delivered_kg, 2))
"""


def _run(seed: str) -> str:
    env = {**os.environ, "PYTHONHASHSEED": seed}
    out = subprocess.run([sys.executable, "-c", SCRIPT], cwd=ROOT, env=env,
                         capture_output=True, text=True, check=True)
    return out.stdout.strip()


def test_nearest_neighbour_is_independent_of_hash_seed():
    results = {seed: _run(seed) for seed in ("0", "1", "2", "3", "4", "5")}
    assert len(set(results.values())) == 1, results
    assert results["0"]  # produced a plan
