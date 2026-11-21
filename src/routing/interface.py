"""Interface bridge connecting PAPS 2.0 Fair Food Allocation to Vehicle Routing Engine."""

import os
import copy
from typing import Dict, List, Optional, Any, Tuple
import pandas as pd

from src.allocation.models import AllocationCycleResult, RejectionReason, Donation, NGO
from src.allocation.engine import PAPS2AllocationEngine
from src.routing.models import ShipmentRequest, Vehicle, RoutingPlan, VehicleRoute, RouteStop, StopType
from src.routing.distance_matrix import DistanceMatrixManager
from src.routing.engine import PerishabilityAwareRoutingEngine
from src.routing.baselines import solve_nearest_neighbour_routing, solve_clarke_wright_routing


_NODE_CACHE: Optional[Dict[str, Dict[str, Any]]] = None


def load_node_lookup(nodes_csv: str = "data/processed/chennai_rescue_nodes_clean.csv") -> Dict[str, Dict[str, Any]]:
    """Load and cache Chennai 17-node geospatial attributes."""
    global _NODE_CACHE
    if _NODE_CACHE is not None:
        return _NODE_CACHE

    nodes: Dict[str, Dict[str, Any]] = {}
    if os.path.exists(nodes_csv):
        df = pd.read_csv(nodes_csv)
        for _, row in df.iterrows():
            nid = str(row["node_id"])
            nodes[nid] = {
                "name": str(row["name"]),
                "node_type": str(row["node_type"]),
                "lat": float(row["lat"]),
                "lon": float(row["lon"]),
                "capacity_kg": float(row["capacity_kg"]),
                "priority_weight": float(row["priority_weight"]),
                "zone": str(row.get("zone", "General"))
            }
    _NODE_CACHE = nodes
    return nodes


def create_default_vehicle_fleet(
    num_vehicles: int = 4,
    vehicle_capacity_kg: float = 250.0,
    depot_node_id: str = "DEPOT_01",
    speed_kmh: float = 25.0,
    max_shift_hours: float = 8.0
) -> List[Vehicle]:
    """
    Generate standard rescue vehicle fleet (e.g. Tata Ace light commercial delivery vans).
    """
    fleet = []
    for i in range(1, num_vehicles + 1):
        veh = Vehicle(
            vehicle_id=f"VEH_{i:02d}",
            name=f"NourishNet Rescue Van {i:02d} ({vehicle_capacity_kg:.0f}kg)",
            capacity_kg=vehicle_capacity_kg,
            current_load_kg=0.0,
            max_shift_hours=max_shift_hours,
            speed_kmh=speed_kmh,
            depot_node_id=depot_node_id
        )
        fleet.append(veh)
    return fleet


def bridge_paps_to_routing_requests(
    allocation_result: AllocationCycleResult,
    node_lookup: Optional[Dict[str, Dict[str, Any]]] = None,
    mandatory_safety_buffer_hours: float = 1.0
) -> List[ShipmentRequest]:
    """
    Bridge PAPS 2.0 allocation output into physical shipment requests for the routing engine.
    Filters out rejected or 0-kg allocations.
    """
    if node_lookup is None:
        node_lookup = load_node_lookup()

    requests: List[ShipmentRequest] = []
    counter = 1

    for alloc in allocation_result.allocations:
        # Check that allocation was accepted and has positive volume
        reason_val = alloc.rejection_reason.value if hasattr(alloc.rejection_reason, "value") else str(alloc.rejection_reason)
        if reason_val != RejectionReason.NONE.value and reason_val != "None":
            continue
        if alloc.allocated_kg <= 0.001:
            continue

        don_node = node_lookup.get(alloc.donor_id, {})
        rec_node = node_lookup.get(alloc.ngo_id, {})

        req_id = f"SHIP_{counter:03d}_{alloc.donation_id}_{alloc.ngo_id}"
        req = ShipmentRequest(
            request_id=req_id,
            donor_id=alloc.donor_id,
            donor_name=don_node.get("name", alloc.donor_id),
            donor_lat=don_node.get("lat", 12.823),
            donor_lon=don_node.get("lon", 80.0442),
            recipient_id=alloc.ngo_id,
            recipient_name=alloc.ngo_name or rec_node.get("name", alloc.ngo_id),
            recipient_lat=rec_node.get("lat", 12.823),
            recipient_lon=rec_node.get("lon", 80.0442),
            food_category=alloc.food_category,
            quantity_kg=round(alloc.allocated_kg, 2),
            remaining_shelf_life_hours=alloc.remaining_shelf_life_hours,
            mandatory_safety_buffer_hours=mandatory_safety_buffer_hours,
            is_served=False
        )
        requests.append(req)
        counter += 1

    return requests


def solve_rescue_routing_api(request_payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Standardized API-compatible solver entrypoint for NourishNet routing.
    
    Payload schema:
    {
        "plan_id": str,
        "algorithm": "PA-VRP" | "Nearest_Neighbour" | "Clarke_Wright",
        "requests": List[Dict], # serializable shipment requests
        "vehicles": Optional[List[Dict]], # serializable vehicle profiles
        "params": Optional[Dict]
    }
    """
    plan_id = request_payload.get("plan_id", "PLAN_DEFAULT")
    algo = request_payload.get("algorithm", "PA-VRP").strip().lower()
    raw_reqs = request_payload.get("requests", [])
    raw_vehs = request_payload.get("vehicles", [])
    params = request_payload.get("params", {})

    node_lookup = load_node_lookup()

    # Parse shipment requests
    shipment_requests: List[ShipmentRequest] = []
    for r in raw_reqs:
        req = ShipmentRequest(
            request_id=r["request_id"],
            donor_id=r["donor_id"],
            donor_name=r.get("donor_name", node_lookup.get(r["donor_id"], {}).get("name", r["donor_id"])),
            donor_lat=float(r.get("donor_lat", node_lookup.get(r["donor_id"], {}).get("lat", 12.823))),
            donor_lon=float(r.get("donor_lon", node_lookup.get(r["donor_id"], {}).get("lon", 80.0442))),
            recipient_id=r["recipient_id"],
            recipient_name=r.get("recipient_name", node_lookup.get(r["recipient_id"], {}).get("name", r["recipient_id"])),
            recipient_lat=float(r.get("recipient_lat", node_lookup.get(r["recipient_id"], {}).get("lat", 12.823))),
            recipient_lon=float(r.get("recipient_lon", node_lookup.get(r["recipient_id"], {}).get("lon", 80.0442))),
            food_category=str(r.get("food_category", "Cooked_Meals")),
            quantity_kg=float(r["quantity_kg"]),
            remaining_shelf_life_hours=float(r.get("remaining_shelf_life_hours", 4.0)),
            mandatory_safety_buffer_hours=float(r.get("mandatory_safety_buffer_hours", 1.0))
        )
        shipment_requests.append(req)

    # Parse vehicles or use defaults
    vehicles: List[Vehicle] = []
    if raw_vehs:
        for v in raw_vehs:
            veh = Vehicle(
                vehicle_id=v["vehicle_id"],
                name=v.get("name", v["vehicle_id"]),
                capacity_kg=float(v["capacity_kg"]),
                current_load_kg=float(v.get("current_load_kg", 0.0)),
                max_shift_hours=float(v.get("max_shift_hours", 8.0)),
                speed_kmh=float(v.get("speed_kmh", 25.0)),
                depot_node_id=str(v.get("depot_node_id", "DEPOT_01"))
            )
            vehicles.append(veh)
    else:
        n_v = params.get("num_vehicles", 4)
        c_v = params.get("vehicle_capacity_kg", 250.0)
        vehicles = create_default_vehicle_fleet(num_vehicles=n_v, vehicle_capacity_kg=c_v)

    dm = DistanceMatrixManager()

    # Route according to chosen algorithm
    if algo in ["pa-vrp", "pavrp", "perishability_aware"]:
        engine = PerishabilityAwareRoutingEngine(
            weight_distance=params.get("weight_distance", 1.0),
            weight_duration=params.get("weight_duration", 0.5),
            weight_expiry_risk=params.get("weight_expiry_risk", 2.0),
            weight_capacity_util=params.get("weight_capacity_util", 1.5),
            service_duration_min=params.get("service_duration_min", 15.0),
            mandatory_safety_buffer_min=params.get("mandatory_safety_buffer_min", 60.0),
            distance_manager=dm
        )
        plan = engine.solve(plan_id, shipment_requests, vehicles)
    elif algo in ["clarke_wright", "cw", "savings"]:
        plan = solve_clarke_wright_routing(
            plan_id, shipment_requests, vehicles, distance_manager=dm,
            service_duration_min=params.get("service_duration_min", 15.0)
        )
    elif algo in ["nearest_neighbour", "nn", "greedy"]:
        plan = solve_nearest_neighbour_routing(
            plan_id, shipment_requests, vehicles, distance_manager=dm,
            service_duration_min=params.get("service_duration_min", 15.0)
        )
    else:
        raise ValueError(f"Unknown routing algorithm: '{algo}'. Choose 'PA-VRP', 'Clarke_Wright', or 'Nearest_Neighbour'.")

    # Serialize response
    routes_json = []
    for r in plan.routes:
        stops_json = []
        for s in r.stops:
            stops_json.append({
                "node_id": s.node_id,
                "stop_name": s.stop_name,
                "stop_type": s.stop_type.value,
                "lat": s.lat,
                "lon": s.lon,
                "arrival_time_min": s.arrival_time_min,
                "departure_time_min": s.departure_time_min,
                "load_on_departure_kg": s.load_on_departure_kg,
                "actions": s.actions
            })
        routes_json.append({
            "vehicle_id": r.vehicle_id,
            "total_distance_km": r.total_distance_km,
            "total_duration_min": r.total_duration_min,
            "total_pickup_kg": r.total_pickup_kg,
            "total_delivered_kg": r.total_delivered_kg,
            "max_load_kg": r.max_load_kg,
            "capacity_utilization_pct": r.capacity_utilization_pct,
            "is_feasible": r.is_feasible,
            "infeasibility_reasons": r.infeasibility_reasons,
            "stops": stops_json
        })

    response = {
        "plan_id": plan.plan_id,
        "algorithm": plan.algorithm,
        "summary": {
            "total_distance_km": plan.total_distance_km,
            "total_duration_min": plan.total_duration_min,
            "total_vehicles_used": plan.total_vehicles_used,
            "total_stops_count": plan.total_stops_count,
            "total_allocated_kg": plan.total_allocated_kg,
            "total_delivered_kg": plan.total_delivered_kg,
            "total_unserved_kg": plan.total_unserved_kg,
            "completion_rate_pct": plan.completion_rate_pct,
            "capacity_utilization_pct": plan.capacity_utilization_pct,
            "expiry_risk_exposure_pct": plan.expiry_risk_exposure_pct,
            "perishability_violations": plan.perishability_violations,
            "capacity_violations": plan.capacity_violations,
            "precedence_violations": plan.precedence_violations,
            "runtime_seconds": plan.runtime_seconds
        },
        "routes": routes_json
    }
    return response


def run_integrated_paps_to_routing_pipeline(
    donations: List[Donation],
    ngos: List[NGO],
    routing_algorithm: str = "PA-VRP",
    num_vehicles: int = 4,
    vehicle_capacity_kg: float = 250.0,
    cycle_id: str = "INTEGRATED_CYCLE_01"
) -> Tuple[AllocationCycleResult, RoutingPlan]:
    """
    End-to-end integrated pipeline:
    1. PAPS 2.0 allocates donations to recipient NGOs.
    2. Bridge converts successful allocations into shipment requests.
    3. Vehicle routing engine computes multi-vehicle dispatch tours.
    """
    paps_engine = PAPS2AllocationEngine()
    alloc_result = paps_engine.allocate(cycle_id, donations, ngos)

    shipment_requests = bridge_paps_to_routing_requests(alloc_result)
    vehicles = create_default_vehicle_fleet(num_vehicles=num_vehicles, vehicle_capacity_kg=vehicle_capacity_kg)

    dm = DistanceMatrixManager()
    algo_key = routing_algorithm.strip().lower()

    if algo_key in ["pa-vrp", "pavrp", "perishability_aware"]:
        engine = PerishabilityAwareRoutingEngine(distance_manager=dm)
        plan = engine.solve(f"PLAN_{cycle_id}", shipment_requests, vehicles)
    elif algo_key in ["clarke_wright", "cw", "savings"]:
        plan = solve_clarke_wright_routing(f"PLAN_{cycle_id}", shipment_requests, vehicles, distance_manager=dm)
    elif algo_key in ["nearest_neighbour", "nn", "greedy"]:
        plan = solve_nearest_neighbour_routing(f"PLAN_{cycle_id}", shipment_requests, vehicles, distance_manager=dm)
    else:
        raise ValueError(f"Unknown routing algorithm: '{routing_algorithm}'")

    return alloc_result, plan

