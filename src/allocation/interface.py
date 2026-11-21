"""API and Service Interface for NourishNet Backend Integration."""

from typing import Dict, Any, List, Optional
from src.allocation.models import (
    NGO, Donation, FoodCategory, DietaryType, AllocationCycleResult
)
from src.allocation.engine import PAPS2AllocationEngine
from src.allocation.baselines import run_fcfs_allocation, run_hpf_allocation, run_proportional_allocation


def parse_ngo_dict(data: Dict[str, Any]) -> NGO:
    """Parse NGO dictionary from backend request."""
    return NGO(
        ngo_id=str(data["ngo_id"]),
        name=str(data["name"]),
        lat=float(data["lat"]),
        lon=float(data["lon"]),
        daily_demand_kg=float(data["daily_demand_kg"]),
        storage_capacity_kg=float(data.get("storage_capacity_kg", data["daily_demand_kg"] * 1.5)),
        current_inventory_kg=float(data.get("current_inventory_kg", 0.0)),
        vulnerability_weight=float(data.get("vulnerability_weight", 1.0)),
        accepted_categories=set(data.get("accepted_categories", [c.value for c in FoodCategory])),
        accepted_dietary=set(data.get("accepted_dietary", ["Any", "Vegetarian", "Non_Vegetarian"])),
        is_verified=bool(data.get("is_verified", True)),
        is_active=bool(data.get("is_active", True)),
        consecutive_starvation_rounds=int(data.get("consecutive_starvation_rounds", 0)),
        historical_demand_kg=float(data.get("historical_demand_kg", 0.0)),
        historical_fulfilled_kg=float(data.get("historical_fulfilled_kg", 0.0))
    )


def parse_donation_dict(data: Dict[str, Any]) -> Donation:
    """Parse Donation dictionary from backend request."""
    # Handle category conversion
    cat_str = str(data.get("food_category", "Cooked_Meals"))
    cat_enum = FoodCategory.COOKED_MEALS
    for c in FoodCategory:
        if c.value.lower() == cat_str.lower() or c.name.lower() == cat_str.lower():
            cat_enum = c
            break

    diet_str = str(data.get("dietary_type", "Any"))
    diet_enum = DietaryType.ANY
    for d in DietaryType:
        if d.value.lower() == diet_str.lower() or d.name.lower() == diet_str.lower():
            diet_enum = d
            break

    return Donation(
        donation_id=str(data["donation_id"]),
        donor_id=str(data["donor_id"]),
        donor_name=str(data.get("donor_name", f"Donor {data['donor_id']}")),
        donor_lat=float(data["donor_lat"]),
        donor_lon=float(data["donor_lon"]),
        food_category=cat_enum,
        dietary_type=diet_enum,
        quantity_kg=float(data["quantity_kg"]),
        remaining_shelf_life_hours=float(data["remaining_shelf_life_hours"]),
        requires_cold_chain=bool(data.get("requires_cold_chain", False)),
        minimum_drop_size_kg=float(data.get("minimum_drop_size_kg", 5.0))
    )


def serialize_cycle_result(res: AllocationCycleResult, engine: Optional[PAPS2AllocationEngine] = None) -> Dict[str, Any]:
    """Serialize allocation cycle results to JSON-serializable dict for REST/gRPC backend."""
    allocations_json = [
        {
            "donation_id": rec.donation_id,
            "donor_id": rec.donor_id,
            "ngo_id": rec.ngo_id,
            "ngo_name": rec.ngo_name,
            "food_category": rec.food_category,
            "allocated_kg": rec.allocated_kg,
            "remaining_shelf_life_hours": rec.remaining_shelf_life_hours,
            "distance_km": rec.distance_km,
            "estimated_transit_hours": rec.estimated_transit_hours,
            "safety_margin_hours": rec.safety_margin_hours,
            "priority_score_used": rec.priority_score_used,
            "fairness_debt_credit": rec.fairness_debt_credit,
            "audit_explanation": rec.audit_explanation
        }
        for rec in res.allocations
    ]

    rejections_json = [
        {
            "donation_id": rec.donation_id,
            "donor_id": rec.donor_id,
            "ngo_id": rec.ngo_id,
            "ngo_name": rec.ngo_name,
            "food_category": rec.food_category,
            "distance_km": rec.distance_km,
            "rejection_reason": rec.rejection_reason.value,
            "audit_explanation": rec.audit_explanation
        }
        for rec in res.rejections
    ]

    payload: Dict[str, Any] = {
        "cycle_id": res.cycle_id,
        "algorithm": res.algorithm,
        "summary": {
            "total_donated_kg": res.total_donated_kg,
            "total_allocated_kg": res.total_allocated_kg,
            "total_unallocated_kg": res.total_unallocated_kg,
            "total_demand_kg": res.total_demand_kg,
            "total_fulfilled_demand_kg": res.total_fulfilled_demand_kg,
            "allocation_efficiency_pct": res.allocation_efficiency_pct,
            "demand_fulfillment_pct": res.demand_fulfillment_pct,
            "jains_fairness_index": res.jains_fairness_index,
            "gini_coefficient": res.gini_coefficient,
            "hhi_concentration": res.hhi_concentration,
            "starvation_rate_pct": res.starvation_rate_pct,
            "expiry_risk_exposure_pct": res.expiry_risk_exposure_pct,
            "capacity_violations": res.capacity_violations,
            "ineligible_allocations": res.ineligible_allocations
        },
        "allocations_count": len(allocations_json),
        "allocations": allocations_json,
        "rejections_count": len(rejections_json),
        "rejections": rejections_json
    }

    if engine and hasattr(engine, "ngo_history"):
        payload["persisted_history"] = engine.ngo_history

    return payload


def allocate_donations_api(
    request_payload: Dict[str, Any],
    engine_instance: Optional[PAPS2AllocationEngine] = None
) -> Dict[str, Any]:
    """
    Standard Entrypoint API for NourishNet Backend.

    Request Schema:
    {
        "cycle_id": "CYCLE_20261121_01",
        "algorithm": "PAPS_2.0" | "FCFS" | "HPF" | "PROPORTIONAL",
        "donations": [...],
        "ngos": [...],
        "distance_matrix": {...},
        "config": {...}
    }
    """
    cycle_id = request_payload.get("cycle_id", "CYCLE_DEFAULT")
    algorithm = request_payload.get("algorithm", "PAPS_2.0").upper()
    distance_matrix = request_payload.get("distance_matrix")

    ngos = [parse_ngo_dict(n) for n in request_payload["ngos"]]
    donations = [parse_donation_dict(d) for d in request_payload["donations"]]
    config = request_payload.get("config", {})

    if algorithm in ["PAPS_2.0", "PAPS2", "PAPS"]:
        engine = engine_instance or PAPS2AllocationEngine(
            alpha_vulnerability=config.get("alpha", 1.0),
            gamma_fairness_debt=config.get("gamma", 1.5),
            beta_starvation=config.get("beta", 0.5),
            kappa_friction=config.get("kappa", 0.25),
            min_drop_size_kg=config.get("min_drop_size_kg", 5.0),
            random_seed=config.get("random_seed", 42)
        )
        if "persisted_history" in request_payload:
            engine.ngo_history = copy.deepcopy(request_payload["persisted_history"])

        result = engine.allocate(cycle_id, donations, ngos, distance_matrix)
        return serialize_cycle_result(result, engine)

    elif algorithm in ["FCFS", "FIRST_COME_FIRST_SERVED"]:
        result = run_fcfs_allocation(cycle_id, donations, ngos, distance_matrix)
        return serialize_cycle_result(result)

    elif algorithm in ["HPF", "HIGHEST_PRIORITY_FIRST", "GREEDY"]:
        result = run_hpf_allocation(cycle_id, donations, ngos, distance_matrix)
        return serialize_cycle_result(result)

    elif algorithm in ["PROPORTIONAL", "PURE_PROPORTIONAL"]:
        result = run_proportional_allocation(cycle_id, donations, ngos, distance_matrix)
        return serialize_cycle_result(result)

    else:
        raise ValueError(f"Unknown allocation algorithm requested: {algorithm}")

