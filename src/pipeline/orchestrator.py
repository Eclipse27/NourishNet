"""
NourishNet Phase D: Central Pipeline Orchestration Engine.

Unifies:
- Stage 1: Predictive Intelligence (Phase A Machine Learning Models)
- Stage 2: Fair Food Allocation (Phase B/B+ PAPS 2.0 Engine)
- Stage 3: Perishability-Aware Vehicle Routing (Phase C PA-VRP Engine)
- Stage 4: Integrated Results, Invariant Audits, and Unified Reporting

Provides end-to-end execution, strict invariant enforcement, and local CPU execution.
"""

import copy
import time
import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple

from src.pipeline.contracts import (
    OperationalScenario, SchemaValidationError, PipelineError,
    AllocationContractError, RoutingContractError,
    DonorPredictionResult, NGOPredictionResult
)
from src.pipeline.prediction_service import Stage1PredictiveIntelligenceService
from src.allocation.models import (
    Donation, NGO, AllocationCycleResult, AllocationRecord, FoodCategory, DietaryType, RejectionReason
)
from src.allocation.engine import PAPS2AllocationEngine
from src.routing.models import (
    ShipmentRequest, Vehicle, RoutingPlan, VehicleRoute, RouteStop, StopType
)
from src.routing.distance_matrix import DistanceMatrixManager
from src.routing.network import ChennaiRoadNetwork
from src.routing.engine import PerishabilityAwareRoutingEngine
from src.routing.interface import load_node_lookup, bridge_paps_to_routing_requests

logger = logging.getLogger("NourishNet.Pipeline")


class DisruptedDistanceManager(DistanceMatrixManager):
    """Distance manager supporting dynamic road segment disruption detours."""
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


@dataclass
class IntegratedPipelineResult:
    """Unified result container capturing the end-to-end execution across all 4 stages."""
    pipeline_id: str
    scenario_id: str
    scenario_description: str
    status: str                                  # "SUCCESS", "PARTIAL", "FAILED"
    stage_1_predictions: Dict[str, Any]
    stage_2_allocation: AllocationCycleResult
    stage_3_routing: RoutingPlan
    integrated_metrics: Dict[str, Any]
    invariants_verified: Dict[str, bool]
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to JSON-serializable dictionary."""
        return {
            "pipeline_id": self.pipeline_id,
            "scenario_id": self.scenario_id,
            "scenario_description": self.scenario_description,
            "status": self.status,
            "integrated_metrics": self.integrated_metrics,
            "invariants_verified": self.invariants_verified,
            "warnings": self.warnings,
            "stage_1_summary": {
                "num_donors": len(self.stage_1_predictions.get("donors", [])),
                "num_ngos": len(self.stage_1_predictions.get("ngos", [])),
            },
            "stage_2_summary": {
                "total_donated_kg": self.stage_2_allocation.total_donated_kg,
                "total_allocated_kg": self.stage_2_allocation.total_allocated_kg,
                "allocation_efficiency_pct": self.stage_2_allocation.allocation_efficiency_pct,
                "jains_fairness_index": self.stage_2_allocation.jains_fairness_index,
                "gini_coefficient": self.stage_2_allocation.gini_coefficient,
                "num_allocations": len(self.stage_2_allocation.allocations),
                "num_rejections": len(self.stage_2_allocation.rejections),
            },
            "stage_3_summary": {
                "algorithm": self.stage_3_routing.algorithm,
                "total_distance_km": self.stage_3_routing.total_distance_km,
                "total_duration_min": self.stage_3_routing.total_duration_min,
                "total_vehicles_used": self.stage_3_routing.total_vehicles_used,
                "total_delivered_kg": self.stage_3_routing.total_delivered_kg,
                "completion_rate_pct": self.stage_3_routing.completion_rate_pct,
                "modelled_perishability_violations": self.stage_3_routing.perishability_violations,
                "capacity_utilization_pct": self.stage_3_routing.capacity_utilization_pct,
            }
        }


class NourishNetIntegratedPipeline:
    """
    Central orchestration engine integrating Predictive Intelligence, Fair Allocation,
    and Geospatial Vehicle Routing into a single reproducible pipeline.
    """

    def __init__(
        self,
        prediction_service: Optional[Stage1PredictiveIntelligenceService] = None,
        distance_manager: Optional[DistanceMatrixManager] = None,
        enforce_min_drop_size: bool = False,
        enforce_shift_limit_in_insertion: bool = False,
        node_lookup: Optional[Dict[str, Dict[str, Any]]] = None
    ):
        # Research flags (default False = audited Phase D behaviour).
        self.enforce_min_drop_size = enforce_min_drop_size
        self.enforce_shift_limit_in_insertion = enforce_shift_limit_in_insertion
        self.prediction_service = prediction_service or Stage1PredictiveIntelligenceService()
        self.default_distance_manager = distance_manager or DistanceMatrixManager()
        self.node_lookup = node_lookup if node_lookup is not None else load_node_lookup()

    def run(
        self,
        scenario: OperationalScenario,
        pipeline_id: Optional[str] = None
    ) -> IntegratedPipelineResult:
        """
        Execute full end-to-end pipeline:
        Scenario Input -> Stage 1 (Predictive ML) -> Stage 2 (PAPS 2.0) -> Stage 3 (PA-VRP) -> Stage 4 (Verification).
        """
        t_start_total = time.time()
        pid = pipeline_id or f"PIPE_{scenario.scenario_id}_{int(t_start_total)}"
        warnings: List[str] = []
        stage_runtimes: Dict[str, float] = {}

        # -------------------------------------------------------------
        # STEP 0: Scenario Validation
        # -------------------------------------------------------------
        scenario.validate()

        # Handle Road Disruption if configured
        dm = self.default_distance_manager
        if scenario.road_disruption_pair:
            u, v = scenario.road_disruption_pair
            logger.info("Applying road disruption between %s and %s", u, v)
            road_net = ChennaiRoadNetwork()
            road_net.apply_disruption([(u, v)])
            dm = DisruptedDistanceManager(road_net)
            warnings.append(f"Road disruption active between {u} and {v}; dynamic detour routing enabled.")

        # -------------------------------------------------------------
        # STAGE 1: Predictive Intelligence
        # -------------------------------------------------------------
        t0_s1 = time.time()
        donor_preds = self.prediction_service.process_donors(
            scenario.donors,
            enable_ml_perishability=scenario.enable_ml_perishability,
            enable_ml_surplus=scenario.enable_ml_surplus
        )
        ngo_preds = self.prediction_service.process_ngos(
            scenario.ngos,
            enable_ml_demand=scenario.enable_ml_demand
        )
        stage_runtimes["stage_1_predictive_sec"] = round(time.time() - t0_s1, 4)

        stage_1_data = {
            "donors": [d.__dict__ for d in donor_preds],
            "ngos": [n.__dict__ for n in ngo_preds],
            "runtime_seconds": stage_runtimes["stage_1_predictive_sec"]
        }

        # -------------------------------------------------------------
        # STAGE 2: Fair Food Allocation (PAPS 2.0)
        # -------------------------------------------------------------
        t0_s2 = time.time()
        # Build Donation entities
        pred_don_map = {d.donor_id: d for d in donor_preds}
        donations: List[Donation] = []
        for d_in in scenario.donors:
            d_pred = pred_don_map[d_in.donor_id]
            # Map food category to FoodCategory enum safely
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

            don = Donation(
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
            )
            donations.append(don)

        # Build NGO entities
        pred_ngo_map = {n.ngo_id: n for n in ngo_preds}
        ngos: List[NGO] = []
        for n_in in scenario.ngos:
            n_pred = pred_ngo_map[n_in.ngo_id]
            ngo = NGO(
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
            )
            ngos.append(ngo)

        # Execute PAPS 2.0 Engine
        paps_engine = PAPS2AllocationEngine(
            alpha_vulnerability=1.0,
            gamma_fairness_debt=1.5,
            beta_starvation=0.5,
            kappa_friction=0.25,
            enforce_min_drop_size=self.enforce_min_drop_size
        )
        allocation_result = paps_engine.allocate(
            cycle_id=f"ALLOC_{scenario.scenario_id}",
            donations=donations,
            ngos=ngos,
            distance_matrix=dm.dist_matrix
        )
        stage_runtimes["stage_2_allocation_sec"] = round(time.time() - t0_s2, 4)

        # Invariant check: Allocation conservation of mass
        total_supply = sum(d.quantity_kg for d in donations)
        alloc_mass_conserved = abs(total_supply - (allocation_result.total_allocated_kg + allocation_result.total_unallocated_kg)) < 0.05
        if not alloc_mass_conserved:
            raise AllocationContractError(
                f"Conservation of mass failed in Stage 2: Supply ({total_supply:.2f}kg) != "
                f"Allocated ({allocation_result.total_allocated_kg:.2f}kg) + Unallocated ({allocation_result.total_unallocated_kg:.2f}kg)"
            )

        # -------------------------------------------------------------
        # STAGE 3: Vehicle Routing (PA-VRP)
        # -------------------------------------------------------------
        t0_s3 = time.time()
        # Bridge allocations into shipment requests
        shipment_requests = bridge_paps_to_routing_requests(
            allocation_result,
            node_lookup=self.node_lookup,
            mandatory_safety_buffer_hours=scenario.mandatory_safety_buffer_hours
        )

        # Build Vehicle fleet
        vehicles: List[Vehicle] = []
        for v_in in scenario.vehicles:
            veh = Vehicle(
                vehicle_id=v_in.vehicle_id,
                name=v_in.name,
                capacity_kg=v_in.capacity_kg,
                max_shift_hours=v_in.max_shift_hours,
                speed_kmh=v_in.speed_kmh,
                depot_node_id=v_in.depot_node_id
            )
            vehicles.append(veh)

        routing_engine = PerishabilityAwareRoutingEngine(
            distance_manager=dm,
            depot_node_id=scenario.depot_node_id,
            depot_name=scenario.depot_name,
            depot_lat=scenario.depot_lat,
            depot_lon=scenario.depot_lon,
            service_duration_min=scenario.service_duration_min,
            mandatory_safety_buffer_min=scenario.mandatory_safety_buffer_hours * 60.0,
            enforce_shift_limit=self.enforce_shift_limit_in_insertion
        )

        routing_plan = routing_engine.solve(
            plan_id=f"ROUTING_{scenario.scenario_id}",
            requests=shipment_requests,
            vehicles=vehicles
        )
        stage_runtimes["stage_3_routing_sec"] = round(time.time() - t0_s3, 4)

        # -------------------------------------------------------------
        # STAGE 4: Integrated Invariant Verification & Unified Metrics
        # -------------------------------------------------------------
        t_total_elapsed = round(time.time() - t_start_total, 4)
        stage_runtimes["total_pipeline_sec"] = t_total_elapsed

        # Audit Routing Invariants
        precedence_ok = (routing_plan.precedence_violations == 0)
        perishability_ok = (routing_plan.perishability_violations == 0)
        veh_capacity_ok = (routing_plan.capacity_violations == 0)
        ngo_capacity_ok = (allocation_result.capacity_violations == 0)
        eligibility_ok = (allocation_result.ineligible_allocations == 0)

        # Check individual vehicle shift limit
        max_v_dur = 0.0
        shift_limits_ok = True
        for r in routing_plan.routes:
            veh = next((v for v in vehicles if v.vehicle_id == r.vehicle_id), None)
            limit_min = (veh.max_shift_hours * 60.0) if veh else 480.0
            if r.total_duration_min > limit_min:
                shift_limits_ok = False
            if r.total_duration_min > max_v_dur:
                max_v_dur = r.total_duration_min

        invariants_verified = {
            "mass_conservation": alloc_mass_conserved,
            "eligibility_and_compatibility": eligibility_ok,
            "ngo_storage_capacity": ngo_capacity_ok,
            "pickup_before_delivery_precedence": precedence_ok,
            "vehicle_capacity_limits": veh_capacity_ok,
            "driver_shift_duration_limits": shift_limits_ok,
            "zero_modelled_perishability_violations": perishability_ok,
        }

        # Calculate integrated metrics
        total_demand_kg = sum(n.daily_demand_kg for n in ngos)

        # Plan-level all-or-nothing safe delivery (Historical benchmark rule)
        plan_level_safe_delivered = routing_plan.total_delivered_kg if perishability_ok else 0.0
        plan_fulfillment_pct = round((plan_level_safe_delivered / total_demand_kg * 100.0) if total_demand_kg > 0 else 0.0, 2)

        # Shipment-level safe delivery accounting (Dual-accounting benchmark rule)
        served_reqs = routing_plan.served_requests
        unserved_reqs = routing_plan.unserved_requests
        all_reqs = served_reqs + unserved_reqs

        safe_reqs = [r for r in served_reqs if r.remaining_margin_min is not None and r.remaining_margin_min >= 0.0]
        expired_reqs = [r for r in served_reqs if r.remaining_margin_min is not None and r.remaining_margin_min < 0.0]

        shipment_safe_kg = round(sum(r.quantity_kg for r in safe_reqs), 2)
        expired_delivered_kg = round(sum(r.quantity_kg for r in expired_reqs), 2)
        unserved_allocated_kg = round(sum(r.quantity_kg for r in unserved_reqs), 2)
        shipment_fulfillment_pct = round((shipment_safe_kg / total_demand_kg * 100.0) if total_demand_kg > 0 else 0.0, 2)

        # Shift limits check (modelled 8-hour shift constraint = 480 min)
        shift_violations = sum(1 for r in routing_plan.routes if r.total_duration_min > 480.0)
        all_shifts_ok = (shift_violations == 0)

        route_feasible = (veh_capacity_ok and precedence_ok and all_shifts_ok)
        perishability_compliant = (len(expired_reqs) == 0 and perishability_ok)
        plan_compliant = (route_feasible and perishability_compliant)

        unserved_supply_kg = round(total_supply - shipment_safe_kg, 2)

        integrated_metrics = {
            "total_supply_kg": round(total_supply, 2),
            "total_demand_kg": round(total_demand_kg, 2),
            "total_allocated_kg": round(allocation_result.total_allocated_kg, 2),
            "allocation_efficiency_pct": round(allocation_result.allocation_efficiency_pct, 2),
            "total_delivered_kg": round(routing_plan.total_delivered_kg, 2),
            "safe_delivered_kg": round(plan_level_safe_delivered, 2),  # Preserved historical plan-level metric
            "plan_level_safe_delivered_kg": round(plan_level_safe_delivered, 2),
            "shipment_safe_delivered_kg": shipment_safe_kg,
            "expired_delivered_kg": expired_delivered_kg,
            "unserved_allocated_kg": unserved_allocated_kg,
            "safe_shipments_count": len(safe_reqs),
            "expired_shipments_count": len(expired_reqs),
            "unserved_shipments_count": len(unserved_reqs),
            "total_shipments_count": len(all_reqs),
            "unserved_supply_kg": unserved_supply_kg,
            "end_to_end_fulfillment_rate_pct": plan_fulfillment_pct,  # Preserved historical metric
            "shipment_safe_fulfillment_pct": shipment_fulfillment_pct,
            "routing_completion_rate_pct": round(routing_plan.completion_rate_pct, 2),
            "jains_fairness_index": round(allocation_result.jains_fairness_index, 4),
            "gini_coefficient": round(allocation_result.gini_coefficient, 4),
            "total_route_distance_km": round(routing_plan.total_distance_km, 2),
            "total_route_duration_min": round(routing_plan.total_duration_min, 2),
            "max_individual_vehicle_duration_min": round(max_v_dur, 2),
            "all_tours_shift_compliant": all_shifts_ok,
            "shift_violations_count": shift_violations,
            "route_feasible": route_feasible,
            "perishability_compliant": perishability_compliant,
            "plan_compliant": plan_compliant,
            "average_vehicle_utilization_pct": round(routing_plan.capacity_utilization_pct, 2),
            "total_vehicles_deployed": routing_plan.total_vehicles_used,
            "modelled_perishability_violations": routing_plan.perishability_violations,
            "capacity_violations": routing_plan.capacity_violations,
            "precedence_violations": routing_plan.precedence_violations,
            "execution_time_seconds": t_total_elapsed,
            "stage_runtimes_seconds": stage_runtimes
        }

        status = "SUCCESS"
        if not all(invariants_verified.values()):
            status = "FAILED"
            warnings.append("One or more physical invariants failed validation.")
        elif routing_plan.completion_rate_pct < 100.0:
            status = "PARTIAL"
            warnings.append(f"Routing served {routing_plan.completion_rate_pct:.1f}% of allocated requests.")

        return IntegratedPipelineResult(
            pipeline_id=pid,
            scenario_id=scenario.scenario_id,
            scenario_description=scenario.description,
            status=status,
            stage_1_predictions=stage_1_data,
            stage_2_allocation=allocation_result,
            stage_3_routing=routing_plan,
            integrated_metrics=integrated_metrics,
            invariants_verified=invariants_verified,
            warnings=warnings
        )
