"""Rigorous validation of vehicle routing constraints."""

from typing import Dict, List, Tuple, Optional, Set
from src.routing.models import Vehicle, VehicleRoute, RouteStop, ShipmentRequest, StopType
from src.routing.perishability import PerishabilityEvaluator


def validate_route_constraints(
    route: VehicleRoute,
    vehicle: Vehicle,
    requests_dict: Dict[str, ShipmentRequest],
    perishability_evaluator: Optional[PerishabilityEvaluator] = None
) -> Tuple[bool, List[str]]:
    """
    Validate all physical and temporal constraints for a vehicle route.

    Checks:
    1. Route continuity (starts and ends at depot).
    2. Vehicle capacity (cumulative payload never exceeds vehicle.capacity_kg).
    3. Pickup-before-delivery precedence for every request.
    4. Perishability & safe consumption window.
    5. Non-negative payload.
    """
    reasons = []
    pe = perishability_evaluator or PerishabilityEvaluator()

    if not route.stops:
        return True, []

    # 1. Route continuity: Start & End at Depot
    if route.stops[0].stop_type != StopType.DEPOT:
        reasons.append(f"Route continuity violation: First stop '{route.stops[0].node_id}' is not Depot.")
    if route.stops[-1].stop_type != StopType.DEPOT:
        reasons.append(f"Route continuity violation: Final stop '{route.stops[-1].node_id}' is not Depot.")

    # Track requests picked up on this route
    picked_up_requests = set()
    delivered_requests = set()
    node_visit_order: Dict[str, int] = {}

    current_load = 0.0
    max_observed_load = 0.0

    for idx, stop in enumerate(route.stops):
        node_visit_order[stop.node_id] = idx

        for action in stop.actions:
            act_type = action.get("action_type")
            req_id = action.get("request_id")
            qty = action.get("quantity_kg", 0.0)

            if act_type == "PICKUP":
                current_load += qty
                picked_up_requests.add(req_id)
            elif act_type == "DELIVERY":
                # Precedence check: must have been picked up earlier on this route
                if req_id not in picked_up_requests:
                    reasons.append(
                        f"Precedence violation: Delivery of request '{req_id}' at stop '{stop.node_id}' "
                        f"without prior pickup on vehicle '{vehicle.vehicle_id}'."
                    )
                current_load -= qty
                delivered_requests.add(req_id)

                # Perishability check
                req = requests_dict.get(req_id)
                if req:
                    is_safe, margin, expl = pe.evaluate_shipment_feasibility(
                        req, stop.arrival_time_min, stop.service_duration_min
                    )
                    if not is_safe:
                        reasons.append(f"Perishability violation for request '{req_id}': {expl}")

        if current_load < -0.001:
            reasons.append(f"Payload underflow: Negative load ({current_load:.2f} kg) at stop '{stop.node_id}'.")

        if current_load > vehicle.capacity_kg + 0.001:
            reasons.append(
                f"Capacity violation: Load ({current_load:.2f} kg) exceeds vehicle capacity "
                f"({vehicle.capacity_kg:.2f} kg) at stop '{stop.node_id}'."
            )

        max_observed_load = max(max_observed_load, current_load)

    # Final depot return load must be 0 (all pickups delivered)
    if abs(current_load) > 0.01:
        reasons.append(f"Undelivered payload: Vehicle returned to depot with {current_load:.2f} kg remaining on board.")

    is_feasible = (len(reasons) == 0)
    route.is_feasible = is_feasible
    route.infeasibility_reasons = reasons
    route.max_load_kg = round(max_observed_load, 2)
    route.capacity_utilization_pct = round((max_observed_load / vehicle.capacity_kg * 100.0), 2) if vehicle.capacity_kg > 0 else 0.0

    return is_feasible, reasons
