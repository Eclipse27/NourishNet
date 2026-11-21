"""
NourishNet Phase C: Comprehensive Geospatial Vehicle Routing Experiments.
Executes:
1. 7 Mandatory Operational Scenarios across Nearest Neighbour, Clarke-Wright, and PA-VRP.
2. Multi-seed Evaluation across 10 random seeds.
3. Sensitivity Analysis (vehicle capacity, safety buffer).
4. Ablation Study of PA-VRP architectural components.
5. Generation of 6 publication-ready 300 DPI figures for IEEE paper.
"""

import os
import sys
import copy
import time
import json
import random
from typing import Tuple, List, Optional, Dict
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.routing.models import ShipmentRequest, Vehicle, RoutingPlan, StopType
from src.routing.distance_matrix import DistanceMatrixManager
from src.routing.network import ChennaiRoadNetwork
from src.routing.perishability import PerishabilityEvaluator
from src.routing.baselines import solve_nearest_neighbour_routing, solve_clarke_wright_routing
from src.routing.engine import PerishabilityAwareRoutingEngine
from src.routing.interface import (
    load_node_lookup,
    create_default_vehicle_fleet,
    bridge_paps_to_routing_requests,
    run_integrated_paps_to_routing_pipeline
)
from src.allocation.models import Donation, NGO, FoodCategory, DietaryType


def set_seed(seed: int = 42):
    """Set deterministic seeds for reproducibility."""
    random.seed(seed)
    np.random.seed(seed)


class DisruptedDistanceMatrixManager(DistanceMatrixManager):
    """Distance manager that reflects dynamic road disruption detours."""
    def __init__(self, road_network: ChennaiRoadNetwork):
        super().__init__()
        self.net = road_network

    def get_distance_km(self, origin: str, destination: str) -> float:
        if origin == destination:
            return 0.0
        return self.net.get_shortest_path_distance(origin, destination)

    def get_duration_min(self, origin: str, destination: str) -> float:
        if origin == destination:
            return 0.0
        return self.net.get_shortest_path_duration(origin, destination)


def generate_scenario_requests(scenario_num: int, seed: int = 42) -> Tuple[List[ShipmentRequest], List[Vehicle], Optional[DisruptedDistanceMatrixManager]]:
    """
    Generate realistic shipment requests and vehicle fleet for the 7 mandatory scenarios.
    """
    set_seed(seed)
    node_lookup = load_node_lookup()
    dm = DistanceMatrixManager()
    disrupted_dm = None

    if scenario_num == 1:
        # Scenario 1: Normal Operations (moderate supply & demand along GST road)
        # 4 vehicles, 250kg capacity, 6 balanced requests
        fleet = create_default_vehicle_fleet(num_vehicles=4, vehicle_capacity_kg=250.0)
        reqs = [
            ShipmentRequest("S1_REQ_01", "DON_01", node_lookup["DON_01"]["name"], node_lookup["DON_01"]["lat"], node_lookup["DON_01"]["lon"], "REC_07", node_lookup["REC_07"]["name"], node_lookup["REC_07"]["lat"], node_lookup["REC_07"]["lon"], "Cooked_Meals", 60.0, 4.0),
            ShipmentRequest("S1_REQ_02", "DON_02", node_lookup["DON_02"]["name"], node_lookup["DON_02"]["lat"], node_lookup["DON_02"]["lon"], "REC_02", node_lookup["REC_02"]["name"], node_lookup["REC_02"]["lat"], node_lookup["REC_02"]["lon"], "Cooked_Meals", 50.0, 3.5),
            ShipmentRequest("S1_REQ_03", "DON_03", node_lookup["DON_03"]["name"], node_lookup["DON_03"]["lat"], node_lookup["DON_03"]["lon"], "REC_03", node_lookup["REC_03"]["name"], node_lookup["REC_03"]["lat"], node_lookup["REC_03"]["lon"], "Cooked_Meals", 80.0, 4.5),
            ShipmentRequest("S1_REQ_04", "DON_04", node_lookup["DON_04"]["name"], node_lookup["DON_04"]["lat"], node_lookup["DON_04"]["lon"], "REC_04", node_lookup["REC_04"]["name"], node_lookup["REC_04"]["lat"], node_lookup["REC_04"]["lon"], "Bakery_Pastry", 70.0, 12.0),
            ShipmentRequest("S1_REQ_05", "DON_05", node_lookup["DON_05"]["name"], node_lookup["DON_05"]["lat"], node_lookup["DON_05"]["lon"], "REC_05", node_lookup["REC_05"]["name"], node_lookup["REC_05"]["lat"], node_lookup["REC_05"]["lon"], "Cooked_Meals", 90.0, 3.0),
            ShipmentRequest("S1_REQ_06", "DON_06", node_lookup["DON_06"]["name"], node_lookup["DON_06"]["lat"], node_lookup["DON_06"]["lon"], "REC_01", node_lookup["REC_01"]["name"], node_lookup["REC_01"]["lat"], node_lookup["REC_01"]["lon"], "Fresh_Produce", 85.0, 24.0),
        ]

    elif scenario_num == 2:
        # Scenario 2: Severe Supply & Vehicle Constraints
        # High demand / donation volumes, only 2 vehicles of limited capacity (180kg)
        fleet = create_default_vehicle_fleet(num_vehicles=2, vehicle_capacity_kg=180.0)
        reqs = [
            ShipmentRequest("S2_REQ_01", "DON_01", node_lookup["DON_01"]["name"], node_lookup["DON_01"]["lat"], node_lookup["DON_01"]["lon"], "REC_07", node_lookup["REC_07"]["name"], node_lookup["REC_07"]["lat"], node_lookup["REC_07"]["lon"], "Cooked_Meals", 120.0, 3.5),
            ShipmentRequest("S2_REQ_02", "DON_03", node_lookup["DON_03"]["name"], node_lookup["DON_03"]["lat"], node_lookup["DON_03"]["lon"], "REC_02", node_lookup["REC_02"]["name"], node_lookup["REC_02"]["lat"], node_lookup["REC_02"]["lon"], "Cooked_Meals", 140.0, 3.0),
            ShipmentRequest("S2_REQ_03", "DON_05", node_lookup["DON_05"]["name"], node_lookup["DON_05"]["lat"], node_lookup["DON_05"]["lon"], "REC_03", node_lookup["REC_03"]["name"], node_lookup["REC_03"]["lat"], node_lookup["REC_03"]["lon"], "Cooked_Meals", 110.0, 4.0),
            ShipmentRequest("S2_REQ_04", "DON_06", node_lookup["DON_06"]["name"], node_lookup["DON_06"]["lat"], node_lookup["DON_06"]["lon"], "REC_06", node_lookup["REC_06"]["name"], node_lookup["REC_06"]["lat"], node_lookup["REC_06"]["lon"], "Cooked_Meals", 130.0, 3.2),
            ShipmentRequest("S2_REQ_05", "DON_07", node_lookup["DON_07"]["name"], node_lookup["DON_07"]["lat"], node_lookup["DON_07"]["lon"], "REC_04", node_lookup["REC_04"]["name"], node_lookup["REC_04"]["lat"], node_lookup["REC_04"]["lon"], "Dairy_Paneer", 95.0, 8.0),
            ShipmentRequest("S2_REQ_06", "DON_08", node_lookup["DON_08"]["name"], node_lookup["DON_08"]["lat"], node_lookup["DON_08"]["lon"], "REC_05", node_lookup["REC_05"]["name"], node_lookup["REC_05"]["lat"], node_lookup["REC_05"]["lon"], "Cooked_Meals", 150.0, 2.8),
        ]

    elif scenario_num == 3:
        # Scenario 3: Perishability Stress
        # Cooked hot meals with ultra-short RSL (2.0h to 2.8h), 4 vehicles of 250kg
        fleet = create_default_vehicle_fleet(num_vehicles=4, vehicle_capacity_kg=250.0)
        reqs = [
            ShipmentRequest("S3_REQ_01", "DON_01", node_lookup["DON_01"]["name"], node_lookup["DON_01"]["lat"], node_lookup["DON_01"]["lon"], "REC_07", node_lookup["REC_07"]["name"], node_lookup["REC_07"]["lat"], node_lookup["REC_07"]["lon"], "Cooked_Meals", 55.0, 2.2),
            ShipmentRequest("S3_REQ_02", "DON_02", node_lookup["DON_02"]["name"], node_lookup["DON_02"]["lat"], node_lookup["DON_02"]["lon"], "REC_02", node_lookup["REC_02"]["name"], node_lookup["REC_02"]["lat"], node_lookup["REC_02"]["lon"], "Cooked_Meals", 65.0, 2.0),
            ShipmentRequest("S3_REQ_03", "DON_03", node_lookup["DON_03"]["name"], node_lookup["DON_03"]["lat"], node_lookup["DON_03"]["lon"], "REC_03", node_lookup["REC_03"]["name"], node_lookup["REC_03"]["lat"], node_lookup["REC_03"]["lon"], "Cooked_Meals", 75.0, 2.4),
            ShipmentRequest("S3_REQ_04", "DON_04", node_lookup["DON_04"]["name"], node_lookup["DON_04"]["lat"], node_lookup["DON_04"]["lon"], "REC_04", node_lookup["REC_04"]["name"], node_lookup["REC_04"]["lat"], node_lookup["REC_04"]["lon"], "Cooked_Meals", 60.0, 2.1),
            ShipmentRequest("S3_REQ_05", "DON_05", node_lookup["DON_05"]["name"], node_lookup["DON_05"]["lat"], node_lookup["DON_05"]["lon"], "REC_05", node_lookup["REC_05"]["name"], node_lookup["REC_05"]["lat"], node_lookup["REC_05"]["lon"], "Cooked_Meals", 80.0, 2.5),
            ShipmentRequest("S3_REQ_06", "DON_08", node_lookup["DON_08"]["name"], node_lookup["DON_08"]["lat"], node_lookup["DON_08"]["lon"], "REC_08", node_lookup["REC_08"]["name"], node_lookup["REC_08"]["lat"], node_lookup["REC_08"]["lon"], "Cooked_Meals", 70.0, 2.3),
        ]

    elif scenario_num == 4:
        # Scenario 4: Geographic Dispersion
        # Distal locations across entire 30+ km corridor (Chengalpattu in south to St. Thomas Mount in north)
        fleet = create_default_vehicle_fleet(num_vehicles=4, vehicle_capacity_kg=250.0)
        reqs = [
            ShipmentRequest("S4_REQ_01", "DON_06", node_lookup["DON_06"]["name"], node_lookup["DON_06"]["lat"], node_lookup["DON_06"]["lon"], "REC_01", node_lookup["REC_01"]["name"], node_lookup["REC_01"]["lat"], node_lookup["REC_01"]["lon"], "Cooked_Meals", 70.0, 4.0),
            ShipmentRequest("S4_REQ_02", "DON_01", node_lookup["DON_01"]["name"], node_lookup["DON_01"]["lat"], node_lookup["DON_01"]["lon"], "REC_06", node_lookup["REC_06"]["name"], node_lookup["REC_06"]["lat"], node_lookup["REC_06"]["lon"], "Dairy_Paneer", 60.0, 6.0),
            ShipmentRequest("S4_REQ_03", "DON_05", node_lookup["DON_05"]["name"], node_lookup["DON_05"]["lat"], node_lookup["DON_05"]["lon"], "REC_08", node_lookup["REC_08"]["name"], node_lookup["REC_08"]["lat"], node_lookup["REC_08"]["lon"], "Cooked_Meals", 80.0, 3.8),
            ShipmentRequest("S4_REQ_04", "DON_08", node_lookup["DON_08"]["name"], node_lookup["DON_08"]["lat"], node_lookup["DON_08"]["lon"], "REC_05", node_lookup["REC_05"]["name"], node_lookup["REC_05"]["lat"], node_lookup["REC_05"]["lon"], "Bakery_Pastry", 90.0, 14.0),
            ShipmentRequest("S4_REQ_05", "DON_04", node_lookup["DON_04"]["name"], node_lookup["DON_04"]["lat"], node_lookup["DON_04"]["lon"], "REC_03", node_lookup["REC_03"]["name"], node_lookup["REC_03"]["lat"], node_lookup["REC_03"]["lon"], "Cooked_Meals", 75.0, 4.2),
            ShipmentRequest("S4_REQ_06", "DON_02", node_lookup["DON_02"]["name"], node_lookup["DON_02"]["lat"], node_lookup["DON_02"]["lon"], "REC_01", node_lookup["REC_01"]["name"], node_lookup["REC_01"]["lat"], node_lookup["REC_01"]["lon"], "Packaged_Pantry", 100.0, 72.0),
        ]

    elif scenario_num == 5:
        # Scenario 5: High Demand & Multiple Pickups (consolidation pressure across all 8 donors)
        fleet = create_default_vehicle_fleet(num_vehicles=4, vehicle_capacity_kg=250.0)
        reqs = [
            ShipmentRequest("S5_REQ_01", "DON_01", node_lookup["DON_01"]["name"], node_lookup["DON_01"]["lat"], node_lookup["DON_01"]["lon"], "REC_07", node_lookup["REC_07"]["name"], node_lookup["REC_07"]["lat"], node_lookup["REC_07"]["lon"], "Cooked_Meals", 40.0, 4.0),
            ShipmentRequest("S5_REQ_02", "DON_02", node_lookup["DON_02"]["name"], node_lookup["DON_02"]["lat"], node_lookup["DON_02"]["lon"], "REC_02", node_lookup["REC_02"]["name"], node_lookup["REC_02"]["lat"], node_lookup["REC_02"]["lon"], "Cooked_Meals", 35.0, 3.5),
            ShipmentRequest("S5_REQ_03", "DON_03", node_lookup["DON_03"]["name"], node_lookup["DON_03"]["lat"], node_lookup["DON_03"]["lon"], "REC_03", node_lookup["REC_03"]["name"], node_lookup["REC_03"]["lat"], node_lookup["REC_03"]["lon"], "Cooked_Meals", 55.0, 4.5),
            ShipmentRequest("S5_REQ_04", "DON_04", node_lookup["DON_04"]["name"], node_lookup["DON_04"]["lat"], node_lookup["DON_04"]["lon"], "REC_04", node_lookup["REC_04"]["name"], node_lookup["REC_04"]["lat"], node_lookup["REC_04"]["lon"], "Cooked_Meals", 50.0, 3.8),
            ShipmentRequest("S5_REQ_05", "DON_05", node_lookup["DON_05"]["name"], node_lookup["DON_05"]["lat"], node_lookup["DON_05"]["lon"], "REC_05", node_lookup["REC_05"]["name"], node_lookup["REC_05"]["lat"], node_lookup["REC_05"]["lon"], "Cooked_Meals", 60.0, 3.2),
            ShipmentRequest("S5_REQ_06", "DON_06", node_lookup["DON_06"]["name"], node_lookup["DON_06"]["lat"], node_lookup["DON_06"]["lon"], "REC_06", node_lookup["REC_06"]["name"], node_lookup["REC_06"]["lat"], node_lookup["REC_06"]["lon"], "Dairy_Paneer", 45.0, 6.0),
            ShipmentRequest("S5_REQ_07", "DON_07", node_lookup["DON_07"]["name"], node_lookup["DON_07"]["lat"], node_lookup["DON_07"]["lon"], "REC_02", node_lookup["REC_02"]["name"], node_lookup["REC_02"]["lat"], node_lookup["REC_02"]["lon"], "Fresh_Produce", 50.0, 18.0),
            ShipmentRequest("S5_REQ_08", "DON_08", node_lookup["DON_08"]["name"], node_lookup["DON_08"]["lat"], node_lookup["DON_08"]["lon"], "REC_08", node_lookup["REC_08"]["name"], node_lookup["REC_08"]["lat"], node_lookup["REC_08"]["lon"], "Cooked_Meals", 65.0, 3.0),
        ]

    elif scenario_num == 6:
        # Scenario 6: Road-Network Disruption
        # Key arterial segment on GST road disrupted between Guduvanchery (DON_04) and Vandalur (DON_07)
        net = ChennaiRoadNetwork(distance_manager=dm)
        # Apply 25 km detour penalty on Guduvanchery-Vandalur artery
        net.apply_disruption([
            ("DON_04", "DON_07"), ("DON_07", "DON_04"),
            ("DON_04", "REC_03"), ("REC_03", "DON_04")
        ])
        disrupted_dm = DisruptedDistanceMatrixManager(net)

        fleet = create_default_vehicle_fleet(num_vehicles=4, vehicle_capacity_kg=250.0)
        reqs = [
            ShipmentRequest("S6_REQ_01", "DON_01", node_lookup["DON_01"]["name"], node_lookup["DON_01"]["lat"], node_lookup["DON_01"]["lon"], "REC_07", node_lookup["REC_07"]["name"], node_lookup["REC_07"]["lat"], node_lookup["REC_07"]["lon"], "Cooked_Meals", 60.0, 4.0),
            ShipmentRequest("S6_REQ_02", "DON_04", node_lookup["DON_04"]["name"], node_lookup["DON_04"]["lat"], node_lookup["DON_04"]["lon"], "REC_03", node_lookup["REC_03"]["name"], node_lookup["REC_03"]["lat"], node_lookup["REC_03"]["lon"], "Cooked_Meals", 70.0, 3.5),
            ShipmentRequest("S6_REQ_03", "DON_07", node_lookup["DON_07"]["name"], node_lookup["DON_07"]["lat"], node_lookup["DON_07"]["lon"], "REC_04", node_lookup["REC_04"]["name"], node_lookup["REC_04"]["lat"], node_lookup["REC_04"]["lon"], "Cooked_Meals", 65.0, 3.2),
            ShipmentRequest("S6_REQ_04", "DON_05", node_lookup["DON_05"]["name"], node_lookup["DON_05"]["lat"], node_lookup["DON_05"]["lon"], "REC_05", node_lookup["REC_05"]["name"], node_lookup["REC_05"]["lat"], node_lookup["REC_05"]["lon"], "Cooked_Meals", 80.0, 3.8),
            ShipmentRequest("S6_REQ_05", "DON_03", node_lookup["DON_03"]["name"], node_lookup["DON_03"]["lat"], node_lookup["DON_03"]["lon"], "REC_02", node_lookup["REC_02"]["name"], node_lookup["REC_02"]["lat"], node_lookup["REC_02"]["lon"], "Cooked_Meals", 75.0, 4.0),
            ShipmentRequest("S6_REQ_06", "DON_06", node_lookup["DON_06"]["name"], node_lookup["DON_06"]["lat"], node_lookup["DON_06"]["lon"], "REC_06", node_lookup["REC_06"]["name"], node_lookup["REC_06"]["lat"], node_lookup["REC_06"]["lon"], "Dairy_Paneer", 50.0, 6.0),
        ]

    elif scenario_num == 7:
        # Scenario 7: Integrated PAPS 2.0 to Routing
        # Real donations and NGO requirements fed into PAPS 2.0 engine first
        fleet = create_default_vehicle_fleet(num_vehicles=4, vehicle_capacity_kg=250.0)
        donations = [
            Donation("DON_PAPS_01", "DON_01", "SRM Tech Park Food Court", 12.8242, 80.0458, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 100.0, 3.5),
            Donation("DON_PAPS_02", "DON_03", "Potheri Grand Banquet", 12.8278, 80.0490, FoodCategory.COOKED_MEALS, DietaryType.NON_VEGETARIAN, 120.0, 3.8),
            Donation("DON_PAPS_03", "DON_04", "Guduvanchery Diner", 12.8435, 80.0612, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 90.0, 3.0),
            Donation("DON_PAPS_04", "DON_05", "Tambaram Convention Center", 12.9249, 80.1280, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 130.0, 4.2),
            Donation("DON_PAPS_05", "DON_07", "Vandalur Restaurant Cluster", 12.8912, 80.0815, FoodCategory.DAIRY_PANEER, DietaryType.VEGETARIAN, 70.0, 6.0),
            Donation("DON_PAPS_06", "DON_08", "Chromepet Event Pavilion", 12.9516, 80.1408, FoodCategory.BAKERY_PASTRY, DietaryType.VEGETARIAN, 85.0, 16.0),
        ]
        ngos = [
            NGO("REC_01", "Anbagam Rehabilitation", 12.7001, 79.9864, 80.0, 150.0, vulnerability_weight=1.8),
            NGO("REC_02", "Guduvanchery Child Shelter", 12.8470, 80.0650, 90.0, 120.0, vulnerability_weight=1.9),
            NGO("REC_03", "Udavum Karangal Center", 12.9150, 80.1120, 110.0, 220.0, vulnerability_weight=2.0),
            NGO("REC_04", "Tambaram Senior Home", 12.9310, 80.1340, 75.0, 110.0, vulnerability_weight=1.7),
            NGO("REC_05", "Pallavaram Migrant Shelter", 12.9675, 80.1500, 120.0, 260.0, vulnerability_weight=1.9),
            NGO("REC_07", "Kattankulathur Relief Society", 12.8180, 80.0380, 60.0, 140.0, vulnerability_weight=1.5),
            NGO("REC_08", "St. Thomas Mount Kitchen", 13.0038, 80.1942, 100.0, 320.0, vulnerability_weight=2.0),
        ]
        alloc_res, _ = run_integrated_paps_to_routing_pipeline(donations, ngos, routing_algorithm="PA-VRP")
        reqs = bridge_paps_to_routing_requests(alloc_res)

    else:
        raise ValueError(f"Invalid scenario number: {scenario_num}")

    return reqs, fleet, disrupted_dm


def run_single_scenario_benchmark(
    scenario_id: str,
    scenario_name: str,
    reqs: List[ShipmentRequest],
    fleet: List[Vehicle],
    dm: DistanceMatrixManager
) -> List[Dict]:
    """Execute Nearest Neighbour, Clarke-Wright, and PA-VRP on a single scenario."""
    results = []

    # 1. Nearest Neighbour Greedy
    plan_nn = solve_nearest_neighbour_routing(f"PLAN_NN_{scenario_id}", reqs, fleet, distance_manager=dm)
    results.append({
        "scenario_id": scenario_id,
        "scenario_name": scenario_name,
        "algorithm": "Nearest Neighbour (Greedy)",
        "total_distance_km": plan_nn.total_distance_km,
        "total_duration_min": plan_nn.total_duration_min,
        "total_vehicles_used": plan_nn.total_vehicles_used,
        "total_stops_count": plan_nn.total_stops_count,
        "total_allocated_kg": plan_nn.total_allocated_kg,
        "total_delivered_kg": plan_nn.total_delivered_kg,
        "total_unserved_kg": plan_nn.total_unserved_kg,
        "completion_rate_pct": plan_nn.completion_rate_pct,
        "capacity_utilization_pct": plan_nn.capacity_utilization_pct,
        "expiry_risk_exposure_pct": plan_nn.expiry_risk_exposure_pct,
        "perishability_violations": plan_nn.perishability_violations,
        "capacity_violations": plan_nn.capacity_violations,
        "precedence_violations": plan_nn.precedence_violations,
        "runtime_seconds": plan_nn.runtime_seconds
    })

    # 2. Clarke-Wright Savings
    plan_cw = solve_clarke_wright_routing(f"PLAN_CW_{scenario_id}", reqs, fleet, distance_manager=dm)
    results.append({
        "scenario_id": scenario_id,
        "scenario_name": scenario_name,
        "algorithm": "Clarke-Wright Savings",
        "total_distance_km": plan_cw.total_distance_km,
        "total_duration_min": plan_cw.total_duration_min,
        "total_vehicles_used": plan_cw.total_vehicles_used,
        "total_stops_count": plan_cw.total_stops_count,
        "total_allocated_kg": plan_cw.total_allocated_kg,
        "total_delivered_kg": plan_cw.total_delivered_kg,
        "total_unserved_kg": plan_cw.total_unserved_kg,
        "completion_rate_pct": plan_cw.completion_rate_pct,
        "capacity_utilization_pct": plan_cw.capacity_utilization_pct,
        "expiry_risk_exposure_pct": plan_cw.expiry_risk_exposure_pct,
        "perishability_violations": plan_cw.perishability_violations,
        "capacity_violations": plan_cw.capacity_violations,
        "precedence_violations": plan_cw.precedence_violations,
        "runtime_seconds": plan_cw.runtime_seconds
    })

    # 3. Proposed PA-VRP
    engine_pavrp = PerishabilityAwareRoutingEngine(distance_manager=dm)
    plan_pavrp = engine_pavrp.solve(f"PLAN_PAVRP_{scenario_id}", reqs, fleet)
    results.append({
        "scenario_id": scenario_id,
        "scenario_name": scenario_name,
        "algorithm": "PA-VRP (Proposed)",
        "total_distance_km": plan_pavrp.total_distance_km,
        "total_duration_min": plan_pavrp.total_duration_min,
        "total_vehicles_used": plan_pavrp.total_vehicles_used,
        "total_stops_count": plan_pavrp.total_stops_count,
        "total_allocated_kg": plan_pavrp.total_allocated_kg,
        "total_delivered_kg": plan_pavrp.total_delivered_kg,
        "total_unserved_kg": plan_pavrp.total_unserved_kg,
        "completion_rate_pct": plan_pavrp.completion_rate_pct,
        "capacity_utilization_pct": plan_pavrp.capacity_utilization_pct,
        "expiry_risk_exposure_pct": plan_pavrp.expiry_risk_exposure_pct,
        "perishability_violations": plan_pavrp.perishability_violations,
        "capacity_violations": plan_pavrp.capacity_violations,
        "precedence_violations": plan_pavrp.precedence_violations,
        "runtime_seconds": plan_pavrp.runtime_seconds
    })

    return results


def run_all_seven_scenarios() -> pd.DataFrame:
    """Execute all 7 operational scenarios and return results DataFrame."""
    scenario_meta = [
        (1, "Scenario 1: Normal Operations"),
        (2, "Scenario 2: Severe Supply & Vehicle Constraints"),
        (3, "Scenario 3: Perishability Stress"),
        (4, "Scenario 4: Geographic Dispersion"),
        (5, "Scenario 5: High Demand & Multiple Pickups"),
        (6, "Scenario 6: Road-Network Disruption"),
        (7, "Scenario 7: Integrated PAPS 2.0 to Routing")
    ]

    all_records = []
    base_dm = DistanceMatrixManager()

    for s_num, s_name in scenario_meta:
        reqs, fleet, custom_dm = generate_scenario_requests(s_num, seed=42)
        active_dm = custom_dm if custom_dm is not None else base_dm
        scenario_results = run_single_scenario_benchmark(f"SCENARIO_{s_num:02d}", s_name, reqs, fleet, active_dm)
        all_records.extend(scenario_results)

        if s_num == 7:
            # Save granular request-level audit for integrated PAPS to routing
            engine_pavrp = PerishabilityAwareRoutingEngine(distance_manager=active_dm)
            plan_integrated = engine_pavrp.solve("PLAN_INTEGRATED_AUDIT", reqs, fleet)
            audit_rows = []
            all_resolved_reqs = plan_integrated.served_requests + plan_integrated.unserved_requests
            for r in all_resolved_reqs:
                audit_rows.append({
                    "request_id": r.request_id,
                    "donor_id": r.donor_id,
                    "donor_name": r.donor_name,
                    "recipient_id": r.recipient_id,
                    "recipient_name": r.recipient_name,
                    "food_category": r.food_category,
                    "quantity_kg": r.quantity_kg,
                    "remaining_shelf_life_hours": r.remaining_shelf_life_hours,
                    "is_served": r.is_served,
                    "assigned_vehicle_id": r.assigned_vehicle_id or "NONE",
                    "remaining_margin_min": r.remaining_margin_min if r.remaining_margin_min is not None else -1.0,
                    "infeasibility_reason": r.infeasibility_reason if not r.is_served else "Feasible"
                })
            df_int = pd.DataFrame(audit_rows)
            int_csv = "results/phase_c/csv/phase_c_integrated_paps_routing.csv"
            df_int.to_csv(int_csv, index=False)
            print(f"Saved integrated PAPS-to-routing request audit ({len(df_int)} rows) to {int_csv}")

    df = pd.DataFrame(all_records)
    out_csv = "results/phase_c/csv/phase_c_scenario_comparison.csv"
    df.to_csv(out_csv, index=False)
    print(f"Saved scenario comparison ({len(df)} rows) to {out_csv}")
    return df


def run_multiseed_evaluation(seeds: List[int] = [42, 101, 202, 303, 404, 505, 606, 707, 808, 909]) -> pd.DataFrame:
    """Run multi-seed evaluation across 10 random seeds."""
    dm = DistanceMatrixManager()
    records = []

    for seed in seeds:
        # Generate varied requests under seed
        reqs, fleet, _ = generate_scenario_requests(1, seed=seed)
        # Apply stochastic variations to quantities and shelf lives
        rng = np.random.RandomState(seed)
        for r in reqs:
            r.quantity_kg = round(float(np.clip(r.quantity_kg * rng.uniform(0.85, 1.15), 20.0, 200.0)), 1)
            r.remaining_shelf_life_hours = round(float(np.clip(r.remaining_shelf_life_hours * rng.uniform(0.8, 1.2), 1.8, 12.0)), 2)

        res = run_single_scenario_benchmark(f"SEED_{seed}", f"Seed {seed}", reqs, fleet, dm)
        for r in res:
            r["seed"] = seed
            records.append(r)

    df = pd.DataFrame(records)
    out_csv = "results/phase_c/csv/phase_c_multiseed_evaluation.csv"
    df.to_csv(out_csv, index=False)
    print(f"Saved multi-seed evaluation ({len(df)} rows) to {out_csv}")
    return df


def run_sensitivity_and_ablation() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Run vehicle capacity sensitivity, buffer sensitivity, and ablation study."""
    dm = DistanceMatrixManager()
    reqs_base, _, _ = generate_scenario_requests(1, seed=42)

    # 1. Capacity Sensitivity
    cap_records = []
    capacities = [150.0, 200.0, 250.0, 350.0, 500.0]
    for cap in capacities:
        fleet = create_default_vehicle_fleet(num_vehicles=4, vehicle_capacity_kg=cap)
        for algo_name, algo_fn in [
            ("Nearest Neighbour", lambda r, f: solve_nearest_neighbour_routing("PLAN_SENS", r, f, dm)),
            ("Clarke-Wright", lambda r, f: solve_clarke_wright_routing("PLAN_SENS", r, f, dm)),
            ("PA-VRP (Proposed)", lambda r, f: PerishabilityAwareRoutingEngine(distance_manager=dm).solve("PLAN_SENS", r, f))
        ]:
            plan = algo_fn(copy.deepcopy(reqs_base), copy.deepcopy(fleet))
            cap_records.append({
                "parameter": "vehicle_capacity_kg",
                "param_value": cap,
                "algorithm": algo_name,
                "total_distance_km": plan.total_distance_km,
                "total_duration_min": plan.total_duration_min,
                "vehicles_used": plan.total_vehicles_used,
                "completion_rate_pct": plan.completion_rate_pct,
                "capacity_utilization_pct": plan.capacity_utilization_pct,
                "expiry_risk_pct": plan.expiry_risk_exposure_pct
            })

    # 2. Safety Buffer Sensitivity
    buffers = [30.0, 60.0, 90.0, 120.0]
    for buf in buffers:
        fleet = create_default_vehicle_fleet(num_vehicles=4, vehicle_capacity_kg=250.0)
        engine = PerishabilityAwareRoutingEngine(mandatory_safety_buffer_min=buf, distance_manager=dm)
        plan = engine.solve("PLAN_BUF", copy.deepcopy(reqs_base), copy.deepcopy(fleet))
        cap_records.append({
            "parameter": "safety_buffer_min",
            "param_value": buf,
            "algorithm": "PA-VRP (Proposed)",
            "total_distance_km": plan.total_distance_km,
            "total_duration_min": plan.total_duration_min,
            "vehicles_used": plan.total_vehicles_used,
            "completion_rate_pct": plan.completion_rate_pct,
            "capacity_utilization_pct": plan.capacity_utilization_pct,
            "expiry_risk_pct": plan.expiry_risk_exposure_pct
        })

    df_sens = pd.DataFrame(cap_records)
    sens_csv = "results/phase_c/csv/phase_c_sensitivity_analysis.csv"
    df_sens.to_csv(sens_csv, index=False)
    print(f"Saved sensitivity analysis ({len(df_sens)} rows) to {sens_csv}")

    # 3. Ablation Study
    ablation_records = []
    fleet = create_default_vehicle_fleet(num_vehicles=4, vehicle_capacity_kg=250.0)
    
    # Configuration 1: Full PA-VRP
    eng_full = PerishabilityAwareRoutingEngine(
        weight_distance=1.0, weight_duration=0.5, weight_expiry_risk=2.0, weight_capacity_util=1.5, distance_manager=dm
    )
    p_full = eng_full.solve("ABL_FULL", copy.deepcopy(reqs_base), copy.deepcopy(fleet))
    ablation_records.append({
        "configuration": "PA-VRP Full Model",
        "description": "Urgency Index + Interleaved Insertion + Multi-objective",
        "distance_km": p_full.total_distance_km,
        "duration_min": p_full.total_duration_min,
        "completion_rate_pct": p_full.completion_rate_pct,
        "capacity_util_pct": p_full.capacity_utilization_pct,
        "expiry_risk_pct": p_full.expiry_risk_exposure_pct,
        "perishability_violations": p_full.perishability_violations
    })

    # Configuration 2: Ablation A - No Expiry Risk Penalty (w_risk = 0.0)
    eng_no_risk = PerishabilityAwareRoutingEngine(
        weight_distance=1.0, weight_duration=0.5, weight_expiry_risk=0.0, weight_capacity_util=1.5, distance_manager=dm
    )
    p_no_risk = eng_no_risk.solve("ABL_NO_RISK", copy.deepcopy(reqs_base), copy.deepcopy(fleet))
    ablation_records.append({
        "configuration": "Ablation A: w_risk = 0",
        "description": "Excludes perishability urgency weight from objective",
        "distance_km": p_no_risk.total_distance_km,
        "duration_min": p_no_risk.total_duration_min,
        "completion_rate_pct": p_no_risk.completion_rate_pct,
        "capacity_util_pct": p_no_risk.capacity_utilization_pct,
        "expiry_risk_pct": p_no_risk.expiry_risk_exposure_pct,
        "perishability_violations": p_no_risk.perishability_violations
    })

    # Configuration 3: Ablation B - Distance Only (w_dur = 0, w_risk = 0, w_util = 0)
    eng_dist_only = PerishabilityAwareRoutingEngine(
        weight_distance=1.0, weight_duration=0.0, weight_expiry_risk=0.0, weight_capacity_util=0.0, distance_manager=dm
    )
    p_dist_only = eng_dist_only.solve("ABL_DIST_ONLY", copy.deepcopy(reqs_base), copy.deepcopy(fleet))
    ablation_records.append({
        "configuration": "Ablation B: Distance Only",
        "description": "Pure distance minimization ignoring time and perishability",
        "distance_km": p_dist_only.total_distance_km,
        "duration_min": p_dist_only.total_duration_min,
        "completion_rate_pct": p_dist_only.completion_rate_pct,
        "capacity_util_pct": p_dist_only.capacity_utilization_pct,
        "expiry_risk_pct": p_dist_only.expiry_risk_exposure_pct,
        "perishability_violations": p_dist_only.perishability_violations
    })

    # Configuration 4: Standard Clarke-Wright Baseline
    p_cw = solve_clarke_wright_routing("ABL_CW", copy.deepcopy(reqs_base), copy.deepcopy(fleet), dm)
    ablation_records.append({
        "configuration": "Baseline: Clarke-Wright Savings",
        "description": "Classic tour merging without perishability guardrails",
        "distance_km": p_cw.total_distance_km,
        "duration_min": p_cw.total_duration_min,
        "completion_rate_pct": p_cw.completion_rate_pct,
        "capacity_util_pct": p_cw.capacity_utilization_pct,
        "expiry_risk_pct": p_cw.expiry_risk_exposure_pct,
        "perishability_violations": p_cw.perishability_violations
    })

    df_abl = pd.DataFrame(ablation_records)
    abl_csv = "results/phase_c/csv/phase_c_ablation_study.csv"
    df_abl.to_csv(abl_csv, index=False)
    print(f"Saved ablation study ({len(df_abl)} rows) to {abl_csv}")

    return df_sens, df_abl


def render_all_publication_figures():
    """Render and save 6 publication figures at 300 DPI in IEEE format."""
    os.makedirs("results/phase_c/figures", exist_ok=True)
    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 10,
        "axes.labelsize": 11,
        "axes.titlesize": 12,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 9,
        "figure.titlesize": 13,
        "figure.dpi": 300
    })

    node_df = pd.read_csv("data/processed/chennai_rescue_nodes_clean.csv")
    pairwise_df = pd.read_csv("results/phase_c/matrices/chennai_pairwise_road_network_metrics.csv")
    scenario_df = pd.read_csv("results/phase_c/csv/phase_c_scenario_comparison.csv")
    sens_df = pd.read_csv("results/phase_c/csv/phase_c_sensitivity_analysis.csv")

    # -------------------------------------------------------------
    # Figure 1: Geospatial Road Network Topology & Corridor Map
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.0, 6.0), dpi=300)
    
    # Draw background road connections
    depot = node_df[node_df["node_type"] == "depot"].iloc[0]
    donors = node_df[node_df["node_type"] == "donor"]
    recipients = node_df[node_df["node_type"] == "recipient"]

    # Connect depot to all nodes lightly
    for _, row in node_df.iterrows():
        ax.plot([depot["lon"], row["lon"]], [depot["lat"], row["lat"]], color="#cbd5e1", linewidth=0.8, linestyle="--", zorder=1)

    # Plot Nodes
    ax.scatter(depot["lon"], depot["lat"], color="#b91c1c", s=180, marker="s", edgecolors="black", linewidth=1.5, label="Central Depot (SRM Kattankulathur)", zorder=5)
    ax.scatter(donors["lon"], donors["lat"], color="#2563eb", s=120, marker="o", edgecolors="black", linewidth=1.2, label="Donation Nodes (8 Canteens/Hotels)", zorder=4)
    ax.scatter(recipients["lon"], recipients["lat"], color="#16a34a", s=130, marker="^", edgecolors="black", linewidth=1.2, label="Recipient NGOs (8 Care Shelters)", zorder=4)

    # Label nodes
    for _, row in node_df.iterrows():
        short_id = row["node_id"]
        offset_x = 0.004
        offset_y = 0.002
        if short_id == "REC_01":
            offset_y = -0.008
        ax.text(row["lon"] + offset_x, row["lat"] + offset_y, short_id, fontsize=7.5, weight="bold", color="#1e293b", zorder=6)

    ax.set_title("Chennai GST Road Rescue Corridor: 17-Node Geospatial Topology", fontweight="bold", pad=12)
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.9)
    plt.tight_layout()
    fig1_path = "results/phase_c/figures/fig_phase_c_network_topology.png"
    fig.savefig(fig1_path, dpi=300)
    plt.close(fig)
    print(f"Generated Figure 1: {fig1_path}")

    # -------------------------------------------------------------
    # Figure 2: Haversine vs OpenStreetMap Road Distance & Circuity
    # -------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 4.0), dpi=300)

    # Scatter: Haversine vs Road Distance
    non_diag = pairwise_df[pairwise_df["haversine_distance_km"] > 0.0]
    ax1.scatter(non_diag["haversine_distance_km"], non_diag["road_distance_km"], color="#0284c7", alpha=0.65, edgecolors="none", s=25)
    max_d = max(non_diag["road_distance_km"].max(), non_diag["haversine_distance_km"].max()) + 2
    ax1.plot([0, max_d], [0, max_d], color="#dc2626", linestyle="--", label="Ideal 1:1 Line (Circuity = 1.0)", linewidth=1.2)
    ax1.set_title("Haversine vs. OSRM Road Distance", fontweight="bold", fontsize=10.5)
    ax1.set_xlabel("Straight-Line Haversine Distance (km)")
    ax1.set_ylabel("Actual Road Network Distance (km)")
    ax1.set_xlim(0, max_d)
    ax1.set_ylim(0, max_d)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(loc="upper left")

    # Histogram: Circuity Factor Distribution
    ax2.hist(non_diag["circuity_factor"], bins=25, color="#0d9488", edgecolor="white", alpha=0.85)
    ax2.axvline(non_diag["circuity_factor"].mean(), color="#b91c1c", linestyle="--", linewidth=1.5, label=f"Mean: {non_diag['circuity_factor'].mean():.2f}")
    ax2.axvline(non_diag["circuity_factor"].median(), color="#d97706", linestyle="-.", linewidth=1.5, label=f"Median: {non_diag['circuity_factor'].median():.2f}")
    ax2.set_title("Road Circuity Factor Distribution", fontweight="bold", fontsize=10.5)
    ax2.set_xlabel("Circuity Factor (Road Distance / Haversine)")
    ax2.set_ylabel("Pairwise Frequency")
    ax2.set_xlim(0.9, 3.5) # Focus on main distribution
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend(loc="upper right")

    plt.tight_layout()
    fig2_path = "results/phase_c/figures/fig_phase_c_distance_circuity_comparison.png"
    fig.savefig(fig2_path, dpi=300)
    plt.close(fig)
    print(f"Generated Figure 2: {fig2_path}")

    # -------------------------------------------------------------
    # Figure 3: Example Vehicle Routes Generated by PA-VRP
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.5, 6.0), dpi=300)
    
    # Run PA-VRP on Scenario 1 to get concrete routes
    reqs_s1, fleet_s1, _ = generate_scenario_requests(1, seed=42)
    engine_pavrp = PerishabilityAwareRoutingEngine()
    plan_s1 = engine_pavrp.solve("PLAN_FIG3", reqs_s1, fleet_s1)

    route_colors = ["#2563eb", "#dc2626", "#059669", "#7c3aed"]

    # Base scatter of all nodes
    ax.scatter(node_df["lon"], node_df["lat"], color="#94a3b8", s=60, alpha=0.5, zorder=2)

    for r_idx, route in enumerate(plan_s1.routes):
        if not route.stops:
            continue
        c = route_colors[r_idx % len(route_colors)]
        xs = [s.lon for s in route.stops]
        ys = [s.lat for s in route.stops]
        ax.plot(xs, ys, color=c, linewidth=2.0, marker="o", markersize=6, label=f"{route.vehicle_id} ({route.total_distance_km:.1f} km, {route.total_duration_min:.0f}m)", zorder=3)
        # Annotate stop sequence numbers
        for seq, (x, y) in enumerate(zip(xs[:-1], ys[:-1])):
            ax.text(x + 0.002, y + 0.002, f"#{seq}", fontsize=8, weight="bold", color=c, zorder=5)

    ax.scatter(depot["lon"], depot["lat"], color="#b91c1c", s=180, marker="s", edgecolors="black", linewidth=1.5, label="Central Depot (SRM)", zorder=6)
    ax.set_title("PA-VRP Multi-Vehicle Interleaved Delivery Tours (Scenario 1)", fontweight="bold", pad=12)
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.9)
    plt.tight_layout()
    fig3_path = "results/phase_c/figures/fig_phase_c_example_vehicle_routes.png"
    fig.savefig(fig3_path, dpi=300)
    plt.close(fig)
    print(f"Generated Figure 3: {fig3_path}")

    # -------------------------------------------------------------
    # Figure 4: Algorithm Distance & Time Comparison Across 7 Scenarios
    # -------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.2), dpi=300)
    
    # Filter by algorithms
    scenarios = [f"S{i}" for i in range(1, 8)]
    x = np.arange(len(scenarios))
    width = 0.26

    df_nn = scenario_df[scenario_df["algorithm"].str.contains("Nearest Neighbour")]
    df_cw = scenario_df[scenario_df["algorithm"].str.contains("Clarke-Wright")]
    df_pa = scenario_df[scenario_df["algorithm"].str.contains("PA-VRP")]

    ax1.bar(x - width, df_nn["total_distance_km"], width, label="Nearest Neighbour", color="#94a3b8")
    ax1.bar(x, df_cw["total_distance_km"], width, label="Clarke-Wright", color="#f97316")
    ax1.bar(x + width, df_pa["total_distance_km"], width, label="PA-VRP (Proposed)", color="#2563eb")
    ax1.set_title("Total Route Distance (km) Across Scenarios", fontweight="bold", fontsize=10.5)
    ax1.set_xlabel("Operational Scenario")
    ax1.set_ylabel("Total Distance (km)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(scenarios)
    ax1.grid(True, linestyle=":", alpha=0.6, axis="y")
    ax1.legend()

    ax2.bar(x - width, df_nn["total_duration_min"], width, label="Nearest Neighbour", color="#94a3b8")
    ax2.bar(x, df_cw["total_duration_min"], width, label="Clarke-Wright", color="#f97316")
    ax2.bar(x + width, df_pa["total_duration_min"], width, label="PA-VRP (Proposed)", color="#2563eb")
    ax2.set_title("Total Tour Duration (min) Across Scenarios", fontweight="bold", fontsize=10.5)
    ax2.set_xlabel("Operational Scenario")
    ax2.set_ylabel("Total Duration (minutes)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(scenarios)
    ax2.grid(True, linestyle=":", alpha=0.6, axis="y")
    ax2.legend()

    plt.tight_layout()
    fig4_path = "results/phase_c/figures/fig_phase_c_algorithm_distance_time_comparison.png"
    fig.savefig(fig4_path, dpi=300)
    plt.close(fig)
    print(f"Generated Figure 4: {fig4_path}")

    # -------------------------------------------------------------
    # Figure 5: Capacity Utilization vs Expiry Risk Tradeoff
    # -------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 4.0), dpi=300)

    # Left: Completion Rate % across Scenarios
    ax1.plot(scenarios, df_nn["completion_rate_pct"], marker="s", color="#94a3b8", label="Nearest Neighbour", linewidth=1.5)
    ax1.plot(scenarios, df_cw["completion_rate_pct"], marker="^", color="#f97316", label="Clarke-Wright", linewidth=1.5)
    ax1.plot(scenarios, df_pa["completion_rate_pct"], marker="o", color="#2563eb", label="PA-VRP (Proposed)", linewidth=2.0)
    ax1.set_title("Request Completion Rate (%) Across Scenarios", fontweight="bold", fontsize=10.5)
    ax1.set_xlabel("Operational Scenario")
    ax1.set_ylabel("Completion Rate (%)")
    ax1.set_ylim(0, 110)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(loc="lower left")

    # Right: Expiry Risk Exposure % across Scenarios
    ax2.bar(x - width, df_nn["expiry_risk_exposure_pct"], width, label="Nearest Neighbour", color="#94a3b8")
    ax2.bar(x, df_cw["expiry_risk_exposure_pct"], width, label="Clarke-Wright", color="#f97316")
    ax2.bar(x + width, df_pa["expiry_risk_exposure_pct"], width, label="PA-VRP (Proposed)", color="#2563eb")
    ax2.set_title("Expiry Risk Exposure (%) in Deliveries", fontweight="bold", fontsize=10.5)
    ax2.set_xlabel("Operational Scenario")
    ax2.set_ylabel("High Expiry Risk Deliveries (%)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(scenarios)
    ax2.set_ylim(0, 100)
    ax2.grid(True, linestyle=":", alpha=0.6, axis="y")
    ax2.legend()

    plt.tight_layout()
    fig5_path = "results/phase_c/figures/fig_phase_c_capacity_perishability_tradeoff.png"
    fig.savefig(fig5_path, dpi=300)
    plt.close(fig)
    print(f"Generated Figure 5: {fig5_path}")

    # -------------------------------------------------------------
    # Figure 6: Road-Network Disruption Resilience Analysis
    # -------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 4.0), dpi=300)

    # Compare Scenario 1 (Normal) vs Scenario 6 (Disrupted)
    s1_row = df_pa[df_pa["scenario_name"].str.contains("Normal")].iloc[0]
    s6_row = df_pa[df_pa["scenario_name"].str.contains("Disruption")].iloc[0]

    metrics = ["Distance (km)", "Duration (min)", "Vehicles Used"]
    normal_vals = [s1_row["total_distance_km"], s1_row["total_duration_min"], s1_row["total_vehicles_used"]]
    disrupt_vals = [s6_row["total_distance_km"], s6_row["total_duration_min"], s6_row["total_vehicles_used"]]

    idx_m = np.arange(len(metrics))
    w_m = 0.35

    ax1.bar(idx_m - w_m/2, normal_vals, w_m, label="Nominal Road State", color="#059669")
    ax1.bar(idx_m + w_m/2, disrupt_vals, w_m, label="Disrupted GST Artery", color="#dc2626")
    ax1.set_title("PA-VRP Operational Impact of Road Disruption", fontweight="bold", fontsize=10.5)
    ax1.set_xticks(idx_m)
    ax1.set_xticklabels(metrics)
    ax1.set_ylabel("Operational Magnitude")
    ax1.grid(True, linestyle=":", alpha=0.6, axis="y")
    ax1.legend()

    # Right: Completion Rate & Zero Perishability Violations preservation
    stat_labels = ["Completion Rate (%)", "Perishability Violations"]
    norm_stats = [s1_row["completion_rate_pct"], s1_row["perishability_violations"]]
    dis_stats = [s6_row["completion_rate_pct"], s6_row["perishability_violations"]]
    idx_s = np.arange(len(stat_labels))

    ax2.bar(idx_s - w_m/2, norm_stats, w_m, label="Nominal Road State", color="#059669")
    ax2.bar(idx_s + w_m/2, dis_stats, w_m, label="Disrupted GST Artery", color="#dc2626")
    ax2.set_title("Safety & Feasibility Invariant Preservation", fontweight="bold", fontsize=10.5)
    ax2.set_xticks(idx_s)
    ax2.set_xticklabels(stat_labels)
    ax2.set_ylabel("Value")
    ax2.set_ylim(0, 115)
    ax2.grid(True, linestyle=":", alpha=0.6, axis="y")
    ax2.legend()

    plt.tight_layout()
    fig6_path = "results/phase_c/figures/fig_phase_c_disruption_resilience.png"
    fig.savefig(fig6_path, dpi=300)
    plt.close(fig)
    print(f"Generated Figure 6: {fig6_path}")


def main():
    """Main execution pipeline for Phase C experimental campaign."""
    print("=================================================================")
    print("NOURISHNET PHASE C: GEOSPATIAL VEHICLE ROUTING BENCHMARK CAMPAIGN")
    print("=================================================================")
    t0 = time.time()

    # 1. Execute 7 Scenarios
    print("\n--- STAGE 1: Running 7 Operational Scenarios ---")
    df_scenarios = run_all_seven_scenarios()

    # 2. Execute Multi-seed Campaign
    print("\n--- STAGE 2: Running 10-Seed Multi-Seed Evaluation ---")
    df_multiseed = run_multiseed_evaluation()

    # 3. Sensitivity & Ablation
    print("\n--- STAGE 3: Running Sensitivity Analysis & Ablation Study ---")
    df_sens, df_abl = run_sensitivity_and_ablation()

    # 4. Render 300 DPI Publication Figures
    print("\n--- STAGE 4: Rendering IEEE Publication Figures (300 DPI) ---")
    render_all_publication_figures()

    elapsed = time.time() - t0
    print(f"\nPhase C Benchmark Campaign Completed in {elapsed:.2f} seconds.")
    print("All CSVs written to results/phase_c/csv/")
    print("All Figures saved to results/phase_c/figures/")


if __name__ == "__main__":
    main()
