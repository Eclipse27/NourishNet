"""
Shared helpers for the results/v2 experiments (new outputs only; results/ is never
overwritten). Metric definitions match src/pipeline/orchestrator.py and
src/pipeline/baselines.py exactly.
"""

import copy
import os
import random
import sys
import zlib
from typing import Any, Dict, List, Optional

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from src.allocation.baselines import (run_fcfs_allocation, run_hpf_allocation,  # noqa: E402
                                      run_proportional_allocation)
from src.allocation.engine import PAPS2AllocationEngine  # noqa: E402
from src.allocation.models import NGO, DietaryType, Donation, FoodCategory  # noqa: E402
from src.pipeline.contracts import OperationalScenario  # noqa: E402
from src.routing.engine import PerishabilityAwareRoutingEngine  # noqa: E402
from src.routing.interface import bridge_paps_to_routing_requests, load_node_lookup  # noqa: E402
from src.routing.models import Vehicle  # noqa: E402

V2 = os.path.join(ROOT, "results", "v2")

PIPELINE_LABELS = {
    "proposed": "Proposed (PAPS 2.0 + PA-VRP)",
    "fcfs_nn": "Baseline 1 (FCFS + NN)",
    "hpf_cw": "Baseline 2 (HPF + CW)",
    "prop_nn": "Baseline 3 (Prop + NN)",
}


def out_dir(name: str) -> str:
    d = os.path.join(V2, name)
    os.makedirs(d, exist_ok=True)
    return d


def perturb_scenario(scen: OperationalScenario, seed: int) -> OperationalScenario:
    """Seeded input perturbation for multi-seed statistics.

    Donor quantity x U(0.85, 1.15), preparation time + U(-0.5, +0.5) h (floored at 0),
    ambient temperature + U(-2, +2) C, NGO demand x U(0.85, 1.15). Seed 0 means the
    unperturbed canonical scenario.
    """
    s = copy.deepcopy(scen)
    if seed == 0:
        return s
    rng = random.Random(seed * 1000 + zlib.crc32(s.scenario_id.encode()) % 997)
    for d in s.donors:
        if d.quantity_kg is not None:
            d.quantity_kg = round(d.quantity_kg * rng.uniform(0.85, 1.15), 2)
        d.preparation_time_hours_ago = max(0.0, round(d.preparation_time_hours_ago + rng.uniform(-0.5, 0.5), 2))
        d.ambient_temp_c = round(d.ambient_temp_c + rng.uniform(-2.0, 2.0), 1)
    for n in s.ngos:
        if n.daily_demand_kg is not None:
            n.daily_demand_kg = round(n.daily_demand_kg * rng.uniform(0.85, 1.15), 2)
    return s


def build_entities(pred_service, scen: OperationalScenario):
    """Stage 1 + entity construction, identical to the orchestrator."""
    donor_preds = {d.donor_id: d for d in pred_service.process_donors(
        scen.donors, enable_ml_perishability=scen.enable_ml_perishability, enable_ml_surplus=scen.enable_ml_surplus)}
    ngo_preds = {n.ngo_id: n for n in pred_service.process_ngos(scen.ngos, enable_ml_demand=scen.enable_ml_demand)}
    donations: List[Donation] = []
    for d in scen.donors:
        cat = next((c for c in FoodCategory if c.value.lower() == d.food_category.lower()), FoodCategory.COOKED_MEALS)
        diet = next((t for t in DietaryType if t.value.lower() == d.dietary_type.lower()), DietaryType.ANY)
        p = donor_preds[d.donor_id]
        donations.append(Donation(
            donation_id=f"DON_{d.donor_id}_{cat.value}", donor_id=d.donor_id, donor_name=d.name, donor_lat=d.lat,
            donor_lon=d.lon, food_category=cat, dietary_type=diet, quantity_kg=p.effective_quantity_kg,
            remaining_shelf_life_hours=p.effective_shelf_life_hours, requires_cold_chain=d.requires_cold_chain,
            minimum_drop_size_kg=d.minimum_drop_size_kg))
    ngos: List[NGO] = []
    for n in scen.ngos:
        ngos.append(NGO(
            ngo_id=n.ngo_id, name=n.name, lat=n.lat, lon=n.lon, daily_demand_kg=ngo_preds[n.ngo_id].effective_demand_kg,
            storage_capacity_kg=n.storage_capacity_kg, current_inventory_kg=n.current_inventory_kg,
            vulnerability_weight=n.vulnerability_weight, accepted_categories=set(n.accepted_categories),
            accepted_dietary=set(n.accepted_dietary), is_verified=n.is_verified, is_active=n.is_active,
            consecutive_starvation_rounds=n.consecutive_starvation_rounds,
            historical_demand_kg=n.historical_demand_kg, historical_fulfilled_kg=n.historical_fulfilled_kg))
    return donations, ngos


def allocate(algo: str, scen_id: str, donations, ngos, dm):
    algo = algo.upper()
    if algo == "PAPS":
        eng = PAPS2AllocationEngine(alpha_vulnerability=1.0, gamma_fairness_debt=1.5, beta_starvation=0.5, kappa_friction=0.25)
        return eng.allocate(f"ALLOC_{scen_id}", donations, ngos, dm.dist_matrix)
    if algo == "FCFS":
        return run_fcfs_allocation(f"ALLOC_FCFS_{scen_id}", donations, ngos, dm.dist_matrix)
    if algo == "HPF":
        return run_hpf_allocation(f"ALLOC_HPF_{scen_id}", donations, ngos, dm.dist_matrix)
    if algo == "PROP":
        return run_proportional_allocation(f"ALLOC_PROP_{scen_id}", donations, ngos, dm.dist_matrix)
    raise ValueError(algo)


def pavrp(scen: OperationalScenario, alloc_res, dm, node_lookup=None, enforce_shift: bool = False):
    reqs = bridge_paps_to_routing_requests(alloc_res, node_lookup=node_lookup or load_node_lookup(),
                                           mandatory_safety_buffer_hours=scen.mandatory_safety_buffer_hours)
    vehicles = [Vehicle(vehicle_id=v.vehicle_id, name=v.name, capacity_kg=v.capacity_kg,
                        max_shift_hours=v.max_shift_hours, speed_kmh=v.speed_kmh, depot_node_id=v.depot_node_id)
                for v in scen.vehicles]
    eng = PerishabilityAwareRoutingEngine(distance_manager=dm, depot_node_id=scen.depot_node_id,
                                          depot_name=scen.depot_name, depot_lat=scen.depot_lat, depot_lon=scen.depot_lon,
                                          service_duration_min=scen.service_duration_min,
                                          mandatory_safety_buffer_min=scen.mandatory_safety_buffer_hours * 60.0,
                                          enforce_shift_limit=enforce_shift)
    return reqs, eng.solve(f"ROUTING_{scen.scenario_id}", reqs, vehicles)


def plan_metrics(alloc_res, plan) -> Dict[str, Any]:
    """Dual accounting exactly as in orchestrator.py / baselines.py."""
    served, unserved = plan.served_requests, plan.unserved_requests
    safe = [r for r in served if r.remaining_margin_min is not None and r.remaining_margin_min >= 0.0]
    expired = [r for r in served if r.remaining_margin_min is not None and r.remaining_margin_min < 0.0]
    shift_viol = sum(1 for r in plan.routes if r.total_duration_min > 480.0)
    compliant = (plan.capacity_violations == 0 and plan.precedence_violations == 0 and shift_viol == 0
                 and len(expired) == 0 and plan.perishability_violations == 0)
    return {
        "allocated_kg": round(alloc_res.total_allocated_kg, 2),
        "jains_fairness_index": round(alloc_res.jains_fairness_index, 4),
        "gini_coefficient": round(alloc_res.gini_coefficient, 4),
        "shipment_safe_delivered_kg": round(sum(r.quantity_kg for r in safe), 2),
        "expired_delivered_kg": round(sum(r.quantity_kg for r in expired), 2),
        "unserved_allocated_kg": round(sum(r.quantity_kg for r in unserved), 2),
        "plan_level_safe_delivered_kg": round(plan.total_delivered_kg, 2) if plan.perishability_violations == 0 else 0.0,
        "safe_shipments_count": len(safe),
        "expired_shipments_count": len(expired),
        "unserved_shipments_count": len(unserved),
        "route_distance_km": round(plan.total_distance_km, 2),
        "route_duration_min": round(plan.total_duration_min, 2),
        "max_vehicle_tour_min": round(max([r.total_duration_min for r in plan.routes], default=0.0), 2),
        "shift_violations_count": shift_viol,
        "modelled_perishability_violations": plan.perishability_violations,
        "plan_compliant": compliant,
    }
