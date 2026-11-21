"""Geospatial multi-vehicle routing solver under perishability constraints for NourishNet."""

from src.routing.models import (
    StopType,
    RouteStop,
    Vehicle,
    ShipmentRequest,
    VehicleRoute,
    RoutingPlan
)
from src.routing.distance_matrix import DistanceMatrixManager
from src.routing.network import ChennaiRoadNetwork
from src.routing.perishability import PerishabilityEvaluator
from src.routing.constraints import validate_route_constraints
from src.routing.metrics import evaluate_routing_plan_metrics
from src.routing.baselines import (
    solve_nearest_neighbour_routing,
    solve_clarke_wright_routing
)
from src.routing.engine import PerishabilityAwareRoutingEngine
from src.routing.interface import (
    load_node_lookup,
    create_default_vehicle_fleet,
    bridge_paps_to_routing_requests,
    solve_rescue_routing_api,
    run_integrated_paps_to_routing_pipeline
)

__all__ = [
    "StopType",
    "RouteStop",
    "Vehicle",
    "ShipmentRequest",
    "VehicleRoute",
    "RoutingPlan",
    "DistanceMatrixManager",
    "ChennaiRoadNetwork",
    "PerishabilityEvaluator",
    "validate_route_constraints",
    "evaluate_routing_plan_metrics",
    "solve_nearest_neighbour_routing",
    "solve_clarke_wright_routing",
    "PerishabilityAwareRoutingEngine",
    "load_node_lookup",
    "create_default_vehicle_fleet",
    "bridge_paps_to_routing_requests",
    "solve_rescue_routing_api",
    "run_integrated_paps_to_routing_pipeline",
]
