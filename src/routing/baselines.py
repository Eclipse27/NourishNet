"""Baseline Vehicle Routing Algorithms: Nearest Neighbour and Clarke-Wright Savings."""

import copy
import time
from typing import Dict, List, Optional, Tuple, Set
from src.routing.models import (
    Vehicle, RouteStop, VehicleRoute, ShipmentRequest, RoutingPlan, StopType
)
from src.routing.distance_matrix import DistanceMatrixManager
from src.routing.perishability import PerishabilityEvaluator
from src.routing.constraints import validate_route_constraints
from src.routing.metrics import evaluate_routing_plan_metrics


def solve_nearest_neighbour_routing(
    plan_id: str,
    requests: List[ShipmentRequest],
    vehicles: List[Vehicle],
    distance_manager: Optional[DistanceMatrixManager] = None,
    service_duration_min: float = 15.0,
    depot_node_id: str = "DEPOT_01",
    depot_name: str = "SRM Kattankulathur Central Logistics Depot",
    depot_lat: float = 12.8230,
    depot_lon: float = 80.0442
) -> RoutingPlan:
    """
    Nearest Neighbour Greedy Routing Baseline.
    At each step, visits the closest feasible node (pickup if space available, delivery if onboard).
    """
    t_start = time.time()
    dm = distance_manager or DistanceMatrixManager()
    pe = PerishabilityEvaluator()

    active_requests = [copy.deepcopy(r) for r in requests]
    req_dict = {r.request_id: r for r in active_requests}

    routes: List[VehicleRoute] = []
    unserved_requests: List[ShipmentRequest] = []

    # Map of requests waiting to be picked up
    pending_pickups = set(req_dict.keys())

    for veh in vehicles:
        if not pending_pickups:
            break

        current_node = depot_node_id
        current_time = 0.0
        current_load = 0.0

        route_stops = [RouteStop(
            node_id=depot_node_id,
            stop_name=depot_name,
            stop_type=StopType.DEPOT,
            lat=depot_lat,
            lon=depot_lon,
            arrival_time_min=0.0,
            departure_time_min=0.0,
            service_duration_min=0.0,
            load_on_departure_kg=0.0
        )]

        onboard_requests: Set[str] = set()
        delivered_on_route: Set[str] = set()

        while True:
            # Candidate next stops:
            # 1. Any donor of pending_pickups if load + qty <= capacity
            # 2. Any recipient of onboard_requests
            candidate_moves = []

            # Option A: Deliver onboard goods
            for r_id in onboard_requests:
                req = req_dict[r_id]
                dest = req.recipient_id
                trav_min = dm.get_duration_min(current_node, dest)
                trav_km = dm.get_distance_km(current_node, dest)
                candidate_moves.append(("DELIVERY", r_id, dest, trav_min, trav_km, req.recipient_name, req.recipient_lat, req.recipient_lon))

            # Option B: Pick up new goods if space available
            for r_id in pending_pickups:
                req = req_dict[r_id]
                if current_load + req.quantity_kg <= veh.capacity_kg:
                    orig = req.donor_id
                    trav_min = dm.get_duration_min(current_node, orig)
                    trav_km = dm.get_distance_km(current_node, orig)
                    candidate_moves.append(("PICKUP", r_id, orig, trav_min, trav_km, req.donor_name, req.donor_lat, req.donor_lon))

            if not candidate_moves:
                # No feasible move; return to depot
                break

            # Nearest neighbour greedy choice: minimum travel duration
            # Ties (e.g. several requests at the same donor) are broken by move type and
            # request id so the result does not depend on Python's per-process set order.
            candidate_moves.sort(key=lambda m: (m[3], m[4], m[0], m[1]))
            chosen_type, chosen_rid, target_node, t_min, d_km, s_name, s_lat, s_lon = candidate_moves[0]

            req = req_dict[chosen_rid]
            arr_time = current_time + t_min
            dep_time = arr_time + service_duration_min

            if chosen_type == "PICKUP":
                current_load += req.quantity_kg
                pending_pickups.remove(chosen_rid)
                onboard_requests.add(chosen_rid)
                req.pickup_time_min = arr_time

                route_stops.append(RouteStop(
                    node_id=target_node,
                    stop_name=s_name,
                    stop_type=StopType.PICKUP,
                    lat=s_lat,
                    lon=s_lon,
                    arrival_time_min=round(arr_time, 2),
                    departure_time_min=round(dep_time, 2),
                    service_duration_min=service_duration_min,
                    load_on_departure_kg=round(current_load, 2),
                    actions=[{"action_type": "PICKUP", "request_id": chosen_rid, "quantity_kg": req.quantity_kg}]
                ))
            else: # DELIVERY
                current_load -= req.quantity_kg
                onboard_requests.remove(chosen_rid)
                delivered_on_route.add(chosen_rid)
                req.delivery_time_min = arr_time
                req.is_served = True

                # Check perishability margin
                is_safe, margin_min, expl = pe.evaluate_shipment_feasibility(req, arr_time, service_duration_min)
                req.remaining_margin_min = round(margin_min, 1)

                route_stops.append(RouteStop(
                    node_id=target_node,
                    stop_name=s_name,
                    stop_type=StopType.DELIVERY,
                    lat=s_lat,
                    lon=s_lon,
                    arrival_time_min=round(arr_time, 2),
                    departure_time_min=round(dep_time, 2),
                    service_duration_min=service_duration_min,
                    load_on_departure_kg=round(current_load, 2),
                    actions=[{"action_type": "DELIVERY", "request_id": chosen_rid, "quantity_kg": req.quantity_kg}]
                ))

            current_node = target_node
            current_time = dep_time

        # Return to depot
        ret_t_min = dm.get_duration_min(current_node, depot_node_id)
        ret_arr = current_time + ret_t_min
        route_stops.append(RouteStop(
            node_id=depot_node_id,
            stop_name=depot_name,
            stop_type=StopType.DEPOT,
            lat=depot_lat,
            lon=depot_lon,
            arrival_time_min=round(ret_arr, 2),
            departure_time_min=round(ret_arr, 2),
            service_duration_min=0.0,
            load_on_departure_kg=0.0
        ))

        # Compute route totals
        r_dist = 0.0
        for i in range(len(route_stops) - 1):
            r_dist += dm.get_distance_km(route_stops[i].node_id, route_stops[i+1].node_id)

        v_route = VehicleRoute(
            vehicle_id=veh.vehicle_id,
            stops=route_stops,
            total_distance_km=round(r_dist, 2),
            total_duration_min=round(ret_arr, 2),
            total_pickup_kg=round(sum(req_dict[r].quantity_kg for r in delivered_on_route), 2),
            total_delivered_kg=round(sum(req_dict[r].quantity_kg for r in delivered_on_route), 2)
        )
        validate_route_constraints(v_route, veh, req_dict, pe)
        routes.append(v_route)

    for r_id in sorted(pending_pickups):
        req_dict[r_id].infeasibility_reason = "NearestNeighbour: Insufficient vehicle fleet capacity."

    runtime = time.time() - t_start
    return evaluate_routing_plan_metrics(plan_id, "Nearest Neighbour (Greedy)", routes, active_requests, runtime)


def solve_clarke_wright_routing(
    plan_id: str,
    requests: List[ShipmentRequest],
    vehicles: List[Vehicle],
    distance_manager: Optional[DistanceMatrixManager] = None,
    service_duration_min: float = 15.0,
    depot_node_id: str = "DEPOT_01",
    depot_name: str = "SRM Kattankulathur Central Logistics Depot",
    depot_lat: float = 12.8230,
    depot_lon: float = 80.0442
) -> RoutingPlan:
    """
    Clarke-Wright Savings Algorithm adapted for Pickup and Delivery.
    Starts with individual tours (Depot -> Donor -> Recipient -> Depot) and iteratively merges based on savings.
    """
    t_start = time.time()
    dm = distance_manager or DistanceMatrixManager()
    pe = PerishabilityEvaluator()

    active_requests = [copy.deepcopy(r) for r in requests]
    req_dict = {r.request_id: r for r in active_requests}

    # Step 1: Form initial individual trips for each request
    # Trip r: Depot -> donor_r -> recipient_r -> Depot
    individual_trips: List[Dict] = []
    for req in active_requests:
        d_pickup = dm.get_distance_km(depot_node_id, req.donor_id)
        d_transit = dm.get_distance_km(req.donor_id, req.recipient_id)
        d_return = dm.get_distance_km(req.recipient_id, depot_node_id)
        tot_d = d_pickup + d_transit + d_return

        individual_trips.append({
            "request_ids": [req.request_id],
            "donors": [req.donor_id],
            "recipients": [req.recipient_id],
            "total_qty": req.quantity_kg,
            "dist_km": tot_d
        })

    # Step 2: Calculate savings between trip A (ends at recipient A) and trip B (starts at donor B)
    # Savings = dist(rec_A, Depot) + dist(Depot, don_B) - dist(rec_A, don_B)
    savings_list = []
    for i in range(len(individual_trips)):
        for j in range(len(individual_trips)):
            if i != j:
                rec_A = individual_trips[i]["recipients"][-1]
                don_B = individual_trips[j]["donors"][0]
                s = (
                    dm.get_distance_km(rec_A, depot_node_id) +
                    dm.get_distance_km(depot_node_id, don_B) -
                    dm.get_distance_km(rec_A, don_B)
                )
                if s > 0:
                    savings_list.append((s, i, j))

    savings_list.sort(key=lambda x: x[0], reverse=True)

    # Step 3: Merge trips greedily subject to vehicle capacity
    max_veh_cap = max(v.capacity_kg for v in vehicles) if vehicles else 500.0

    # Disjoint set / cluster tracking
    trip_clusters = {i: individual_trips[i] for i in range(len(individual_trips))}
    active_cluster_ids = set(trip_clusters.keys())

    for s, i, j in savings_list:
        if i in active_cluster_ids and j in active_cluster_ids and i != j:
            c_A = trip_clusters[i]
            c_B = trip_clusters[j]
            combined_load = c_A["total_qty"] + c_B["total_qty"]

            if combined_load <= max_veh_cap:
                # Merge cluster B into A
                c_A["request_ids"].extend(c_B["request_ids"])
                c_A["donors"].extend(c_B["donors"])
                c_A["recipients"].extend(c_B["recipients"])
                c_A["total_qty"] = combined_load
                active_cluster_ids.remove(j)

    # Step 4: Assign merged clusters to vehicles and construct route stops
    routes: List[VehicleRoute] = []
    sorted_clusters = [trip_clusters[cid] for cid in active_cluster_ids]
    sorted_clusters.sort(key=lambda c: c["total_qty"], reverse=True)

    veh_idx = 0
    for clus in sorted_clusters:
        if veh_idx >= len(vehicles):
            for r_id in clus["request_ids"]:
                req_dict[r_id].infeasibility_reason = "ClarkeWright: Fleet capacity exhausted."
            continue

        veh = vehicles[veh_idx]
        veh_idx += 1

        route_stops = [RouteStop(
            node_id=depot_node_id,
            stop_name=depot_name,
            stop_type=StopType.DEPOT,
            lat=depot_lat,
            lon=depot_lon,
            arrival_time_min=0.0,
            departure_time_min=0.0,
            service_duration_min=0.0,
            load_on_departure_kg=0.0
        )]

        curr_t = 0.0
        curr_load = 0.0
        prev_node = depot_node_id

        # To respect precedence: visit all pickups of this cluster, then deliveries
        # Or sequential pairs
        for r_id in clus["request_ids"]:
            req = req_dict[r_id]

            # 1. Pickup
            trav_min = dm.get_duration_min(prev_node, req.donor_id)
            arr_t = curr_t + trav_min
            dep_t = arr_t + service_duration_min
            curr_load += req.quantity_kg
            req.pickup_time_min = arr_t

            route_stops.append(RouteStop(
                node_id=req.donor_id,
                stop_name=req.donor_name,
                stop_type=StopType.PICKUP,
                lat=req.donor_lat,
                lon=req.donor_lon,
                arrival_time_min=round(arr_t, 2),
                departure_time_min=round(dep_t, 2),
                service_duration_min=service_duration_min,
                load_on_departure_kg=round(curr_load, 2),
                actions=[{"action_type": "PICKUP", "request_id": r_id, "quantity_kg": req.quantity_kg}]
            ))
            curr_t = dep_t
            prev_node = req.donor_id

            # 2. Delivery
            trav_min = dm.get_duration_min(prev_node, req.recipient_id)
            arr_t = curr_t + trav_min
            dep_t = arr_t + service_duration_min
            curr_load -= req.quantity_kg
            req.delivery_time_min = arr_t
            req.is_served = True

            is_safe, margin_min, expl = pe.evaluate_shipment_feasibility(req, arr_t, service_duration_min)
            req.remaining_margin_min = round(margin_min, 1)

            route_stops.append(RouteStop(
                node_id=req.recipient_id,
                stop_name=req.recipient_name,
                stop_type=StopType.DELIVERY,
                lat=req.recipient_lat,
                lon=req.recipient_lon,
                arrival_time_min=round(arr_t, 2),
                departure_time_min=round(dep_t, 2),
                service_duration_min=service_duration_min,
                load_on_departure_kg=round(curr_load, 2),
                actions=[{"action_type": "DELIVERY", "request_id": r_id, "quantity_kg": req.quantity_kg}]
            ))
            curr_t = dep_t
            prev_node = req.recipient_id

        # Return to depot
        ret_t = curr_t + dm.get_duration_min(prev_node, depot_node_id)
        route_stops.append(RouteStop(
            node_id=depot_node_id,
            stop_name=depot_name,
            stop_type=StopType.DEPOT,
            lat=depot_lat,
            lon=depot_lon,
            arrival_time_min=round(ret_t, 2),
            departure_time_min=round(ret_t, 2),
            service_duration_min=0.0,
            load_on_departure_kg=0.0
        ))

        r_dist = sum(dm.get_distance_km(route_stops[i].node_id, route_stops[i+1].node_id) for i in range(len(route_stops)-1))
        v_route = VehicleRoute(
            vehicle_id=veh.vehicle_id,
            stops=route_stops,
            total_distance_km=round(r_dist, 2),
            total_duration_min=round(ret_t, 2),
            total_pickup_kg=round(clus["total_qty"], 2),
            total_delivered_kg=round(clus["total_qty"], 2)
        )
        validate_route_constraints(v_route, veh, req_dict, pe)
        routes.append(v_route)

    runtime = time.time() - t_start
    return evaluate_routing_plan_metrics(plan_id, "Clarke-Wright Savings", routes, active_requests, runtime)

