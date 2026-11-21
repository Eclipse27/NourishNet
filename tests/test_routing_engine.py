"""Unit test suite for NourishNet Vehicle Routing Engine (Phase C)."""

import unittest
import copy
from src.routing.models import (
    Vehicle, RouteStop, ShipmentRequest, StopType, RoutingPlan, VehicleRoute
)
from src.routing.distance_matrix import DistanceMatrixManager
from src.routing.network import ChennaiRoadNetwork
from src.routing.perishability import PerishabilityEvaluator
from src.routing.constraints import validate_route_constraints
from src.routing.baselines import solve_nearest_neighbour_routing, solve_clarke_wright_routing
from src.routing.engine import PerishabilityAwareRoutingEngine
from src.routing.interface import (
    create_default_vehicle_fleet,
    bridge_paps_to_routing_requests,
    solve_rescue_routing_api,
    run_integrated_paps_to_routing_pipeline
)
from src.allocation.models import (
    Donation, NGO, FoodCategory, DietaryType, AllocationCycleResult, AllocationRecord, RejectionReason
)


class TestRoutingEngine(unittest.TestCase):
    """Test suite verifying mathematical constraints, algorithms, and interface bridges."""

    def setUp(self):
        """Set up test instances and mock requests across Chennai corridor."""
        self.dm = DistanceMatrixManager()
        self.pe = PerishabilityEvaluator(mandatory_safety_buffer_min=60.0, high_risk_threshold_min=180.0)
        self.fleet = create_default_vehicle_fleet(num_vehicles=2, vehicle_capacity_kg=250.0)

        # 3 Standard shipment requests along GST road
        self.sample_requests = [
            ShipmentRequest(
                request_id="REQ_01",
                donor_id="DON_01",
                donor_name="SRM Tech Park Food Court",
                donor_lat=12.8242,
                donor_lon=80.0458,
                recipient_id="REC_07",
                recipient_name="Kattankulathur Village Relief Society",
                recipient_lat=12.818,
                recipient_lon=80.038,
                food_category="Cooked_Meals",
                quantity_kg=50.0,
                remaining_shelf_life_hours=4.0,
                mandatory_safety_buffer_hours=1.0
            ),
            ShipmentRequest(
                request_id="REQ_02",
                donor_id="DON_04",
                donor_name="Guduvanchery Highway Diner",
                donor_lat=12.8435,
                donor_lon=80.0612,
                recipient_id="REC_02",
                recipient_name="Guduvanchery Child Welfare Shelter",
                recipient_lat=12.847,
                recipient_lon=80.065,
                food_category="Cooked_Meals",
                quantity_kg=75.0,
                remaining_shelf_life_hours=3.5,
                mandatory_safety_buffer_hours=1.0
            ),
            ShipmentRequest(
                request_id="REQ_03",
                donor_id="DON_05",
                donor_name="Tambaram Convention Center",
                donor_lat=12.9249,
                donor_lon=80.128,
                recipient_id="REC_03",
                recipient_name="Udavum Karangal Center",
                recipient_lat=12.915,
                recipient_lon=80.112,
                food_category="Cooked_Meals",
                quantity_kg=60.0,
                remaining_shelf_life_hours=5.0,
                mandatory_safety_buffer_hours=1.0
            ),
        ]

    def test_distance_matrix_and_circuity(self):
        """Verify road distance queries and circuity factor calculations."""
        # Distance from DEPOT_01 to DON_01 should be positive
        d_depot_don1 = self.dm.get_distance_km("DEPOT_01", "DON_01")
        self.assertGreater(d_depot_don1, 0.0)

        # Self-distance is 0
        self.assertEqual(self.dm.get_distance_km("DEPOT_01", "DEPOT_01"), 0.0)
        self.assertEqual(self.dm.get_duration_min("DEPOT_01", "DEPOT_01"), 0.0)

        # Circuity factor should be >= 1.0
        cf = self.dm.get_circuity_factor("DON_01", "REC_01")
        self.assertGreaterEqual(cf, 1.0)

    def test_route_continuity_constraint(self):
        """Verify that routes must start and end at the specified depot."""
        veh = self.fleet[0]
        req = self.sample_requests[0]
        req_dict = {req.request_id: req}

        # Valid route
        valid_route = VehicleRoute(
            vehicle_id=veh.vehicle_id,
            stops=[
                RouteStop(node_id="DEPOT_01", stop_name="Depot", stop_type=StopType.DEPOT, lat=12.823, lon=80.0442),
                RouteStop(node_id=req.donor_id, stop_name=req.donor_name, stop_type=StopType.PICKUP, lat=req.donor_lat, lon=req.donor_lon, actions=[{"action_type": "PICKUP", "request_id": req.request_id, "quantity_kg": req.quantity_kg}]),
                RouteStop(node_id=req.recipient_id, stop_name=req.recipient_name, stop_type=StopType.DELIVERY, lat=req.recipient_lat, lon=req.recipient_lon, actions=[{"action_type": "DELIVERY", "request_id": req.request_id, "quantity_kg": req.quantity_kg}]),
                RouteStop(node_id="DEPOT_01", stop_name="Depot", stop_type=StopType.DEPOT, lat=12.823, lon=80.0442)
            ]
        )
        is_feas, reasons = validate_route_constraints(valid_route, veh, req_dict, self.pe)
        self.assertTrue(is_feas)

        # Invalid route: missing end depot
        invalid_route = VehicleRoute(
            vehicle_id=veh.vehicle_id,
            stops=[
                RouteStop(node_id="DEPOT_01", stop_name="Depot", stop_type=StopType.DEPOT, lat=12.823, lon=80.0442),
                RouteStop(node_id=req.donor_id, stop_name=req.donor_name, stop_type=StopType.PICKUP, lat=req.donor_lat, lon=req.donor_lon, actions=[{"action_type": "PICKUP", "request_id": req.request_id, "quantity_kg": req.quantity_kg}]),
                RouteStop(node_id=req.recipient_id, stop_name=req.recipient_name, stop_type=StopType.DELIVERY, lat=req.recipient_lat, lon=req.recipient_lon, actions=[{"action_type": "DELIVERY", "request_id": req.request_id, "quantity_kg": req.quantity_kg}])
            ]
        )
        is_feas_inv, reasons_inv = validate_route_constraints(invalid_route, veh, req_dict, self.pe)
        self.assertFalse(is_feas_inv)
        self.assertTrue(any("continuity violation" in r.lower() for r in reasons_inv))

    def test_precedence_constraint(self):
        """Verify delivery cannot happen before pickup."""
        veh = self.fleet[0]
        req = self.sample_requests[0]
        req_dict = {req.request_id: req}

        # Delivery before pickup
        inverted_route = VehicleRoute(
            vehicle_id=veh.vehicle_id,
            stops=[
                RouteStop(node_id="DEPOT_01", stop_name="Depot", stop_type=StopType.DEPOT, lat=12.823, lon=80.0442),
                RouteStop(node_id=req.recipient_id, stop_name=req.recipient_name, stop_type=StopType.DELIVERY, lat=req.recipient_lat, lon=req.recipient_lon, actions=[{"action_type": "DELIVERY", "request_id": req.request_id, "quantity_kg": req.quantity_kg}]),
                RouteStop(node_id=req.donor_id, stop_name=req.donor_name, stop_type=StopType.PICKUP, lat=req.donor_lat, lon=req.donor_lon, actions=[{"action_type": "PICKUP", "request_id": req.request_id, "quantity_kg": req.quantity_kg}]),
                RouteStop(node_id="DEPOT_01", stop_name="Depot", stop_type=StopType.DEPOT, lat=12.823, lon=80.0442)
            ]
        )
        is_feas, reasons = validate_route_constraints(inverted_route, veh, req_dict, self.pe)
        self.assertFalse(is_feas)
        self.assertTrue(any("precedence violation" in r.lower() for r in reasons))

    def test_capacity_constraint_enforcement(self):
        """Verify payload exceeding vehicle capacity causes infeasibility."""
        small_veh = Vehicle("VEH_SMALL", "Mini Van", capacity_kg=50.0)
        req = copy.deepcopy(self.sample_requests[1]) # 75kg > 50kg
        req_dict = {req.request_id: req}

        overload_route = VehicleRoute(
            vehicle_id=small_veh.vehicle_id,
            stops=[
                RouteStop(node_id="DEPOT_01", stop_name="Depot", stop_type=StopType.DEPOT, lat=12.823, lon=80.0442),
                RouteStop(node_id=req.donor_id, stop_name=req.donor_name, stop_type=StopType.PICKUP, lat=req.donor_lat, lon=req.donor_lon, actions=[{"action_type": "PICKUP", "request_id": req.request_id, "quantity_kg": req.quantity_kg}]),
                RouteStop(node_id=req.recipient_id, stop_name=req.recipient_name, stop_type=StopType.DELIVERY, lat=req.recipient_lat, lon=req.recipient_lon, actions=[{"action_type": "DELIVERY", "request_id": req.request_id, "quantity_kg": req.quantity_kg}]),
                RouteStop(node_id="DEPOT_01", stop_name="Depot", stop_type=StopType.DEPOT, lat=12.823, lon=80.0442)
            ]
        )
        is_feas, reasons = validate_route_constraints(overload_route, small_veh, req_dict, self.pe)
        self.assertFalse(is_feas)
        self.assertTrue(any("exceeds vehicle capacity" in r for r in reasons))

    def test_perishability_guardrail(self):
        """Verify delivery past remaining shelf life is rejected as infeasible."""
        veh = self.fleet[0]
        # Food with ultra short shelf life: 1.0 hour (60 min)
        # Safety buffer is 60 min, so required safe arrival is at 0 minutes, which is impossible if transit > 0
        urgent_req = ShipmentRequest(
            request_id="REQ_URGENT",
            donor_id="DON_01",
            donor_name="SRM Cafeteria",
            donor_lat=12.8242,
            donor_lon=80.0458,
            recipient_id="REC_01", # Chengalpattu (~16 km away)
            recipient_name="Anbagam Care Home",
            recipient_lat=12.7001,
            recipient_lon=79.9864,
            food_category="Cooked_Meals",
            quantity_kg=40.0,
            remaining_shelf_life_hours=1.2, # 72 min total, buffer is 60 min -> max handover = 12 min
            mandatory_safety_buffer_hours=1.0
        )
        # Transit from Depot -> DON_01 -> REC_01 takes > 25 minutes + 15 min service = 40+ min > 12 min
        is_safe, margin, r_desc = self.pe.evaluate_shipment_feasibility(urgent_req, delivery_timestamp_min=45.0, service_duration_min=15.0)
        self.assertFalse(is_safe)
        self.assertLess(margin, self.pe.mandatory_safety_buffer_min)

    def test_pa_vrp_algorithm_execution(self):
        """Verify Proposed PA-VRP solver produces valid, constraint-satisfying plan."""
        engine = PerishabilityAwareRoutingEngine(distance_manager=self.dm)
        plan = engine.solve("PLAN_TEST_PAVRP", self.sample_requests, self.fleet)

        self.assertIsInstance(plan, RoutingPlan)
        self.assertEqual(plan.algorithm, "PA-VRP (Perishability-Aware)")
        self.assertGreater(plan.completion_rate_pct, 0.0)
        self.assertEqual(plan.perishability_violations, 0)
        self.assertEqual(plan.capacity_violations, 0)
        self.assertEqual(plan.precedence_violations, 0)

        for route in plan.routes:
            self.assertTrue(route.is_feasible)
            self.assertEqual(route.stops[0].node_id, "DEPOT_01")
            self.assertEqual(route.stops[-1].node_id, "DEPOT_01")

    def test_baselines_execution(self):
        """Verify Nearest Neighbour and Clarke-Wright baselines run and return valid plans."""
        plan_nn = solve_nearest_neighbour_routing("PLAN_NN", self.sample_requests, self.fleet, self.dm)
        self.assertIsInstance(plan_nn, RoutingPlan)
        self.assertGreaterEqual(plan_nn.completion_rate_pct, 0.0)

        plan_cw = solve_clarke_wright_routing("PLAN_CW", self.sample_requests, self.fleet, self.dm)
        self.assertIsInstance(plan_cw, RoutingPlan)
        self.assertGreaterEqual(plan_cw.completion_rate_pct, 0.0)

    def test_chennai_road_network_and_disruption(self):
        """Verify NetworkX graph representation and disruption detours."""
        net = ChennaiRoadNetwork(distance_manager=self.dm)
        self.assertIn("DEPOT_01", net.graph.nodes)
        self.assertIn("DON_01", net.graph.nodes)

        base_dist = net.get_shortest_path_distance("DON_01", "REC_01")
        self.assertLess(base_dist, 100.0)

        # Apply disruption: block direct link
        net.apply_disruption([("DON_01", "REC_01")])
        detour_dist = net.get_shortest_path_distance("DON_01", "REC_01")
        self.assertGreater(detour_dist, base_dist)

        # Restore
        net.restore_network()
        restored_dist = net.get_shortest_path_distance("DON_01", "REC_01")
        self.assertAlmostEqual(base_dist, restored_dist, places=2)

    def test_paps_bridge_and_integrated_pipeline(self):
        """Verify full end-to-end PAPS 2.0 -> Vehicle Routing pipeline."""
        donations = [
            Donation(
                donation_id="DON_TEST_01",
                donor_id="DON_01",
                donor_name="SRM Cafeteria",
                donor_lat=12.8242,
                donor_lon=80.0458,
                food_category=FoodCategory.COOKED_MEALS,
                dietary_type=DietaryType.VEGETARIAN,
                quantity_kg=120.0,
                remaining_shelf_life_hours=4.0
            ),
            Donation(
                donation_id="DON_TEST_02",
                donor_id="DON_04",
                donor_name="Guduvanchery Diner",
                donor_lat=12.8435,
                donor_lon=80.0612,
                food_category=FoodCategory.COOKED_MEALS,
                dietary_type=DietaryType.VEGETARIAN,
                quantity_kg=80.0,
                remaining_shelf_life_hours=3.5
            )
        ]

        ngos = [
            NGO(
                ngo_id="REC_01",
                name="Anbagam Rehabilitation Care",
                lat=12.7001,
                lon=79.9864,
                daily_demand_kg=100.0,
                storage_capacity_kg=150.0,
                vulnerability_weight=1.8
            ),
            NGO(
                ngo_id="REC_02",
                name="Guduvanchery Child Welfare Mission",
                lat=12.847,
                lon=80.065,
                daily_demand_kg=80.0,
                storage_capacity_kg=120.0,
                vulnerability_weight=1.9
            )
        ]

        alloc_res, route_plan = run_integrated_paps_to_routing_pipeline(
            donations, ngos, routing_algorithm="PA-VRP", num_vehicles=2, vehicle_capacity_kg=250.0
        )

        self.assertIsInstance(alloc_res, AllocationCycleResult)
        self.assertGreater(alloc_res.total_allocated_kg, 0.0)
        self.assertIsInstance(route_plan, RoutingPlan)
        self.assertGreater(route_plan.total_delivered_kg, 0.0)
        self.assertEqual(route_plan.perishability_violations, 0)


if __name__ == "__main__":
    unittest.main()
