"""Proposed Perishability-Aware Vehicle Routing Engine (PA-VRP)."""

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


class PerishabilityAwareRoutingEngine:
    """
    Proposed Perishability-Aware Vehicle Routing Engine (PA-VRP).

    Key Innovations:
    1. Perishability Urgency Index: Prioritizes ultra-perishable hot cooked meals.
    2. Dynamic Interleaved Insertion: Alternates pickup and delivery stops to minimize onboard transit times.
    3. Multi-Objective Cost Minimization: Balances road distance, travel duration, capacity utilization, and expiry risk.
    4. Hard Perishability Feasibility Guardrails: Rejects insertions that cause any onboard shipment to violate safe margins.
    """

    def __init__(
        self,
        weight_distance: float = 1.0,
        weight_duration: float = 0.5,
        weight_expiry_risk: float = 2.0,
        weight_capacity_util: float = 1.5,
        service_duration_min: float = 15.0,
        mandatory_safety_buffer_min: float = 60.0,
        high_risk_threshold_min: float = 180.0,
        distance_manager: Optional[DistanceMatrixManager] = None,
        depot_node_id: str = "DEPOT_01",
        depot_name: str = "SRM Kattankulathur Central Logistics Depot",
        depot_lat: float = 12.8230,
        depot_lon: float = 80.0442,
        enforce_shift_limit: bool = False
    ):
        self.w_dist = weight_distance
        self.w_dur = weight_duration
        self.w_risk = weight_expiry_risk
        self.w_util = weight_capacity_util
        self.service_duration_min = service_duration_min
        self.mandatory_safety_buffer_min = mandatory_safety_buffer_min
        self.high_risk_threshold_min = high_risk_threshold_min

        self.dm = distance_manager or DistanceMatrixManager()
        self.pe = PerishabilityEvaluator(mandatory_safety_buffer_min, high_risk_threshold_min)

        self.depot_node_id = depot_node_id
        self.depot_name = depot_name
        self.depot_lat = depot_lat
        self.depot_lon = depot_lon
        # When True, an insertion is rejected if the resulting tour exceeds the
        # vehicle's max_shift_hours. Default False keeps the audited behaviour, where
        # the 480-min shift is only checked after routing (orchestrator Stage 4).
        self.enforce_shift_limit = enforce_shift_limit

    def _within_shift(self, total_duration_min: float, veh: Vehicle) -> bool:
        if not self.enforce_shift_limit:
            return True
        return total_duration_min <= veh.max_shift_hours * 60.0 + 1e-9

    def calculate_urgency_index(self, req: ShipmentRequest) -> float:
        """
        Calculate perishability urgency index:
        U = (1 / RSL_hours) * (1 + road_distance / 25.0)
        """
        rsl_h = max(0.5, req.remaining_shelf_life_hours)
        direct_dist = self.dm.get_distance_km(req.donor_id, req.recipient_id)
        urgency = (1.0 / rsl_h) * (1.0 + direct_dist / 25.0)
        return urgency

    def _simulate_route_timing_and_load(
        self,
        stops: List[RouteStop],
        requests_dict: Dict[str, ShipmentRequest]
    ) -> Tuple[bool, float, float, float, Dict[str, float]]:
        """
        Simulate vehicle route: compute arrival times, departures, cumulative payload, and delivery margins.
        Returns:
            (is_feasible, total_dist_km, total_dur_min, max_load_kg, delivery_margins_dict)
        """
        curr_t = 0.0
        curr_load = 0.0
        max_load = 0.0
        tot_dist = 0.0
        margins = {}

        onboard = set()

        for idx in range(len(stops)):
            if idx > 0:
                prev_id = stops[idx - 1].node_id
                curr_id = stops[idx].node_id
                d_km = self.dm.get_distance_km(prev_id, curr_id)
                t_min = self.dm.get_duration_min(prev_id, curr_id)
                tot_dist += d_km
                curr_t += t_min

            stops[idx].arrival_time_min = round(curr_t, 2)
            s_dur = stops[idx].service_duration_min
            curr_t += s_dur
            stops[idx].departure_time_min = round(curr_t, 2)

            for act in stops[idx].actions:
                act_type = act.get("action_type")
                r_id = act.get("request_id")
                qty = act.get("quantity_kg", 0.0)

                if act_type == "PICKUP":
                    curr_load += qty
                    onboard.add(r_id)
                elif act_type == "DELIVERY":
                    if r_id not in onboard:
                        return False, 999.0, 999.0, 999.0, {} # Precedence violated
                    curr_load -= qty
                    onboard.remove(r_id)

                    # Check perishability for this delivery
                    req = requests_dict[r_id]
                    is_safe, margin, _ = self.pe.evaluate_shipment_feasibility(
                        req, stops[idx].arrival_time_min, s_dur
                    )
                    if not is_safe:
                        return False, 999.0, 999.0, 999.0, {} # Perishability violated
                    margins[r_id] = margin

            if curr_load < -0.01:
                return False, 999.0, 999.0, 999.0, {}

            max_load = max(max_load, curr_load)
            stops[idx].load_on_departure_kg = round(curr_load, 2)

        return True, round(tot_dist, 2), round(curr_t, 2), round(max_load, 2), margins

    def solve(
        self,
        plan_id: str,
        requests: List[ShipmentRequest],
        vehicles: List[Vehicle]
    ) -> RoutingPlan:
        """
        Execute PA-VRP Perishability-Aware Vehicle Routing.
        """
        t_start = time.time()
        active_requests = [copy.deepcopy(r) for r in requests]
        req_dict = {r.request_id: r for r in active_requests}

        # Sort requests by perishability urgency descending (most urgent RSL first)
        active_requests.sort(key=self.calculate_urgency_index, reverse=True)

        routes: List[VehicleRoute] = []
        available_vehicles = copy.deepcopy(vehicles)

        for req in active_requests:
            best_cost = float("inf")
            best_route_idx = None
            best_stops = None
            best_margins = None

            # 1. Try inserting into existing open routes
            for r_idx, v_route in enumerate(routes):
                veh = next((v for v in vehicles if v.vehicle_id == v_route.vehicle_id), None)
                if not veh:
                    continue

                existing_stops = v_route.stops
                n_stops = len(existing_stops)

                # Evaluate all insertion positions (pickup at p, delivery at d >= p)
                # p in [1, n_stops-1], d in [p+1, n_stops]
                for p in range(1, n_stops):
                    for d in range(p, n_stops):
                        candidate_stops = copy.deepcopy(existing_stops)

                        # Insert delivery stop
                        deliv_stop = RouteStop(
                            node_id=req.recipient_id,
                            stop_name=req.recipient_name,
                            stop_type=StopType.DELIVERY,
                            lat=req.recipient_lat,
                            lon=req.recipient_lon,
                            service_duration_min=self.service_duration_min,
                            actions=[{"action_type": "DELIVERY", "request_id": req.request_id, "quantity_kg": req.quantity_kg}]
                        )
                        candidate_stops.insert(d, deliv_stop)

                        # Insert pickup stop (before delivery)
                        pickup_stop = RouteStop(
                            node_id=req.donor_id,
                            stop_name=req.donor_name,
                            stop_type=StopType.PICKUP,
                            lat=req.donor_lat,
                            lon=req.donor_lon,
                            service_duration_min=self.service_duration_min,
                            actions=[{"action_type": "PICKUP", "request_id": req.request_id, "quantity_kg": req.quantity_kg}]
                        )
                        candidate_stops.insert(p, pickup_stop)

                        is_feas, tot_d, tot_dur, max_l, margins = self._simulate_route_timing_and_load(
                            candidate_stops, req_dict
                        )

                        if is_feas and max_l <= veh.capacity_kg and self._within_shift(tot_dur, veh):
                            # Compute insertion objective
                            risk_penalty = sum(
                                max(0.0, self.high_risk_threshold_min - m)
                                for m in margins.values()
                            )
                            cost = (
                                self.w_dist * tot_d +
                                self.w_dur * tot_dur +
                                self.w_risk * risk_penalty -
                                self.w_util * (max_l / veh.capacity_kg * 100.0)
                            )

                            if cost < best_cost:
                                best_cost = cost
                                best_route_idx = r_idx
                                best_stops = candidate_stops
                                best_margins = margins

            # 2. If feasible insertion found in existing routes, apply it
            if best_route_idx is not None:
                routes[best_route_idx].stops = best_stops
                req.is_served = True
                req.assigned_vehicle_id = routes[best_route_idx].vehicle_id
                req.remaining_margin_min = best_margins.get(req.request_id)
                continue

            # 3. Otherwise, try opening a new vehicle route from depot
            opened_route = False
            for v_idx, veh in enumerate(available_vehicles):
                if veh.vehicle_id in [r.vehicle_id for r in routes]:
                    continue # Already deployed

                if req.quantity_kg > veh.capacity_kg:
                    continue # Request exceeds single vehicle capacity

                # Build standalone route: Depot -> Donor -> Recipient -> Depot
                standalone_stops = [
                    RouteStop(node_id=self.depot_node_id, stop_name=self.depot_name, stop_type=StopType.DEPOT, lat=self.depot_lat, lon=self.depot_lon, service_duration_min=0.0),
                    RouteStop(node_id=req.donor_id, stop_name=req.donor_name, stop_type=StopType.PICKUP, lat=req.donor_lat, lon=req.donor_lon, service_duration_min=self.service_duration_min, actions=[{"action_type": "PICKUP", "request_id": req.request_id, "quantity_kg": req.quantity_kg}]),
                    RouteStop(node_id=req.recipient_id, stop_name=req.recipient_name, stop_type=StopType.DELIVERY, lat=req.recipient_lat, lon=req.recipient_lon, service_duration_min=self.service_duration_min, actions=[{"action_type": "DELIVERY", "request_id": req.request_id, "quantity_kg": req.quantity_kg}]),
                    RouteStop(node_id=self.depot_node_id, stop_name=self.depot_name, stop_type=StopType.DEPOT, lat=self.depot_lat, lon=self.depot_lon, service_duration_min=0.0)
                ]

                is_feas, tot_d, tot_dur, max_l, margins = self._simulate_route_timing_and_load(
                    standalone_stops, req_dict
                )

                if is_feas and max_l <= veh.capacity_kg and self._within_shift(tot_dur, veh):
                    v_route = VehicleRoute(
                        vehicle_id=veh.vehicle_id,
                        stops=standalone_stops,
                        total_distance_km=tot_d,
                        total_duration_min=tot_dur,
                        total_pickup_kg=req.quantity_kg,
                        total_delivered_kg=req.quantity_kg
                    )
                    validate_route_constraints(v_route, veh, req_dict, self.pe)
                    routes.append(v_route)
                    req.is_served = True
                    req.assigned_vehicle_id = veh.vehicle_id
                    req.remaining_margin_min = margins.get(req.request_id)
                    opened_route = True
                    break

            if not opened_route:
                req.is_served = False
                req.infeasibility_reason = "PA-VRP: Infeasible due to perishability expiration or fleet capacity limit."

        # Final pass: update route metrics
        for v_route in routes:
            veh = next((v for v in vehicles if v.vehicle_id == v_route.vehicle_id), None)
            if veh:
                _, tot_d, tot_dur, max_l, _ = self._simulate_route_timing_and_load(v_route.stops, req_dict)
                v_route.total_distance_km = tot_d
                v_route.total_duration_min = tot_dur
                v_route.max_load_kg = max_l
                v_route.capacity_utilization_pct = round(max_l / veh.capacity_kg * 100.0, 2)
                validate_route_constraints(v_route, veh, req_dict, self.pe)

        runtime = time.time() - t_start
        return evaluate_routing_plan_metrics(plan_id, "PA-VRP (Perishability-Aware)", routes, active_requests, runtime, self.high_risk_threshold_min)

