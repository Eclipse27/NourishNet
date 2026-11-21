"""Data structures and entity models for NourishNet Vehicle Routing Problem."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any


class StopType(str, Enum):
    """Classification of route stop."""
    DEPOT = "Depot"
    PICKUP = "Pickup"
    DELIVERY = "Delivery"


@dataclass
class RouteStop:
    """An individual stop in a vehicle route."""
    node_id: str
    stop_name: str
    stop_type: StopType
    lat: float
    lon: float
    arrival_time_min: float = 0.0
    departure_time_min: float = 0.0
    service_duration_min: float = 15.0
    load_on_departure_kg: float = 0.0
    actions: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class Vehicle:
    """Transport vehicle profile."""
    vehicle_id: str
    name: str
    capacity_kg: float
    current_load_kg: float = 0.0
    max_shift_hours: float = 8.0
    speed_kmh: float = 25.0
    depot_node_id: str = "DEPOT_01"


@dataclass
class ShipmentRequest:
    """A transport request (from donor to recipient NGO) output by PAPS 2.0."""
    request_id: str
    donor_id: str
    donor_name: str
    donor_lat: float
    donor_lon: float
    recipient_id: str
    recipient_name: str
    recipient_lat: float
    recipient_lon: float
    food_category: str
    quantity_kg: float
    remaining_shelf_life_hours: float
    mandatory_safety_buffer_hours: float = 1.0
    assigned_vehicle_id: Optional[str] = None
    pickup_time_min: Optional[float] = None
    delivery_time_min: Optional[float] = None
    remaining_margin_min: Optional[float] = None
    is_served: bool = False
    infeasibility_reason: str = ""


@dataclass
class VehicleRoute:
    """A single vehicle tour starting and ending at the depot."""
    vehicle_id: str
    stops: List[RouteStop] = field(default_factory=list)
    total_distance_km: float = 0.0
    total_duration_min: float = 0.0
    total_pickup_kg: float = 0.0
    total_delivered_kg: float = 0.0
    max_load_kg: float = 0.0
    capacity_utilization_pct: float = 0.0
    is_feasible: bool = True
    infeasibility_reasons: List[str] = field(default_factory=list)


@dataclass
class RoutingPlan:
    """Comprehensive routing solution across all deployed vehicles."""
    plan_id: str
    algorithm: str
    routes: List[VehicleRoute] = field(default_factory=list)
    total_distance_km: float = 0.0
    total_duration_min: float = 0.0
    total_vehicles_used: int = 0
    total_stops_count: int = 0
    total_allocated_kg: float = 0.0
    total_delivered_kg: float = 0.0
    total_unserved_kg: float = 0.0
    completion_rate_pct: float = 0.0
    capacity_utilization_pct: float = 0.0
    expiry_risk_exposure_pct: float = 0.0
    perishability_violations: int = 0
    capacity_violations: int = 0
    precedence_violations: int = 0
    runtime_seconds: float = 0.0
    served_requests: List[ShipmentRequest] = field(default_factory=list)
    unserved_requests: List[ShipmentRequest] = field(default_factory=list)

