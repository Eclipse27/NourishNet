"""
JSON serialisation of a full IntegratedPipelineResult.

`IntegratedPipelineResult.to_dict()` only returns summaries. User interfaces and the
HTTP API need the full plan: every lot, every allocation, every shipment and every
route stop with its arrival time and safety margin. This module produces that view
without changing any pipeline behaviour. All values are copied from the result
object; nothing is recomputed except presentation helpers (codes, labels, spare
minutes after the safety buffer, which is margin - buffer).
"""

from typing import Any, Dict, List, Optional

from src.pipeline.contracts import OperationalScenario
from src.pipeline.display import (
    CATEGORY_LABELS, shipment_code, site_code, site_label, vehicle_code,
)


def _enum_value(v: Any) -> Any:
    return v.value if hasattr(v, "value") else v


def serialize_pipeline_result(result, scenario: Optional[OperationalScenario] = None) -> Dict[str, Any]:
    """Return a JSON-serialisable dict with the complete plan of one pipeline run."""
    buffer_min = (scenario.mandatory_safety_buffer_hours * 60.0) if scenario else 60.0

    # ---------------- Stage 1: lots (donor batches) and NGOs ----------------
    donor_inputs = {d.donor_id: d for d in (scenario.donors if scenario else [])}
    lots: List[Dict[str, Any]] = []
    for d in result.stage_1_predictions.get("donors", []):
        d_in = donor_inputs.get(d["donor_id"])
        lots.append({
            "donor_id": d["donor_id"],
            "code": site_code(d["donor_id"]),
            "label": site_label(d["donor_id"]),
            "food_category": d["food_category"],
            "category_label": CATEGORY_LABELS.get(d["food_category"], d["food_category"]),
            "quantity_kg": d["effective_quantity_kg"],
            "quantity_source": d["quantity_source"],
            "shelf_life_hours": d["effective_shelf_life_hours"],
            "shelf_life_source": d["shelf_life_source"],
            "predicted_shelf_life_hours": d.get("predicted_shelf_life_hours"),
            "prepared_hours_ago": d_in.preparation_time_hours_ago if d_in else None,
            "ambient_temp_c": d_in.ambient_temp_c if d_in else None,
            "storage_type": d_in.storage_type if d_in else None,
            "lat": d_in.lat if d_in else None,
            "lon": d_in.lon if d_in else None,
        })

    ngo_inputs = {n.ngo_id: n for n in (scenario.ngos if scenario else [])}
    ngos: List[Dict[str, Any]] = []
    for n in result.stage_1_predictions.get("ngos", []):
        n_in = ngo_inputs.get(n["ngo_id"])
        ngos.append({
            "ngo_id": n["ngo_id"],
            "code": site_code(n["ngo_id"]),
            "label": site_label(n["ngo_id"]),
            "demand_kg": n["effective_demand_kg"],
            "demand_source": n["demand_source"],
            "storage_capacity_kg": n["effective_storage_capacity_kg"],
            "vulnerability_weight": n_in.vulnerability_weight if n_in else None,
            "lat": n_in.lat if n_in else None,
            "lon": n_in.lon if n_in else None,
        })

    # ---------------- Stage 2: allocations ----------------
    alloc = result.stage_2_allocation

    def _alloc_row(a) -> Dict[str, Any]:
        return {
            "donation_id": a.donation_id,
            "donor_id": a.donor_id,
            "donor_code": site_code(a.donor_id),
            "ngo_id": a.ngo_id,
            "ngo_code": site_code(a.ngo_id),
            "ngo_label": site_label(a.ngo_id),
            "food_category": a.food_category,
            "allocated_kg": a.allocated_kg,
            "shelf_life_hours": a.remaining_shelf_life_hours,
            "distance_km": a.distance_km,
            "transit_hours": a.estimated_transit_hours,
            "margin_hours": a.safety_margin_hours,
            "weight": a.priority_score_used,
            "fairness_debt_credit": a.fairness_debt_credit,
            "rejection_reason": _enum_value(a.rejection_reason),
            "explanation": a.audit_explanation,
        }

    allocations = [_alloc_row(a) for a in alloc.allocations]
    rejections = [_alloc_row(a) for a in alloc.rejections]

    # ---------------- Stage 3: shipments and routes ----------------
    plan = result.stage_3_routing
    stop_times: Dict[str, Dict[str, float]] = {}
    routes: List[Dict[str, Any]] = []
    for r in plan.routes:
        stops = []
        for idx, s in enumerate(r.stops):
            acts = []
            for a in s.actions:
                rid = a.get("request_id")
                acts.append({
                    "action": a.get("action_type"),
                    "request_id": rid,
                    "shipment_code": shipment_code(rid),
                    "quantity_kg": a.get("quantity_kg"),
                })
                t = stop_times.setdefault(rid, {})
                if a.get("action_type") == "PICKUP":
                    t["pickup_min"] = s.arrival_time_min
                elif a.get("action_type") == "DELIVERY":
                    t["delivery_min"] = s.arrival_time_min
            stops.append({
                "seq": idx,
                "node_id": s.node_id,
                "code": site_code(s.node_id),
                "label": site_label(s.node_id),
                "stop_type": _enum_value(s.stop_type),
                "lat": s.lat,
                "lon": s.lon,
                "arrival_min": s.arrival_time_min,
                "departure_min": s.departure_time_min,
                "load_on_departure_kg": s.load_on_departure_kg,
                "actions": acts,
            })
        routes.append({
            "vehicle_id": r.vehicle_id,
            "code": vehicle_code(r.vehicle_id),
            "distance_km": r.total_distance_km,
            "duration_min": r.total_duration_min,
            "max_load_kg": r.max_load_kg,
            "capacity_utilization_pct": r.capacity_utilization_pct,
            "is_feasible": r.is_feasible,
            "stops": stops,
        })

    shipments: List[Dict[str, Any]] = []
    for req in list(plan.served_requests) + list(plan.unserved_requests):
        margin = req.remaining_margin_min
        if not req.is_served:
            status = "HELD_BACK"
        elif margin is not None and margin >= 0:
            status = "SAFE"
        else:
            status = "EXPIRED"
        times = stop_times.get(req.request_id, {})
        shipments.append({
            "request_id": req.request_id,
            "code": shipment_code(req.request_id),
            "donor_id": req.donor_id,
            "donor_code": site_code(req.donor_id),
            "donor_label": site_label(req.donor_id),
            "ngo_id": req.recipient_id,
            "ngo_code": site_code(req.recipient_id),
            "ngo_label": site_label(req.recipient_id),
            "food_category": req.food_category,
            "category_label": CATEGORY_LABELS.get(req.food_category, req.food_category),
            "quantity_kg": req.quantity_kg,
            "shelf_life_hours": req.remaining_shelf_life_hours,
            "vehicle_id": req.assigned_vehicle_id,
            "vehicle_code": vehicle_code(req.assigned_vehicle_id) if req.assigned_vehicle_id else None,
            "pickup_min": times.get("pickup_min"),
            "delivery_min": times.get("delivery_min"),
            "margin_min": margin,
            "spare_after_buffer_min": (round(margin - buffer_min, 2) if margin is not None else None),
            "status": status,
            "infeasibility_reason": req.infeasibility_reason,
        })
    shipments.sort(key=lambda s: s["request_id"])

    vehicles = []
    if scenario:
        for v in scenario.vehicles:
            vehicles.append({
                "vehicle_id": v.vehicle_id,
                "code": vehicle_code(v.vehicle_id),
                "capacity_kg": v.capacity_kg,
                "max_shift_hours": v.max_shift_hours,
            })

    return {
        "pipeline_id": result.pipeline_id,
        "scenario_id": result.scenario_id,
        "scenario_description": result.scenario_description,
        "status": result.status,
        "safety_buffer_min": buffer_min,
        "metrics": result.integrated_metrics,
        "invariants": result.invariants_verified,
        "warnings": result.warnings,
        "lots": lots,
        "ngos": ngos,
        "vehicles": vehicles,
        "allocations": allocations,
        "rejections": rejections,
        "shipments": shipments,
        "routes": routes,
        "depot": {
            "node_id": scenario.depot_node_id if scenario else "DEPOT_01",
            "lat": scenario.depot_lat if scenario else None,
            "lon": scenario.depot_lon if scenario else None,
        },
    }
