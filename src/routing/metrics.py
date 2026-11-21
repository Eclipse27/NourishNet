"""Mathematical evaluation metrics for Vehicle Routing Plans."""

from typing import List, Dict
from src.routing.models import RoutingPlan, VehicleRoute, ShipmentRequest


def evaluate_routing_plan_metrics(
    plan_id: str,
    algorithm: str,
    routes: List[VehicleRoute],
    all_requests: List[ShipmentRequest],
    runtime_seconds: float = 0.0,
    high_risk_threshold_min: float = 180.0
) -> RoutingPlan:
    """
    Synthesize complete routing performance, capacity, perishability, and operational metrics.
    """
    total_dist_km = sum(r.total_distance_km for r in routes)
    total_dur_min = sum(r.total_duration_min for r in routes)
    total_stops = sum(len(r.stops) for r in routes)
    vehicles_used = sum(1 for r in routes if len(r.stops) > 2) # More than just Depot->Depot

    total_allocated_kg = sum(req.quantity_kg for req in all_requests)
    served_requests = [req for req in all_requests if req.is_served]
    unserved_requests = [req for req in all_requests if not req.is_served]

    total_delivered_kg = sum(req.quantity_kg for req in served_requests)
    total_unserved_kg = sum(req.quantity_kg for req in unserved_requests)

    completion_rate_pct = (
        (total_delivered_kg / total_allocated_kg * 100.0)
        if total_allocated_kg > 0 else 100.0
    )

    # Average vehicle utilization across active routes
    active_routes = [r for r in routes if len(r.stops) > 2]
    avg_cap_util_pct = (
        float(sum(r.capacity_utilization_pct for r in active_routes) / len(active_routes))
        if active_routes else 0.0
    )

    # Constraint violations
    cap_violations = sum(1 for r in routes if any("Capacity violation" in err for err in r.infeasibility_reasons))
    prec_violations = sum(1 for r in routes if any("Precedence violation" in err for err in r.infeasibility_reasons))
    perish_violations = sum(1 for r in routes if any("Perishability violation" in err for err in r.infeasibility_reasons))

    # Expiry-risk exposure: fraction of served food delivered with thin margin (< threshold min)
    at_risk_delivered_kg = sum(
        req.quantity_kg for req in served_requests
        if req.remaining_margin_min is not None and req.remaining_margin_min < high_risk_threshold_min
    )
    expiry_risk_pct = (
        (at_risk_delivered_kg / total_delivered_kg * 100.0)
        if total_delivered_kg > 0 else 0.0
    )

    return RoutingPlan(
        plan_id=plan_id,
        algorithm=algorithm,
        routes=routes,
        total_distance_km=round(total_dist_km, 2),
        total_duration_min=round(total_dur_min, 2),
        total_vehicles_used=vehicles_used,
        total_stops_count=total_stops,
        total_allocated_kg=round(total_allocated_kg, 2),
        total_delivered_kg=round(total_delivered_kg, 2),
        total_unserved_kg=round(total_unserved_kg, 2),
        completion_rate_pct=round(completion_rate_pct, 2),
        capacity_utilization_pct=round(avg_cap_util_pct, 2),
        expiry_risk_exposure_pct=round(expiry_risk_pct, 2),
        perishability_violations=perish_violations,
        capacity_violations=cap_violations,
        precedence_violations=prec_violations,
        runtime_seconds=round(runtime_seconds, 4),
        served_requests=served_requests,
        unserved_requests=unserved_requests
    )

