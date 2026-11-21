"""
NourishNet Phase D: Baseline Pipeline Combinations.

Provides comparative end-to-end baseline pipelines:
1. Baseline FCFS-NN: First-Come-First-Served Allocation + Nearest Neighbour Routing
2. Baseline HPF-CW: Highest-Priority-First Allocation + Clarke-Wright Savings Routing
3. Baseline Prop-NN: Pure Proportional Allocation + Nearest Neighbour Routing

Used for rigorous scientific ablation and comparative benchmarking against
the proposed NourishNet Integrated Pipeline (PAPS 2.0 + PA-VRP).
"""

import time
import copy
from typing import Dict, List, Optional, Any, Tuple

from src.pipeline.contracts import OperationalScenario, DonorPredictionResult, NGOPredictionResult
from src.pipeline.prediction_service import Stage1PredictiveIntelligenceService
from src.allocation.models import Donation, NGO, AllocationCycleResult, FoodCategory, DietaryType
from src.allocation.baselines import (
    run_fcfs_allocation, run_hpf_allocation, run_proportional_allocation
)
from src.routing.models import ShipmentRequest, Vehicle, RoutingPlan
from src.routing.distance_matrix import DistanceMatrixManager
from src.routing.baselines import solve_nearest_neighbour_routing, solve_clarke_wright_routing
from src.routing.interface import load_node_lookup, bridge_paps_to_routing_requests


class BaselinePipelineRunner:
    """
    Executes baseline end-to-end pipeline combinations for comparative evaluation.
    """

    def __init__(
        self,
        prediction_service: Optional[Stage1PredictiveIntelligenceService] = None,
        distance_manager: Optional[DistanceMatrixManager] = None
    ):
        self.prediction_service = prediction_service or Stage1PredictiveIntelligenceService()
        self.dm = distance_manager or DistanceMatrixManager()
        self.node_lookup = load_node_lookup()

    def run_baseline(
        self,
        scenario: OperationalScenario,
        allocation_algo: str = "FCFS",
        routing_algo: str = "Nearest_Neighbour"
    ) -> Dict[str, Any]:
        """
        Execute an end-to-end baseline pipeline on the given scenario.
        """
        t0 = time.time()

        # Stage 1: Predictions
        donor_preds = self.prediction_service.process_donors(
            scenario.donors,
            enable_ml_perishability=scenario.enable_ml_perishability,
            enable_ml_surplus=scenario.enable_ml_surplus
        )
        ngo_preds = self.prediction_service.process_ngos(
            scenario.ngos,
            enable_ml_demand=scenario.enable_ml_demand
        )

        pred_don_map = {d.donor_id: d for d in donor_preds}
        donations: List[Donation] = []
        for d_in in scenario.donors:
            d_pred = pred_don_map[d_in.donor_id]
            cat_enum = FoodCategory.COOKED_MEALS
            for c in FoodCategory:
                if c.value.lower() == d_in.food_category.lower() or c.name.lower() == d_in.food_category.lower():
                    cat_enum = c
                    break
            diet_enum = DietaryType.ANY
            for dt in DietaryType:
                if dt.value.lower() == d_in.dietary_type.lower() or dt.name.lower() == d_in.dietary_type.lower():
                    diet_enum = dt
                    break
            donations.append(Donation(
                donation_id=f"DON_{d_in.donor_id}_{cat_enum.value}",
                donor_id=d_in.donor_id,
                donor_name=d_in.name,
                donor_lat=d_in.lat,
                donor_lon=d_in.lon,
                food_category=cat_enum,
                dietary_type=diet_enum,
                quantity_kg=d_pred.effective_quantity_kg,
                remaining_shelf_life_hours=d_pred.effective_shelf_life_hours,
                requires_cold_chain=d_in.requires_cold_chain,
                minimum_drop_size_kg=d_in.minimum_drop_size_kg
            ))

        pred_ngo_map = {n.ngo_id: n for n in ngo_preds}
        ngos: List[NGO] = []
        for n_in in scenario.ngos:
            n_pred = pred_ngo_map[n_in.ngo_id]
            ngos.append(NGO(
                ngo_id=n_in.ngo_id,
                name=n_in.name,
                lat=n_in.lat,
                lon=n_in.lon,
                daily_demand_kg=n_pred.effective_demand_kg,
                storage_capacity_kg=n_in.storage_capacity_kg,
                current_inventory_kg=n_in.current_inventory_kg,
                vulnerability_weight=n_in.vulnerability_weight,
                accepted_categories=set(n_in.accepted_categories),
                accepted_dietary=set(n_in.accepted_dietary),
                is_verified=n_in.is_verified,
                is_active=n_in.is_active,
                consecutive_starvation_rounds=n_in.consecutive_starvation_rounds,
                historical_demand_kg=n_in.historical_demand_kg,
                historical_fulfilled_kg=n_in.historical_fulfilled_kg
            ))

        # Stage 2: Allocation
        alloc_key = allocation_algo.strip().upper()
        if alloc_key == "FCFS":
            alloc_res = run_fcfs_allocation(f"ALLOC_FCFS_{scenario.scenario_id}", donations, ngos, self.dm.dist_matrix)
        elif alloc_key in ["HPF", "GREEDY", "HIGHEST_PRIORITY"]:
            alloc_res = run_hpf_allocation(f"ALLOC_HPF_{scenario.scenario_id}", donations, ngos, self.dm.dist_matrix)
        elif alloc_key in ["PROPORTIONAL", "PROP"]:
            alloc_res = run_proportional_allocation(f"ALLOC_PROP_{scenario.scenario_id}", donations, ngos, self.dm.dist_matrix)
        else:
            raise ValueError(f"Unknown allocation baseline: {allocation_algo}")

        # Stage 3: Routing
        shipment_reqs = bridge_paps_to_routing_requests(
            alloc_res,
            node_lookup=self.node_lookup,
            mandatory_safety_buffer_hours=scenario.mandatory_safety_buffer_hours
        )

        vehicles: List[Vehicle] = [
            Vehicle(
                vehicle_id=v.vehicle_id,
                name=v.name,
                capacity_kg=v.capacity_kg,
                max_shift_hours=v.max_shift_hours,
                speed_kmh=v.speed_kmh,
                depot_node_id=v.depot_node_id
            )
            for v in scenario.vehicles
        ]

        rout_key = routing_algo.strip().lower()
        if rout_key in ["nearest_neighbour", "nn", "greedy"]:
            routing_plan = solve_nearest_neighbour_routing(
                f"ROUTING_NN_{scenario.scenario_id}",
                shipment_reqs,
                vehicles,
                distance_manager=self.dm,
                service_duration_min=scenario.service_duration_min,
                depot_node_id=scenario.depot_node_id,
                depot_name=scenario.depot_name,
                depot_lat=scenario.depot_lat,
                depot_lon=scenario.depot_lon
            )
        elif rout_key in ["clarke_wright", "cw", "savings"]:
            routing_plan = solve_clarke_wright_routing(
                f"ROUTING_CW_{scenario.scenario_id}",
                shipment_reqs,
                vehicles,
                distance_manager=self.dm,
                service_duration_min=scenario.service_duration_min,
                depot_node_id=scenario.depot_node_id,
                depot_name=scenario.depot_name,
                depot_lat=scenario.depot_lat,
                depot_lon=scenario.depot_lon
            )
        else:
            raise ValueError(f"Unknown routing baseline: {routing_algo}")

        runtime = round(time.time() - t0, 4)

        # Compute integrated metrics
        total_supply = sum(d.quantity_kg for d in donations)
        total_demand = sum(n.daily_demand_kg for n in ngos)
        safe_delivered = routing_plan.total_delivered_kg if routing_plan.perishability_violations == 0 else 0.0
        fulfillment_pct = round((safe_delivered / total_demand * 100.0) if total_demand > 0 else 0.0, 2)

        max_dur = max([r.total_duration_min for r in routing_plan.routes], default=0.0)

        return {
            "pipeline_name": f"{alloc_key}+{routing_algo}",
            "scenario_id": scenario.scenario_id,
            "total_supply_kg": round(total_supply, 2),
            "total_demand_kg": round(total_demand, 2),
            "total_allocated_kg": round(alloc_res.total_allocated_kg, 2),
            "allocation_efficiency_pct": round(alloc_res.allocation_efficiency_pct, 2),
            "jains_fairness_index": round(alloc_res.jains_fairness_index, 4),
            "gini_coefficient": round(alloc_res.gini_coefficient, 4),
            "total_delivered_kg": round(routing_plan.total_delivered_kg, 2),
            "safe_delivered_kg": round(safe_delivered, 2),
            "unserved_supply_kg": round(total_supply - safe_delivered, 2),
            "end_to_end_fulfillment_rate_pct": fulfillment_pct,
            "routing_completion_rate_pct": round(routing_plan.completion_rate_pct, 2),
            "total_route_distance_km": round(routing_plan.total_distance_km, 2),
            "total_route_duration_min": round(routing_plan.total_duration_min, 2),
            "max_individual_vehicle_duration_min": round(max_dur, 2),
            "average_vehicle_utilization_pct": round(routing_plan.capacity_utilization_pct, 2),
            "modelled_perishability_violations": routing_plan.perishability_violations,
            "capacity_violations": routing_plan.capacity_violations,
            "precedence_violations": routing_plan.precedence_violations,
            "execution_time_seconds": runtime
        }
