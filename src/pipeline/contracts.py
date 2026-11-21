"""
NourishNet Phase D: Strict Data Contracts and Validation Interfaces.

Provides typed schemas, input data containers, validation rules, and explicit
exception classes bridging Predictive Intelligence (Phase A), PAPS 2.0 Fair Allocation
(Phase B), and PA-VRP Geospatial Vehicle Routing (Phase C).
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Tuple
import math

from src.allocation.models import FoodCategory, DietaryType, RejectionReason


# =====================================================================
# 1. Custom Typed Exceptions
# =====================================================================

class PipelineError(Exception):
    """Base exception for all NourishNet pipeline operations."""
    pass


class SchemaValidationError(PipelineError):
    """Raised when an input record fails semantic or numerical contract validation."""
    def __init__(self, field_name: str, invalid_value: Any, message: str):
        self.field_name = field_name
        self.invalid_value = invalid_value
        super().__init__(f"Validation failure on '{field_name}' ({invalid_value}): {message}")


class PredictionInferenceError(PipelineError):
    """Raised when an ML prediction model encounters invalid feature inputs or failure."""
    pass


class AllocationContractError(PipelineError):
    """Raised when PAPS allocation invariants (e.g. mass conservation) are violated."""
    pass


class RoutingContractError(PipelineError):
    """Raised when PA-VRP routing invariants (e.g. precedence, capacity) are violated."""
    pass


# =====================================================================
# 2. Input Contracts & Validation Containers
# =====================================================================

@dataclass
class DonorInput:
    """Input specification for a food donor batch."""
    donor_id: str
    name: str
    lat: float
    lon: float
    food_category: str
    dietary_type: str = "Any"
    quantity_kg: Optional[float] = None              # None -> derived from surplus model
    preparation_time_hours_ago: float = 0.0          # Elapsed time since preparation
    ambient_temp_c: float = 30.0                     # Environmental ambient temperature
    storage_type: str = "Insulated Container"        # Storage method
    reported_shelf_life_hours: Optional[float] = None# None -> predicted by Arrhenius model
    requires_cold_chain: bool = False
    minimum_drop_size_kg: float = 5.0
    raw_features: Optional[Dict[str, Any]] = None    # Raw features for ML surplus model

    def validate(self) -> List[str]:
        """Validate internal constraints. Returns list of error messages (empty if valid)."""
        errors = []
        if not self.donor_id or not str(self.donor_id).strip():
            errors.append("donor_id cannot be empty")
        if not (-90.0 <= self.lat <= 90.0):
            errors.append(f"lat {self.lat} out of valid bounds [-90, 90]")
        if not (-180.0 <= self.lon <= 180.0):
            errors.append(f"lon {self.lon} out of valid bounds [-180, 180]")
        if self.quantity_kg is not None:
            if math.isnan(self.quantity_kg) or self.quantity_kg < 0:
                errors.append(f"quantity_kg {self.quantity_kg} must be non-negative and finite")
        if self.preparation_time_hours_ago < 0:
            errors.append(f"preparation_time_hours_ago {self.preparation_time_hours_ago} cannot be negative")
        if self.reported_shelf_life_hours is not None:
            if math.isnan(self.reported_shelf_life_hours) or self.reported_shelf_life_hours <= 0:
                errors.append(f"reported_shelf_life_hours {self.reported_shelf_life_hours} must be strictly positive")
        return errors


@dataclass
class NGOInput:
    """Input specification for a recipient welfare organization."""
    ngo_id: str
    name: str
    lat: float
    lon: float
    daily_demand_kg: Optional[float] = None          # None -> derived from demand model
    storage_capacity_kg: float = 200.0
    current_inventory_kg: float = 0.0
    vulnerability_weight: float = 1.0                # Beneficiary priority >= 1.0
    accepted_categories: List[str] = field(default_factory=lambda: [c.value for c in FoodCategory])
    accepted_dietary: List[str] = field(default_factory=lambda: ["Any", "Vegetarian", "Non_Vegetarian"])
    is_verified: bool = True
    is_active: bool = True
    consecutive_starvation_rounds: int = 0
    historical_demand_kg: float = 0.0
    historical_fulfilled_kg: float = 0.0
    raw_features: Optional[Dict[str, Any]] = None    # Raw features for ML demand model

    def validate(self) -> List[str]:
        """Validate internal constraints. Returns list of error messages (empty if valid)."""
        errors = []
        if not self.ngo_id or not str(self.ngo_id).strip():
            errors.append("ngo_id cannot be empty")
        if not (-90.0 <= self.lat <= 90.0):
            errors.append(f"lat {self.lat} out of valid bounds [-90, 90]")
        if not (-180.0 <= self.lon <= 180.0):
            errors.append(f"lon {self.lon} out of valid bounds [-180, 180]")
        if self.daily_demand_kg is not None:
            if math.isnan(self.daily_demand_kg) or self.daily_demand_kg < 0:
                errors.append(f"daily_demand_kg {self.daily_demand_kg} must be non-negative and finite")
        if self.storage_capacity_kg <= 0 or math.isnan(self.storage_capacity_kg):
            errors.append(f"storage_capacity_kg {self.storage_capacity_kg} must be strictly positive")
        if self.current_inventory_kg < 0 or self.current_inventory_kg > self.storage_capacity_kg:
            errors.append(f"current_inventory_kg {self.current_inventory_kg} out of range [0, {self.storage_capacity_kg}]")
        if self.vulnerability_weight < 1.0 or math.isnan(self.vulnerability_weight):
            errors.append(f"vulnerability_weight {self.vulnerability_weight} must be >= 1.0")
        return errors


@dataclass
class VehicleInput:
    """Input specification for a rescue transport vehicle."""
    vehicle_id: str
    name: str
    capacity_kg: float
    max_shift_hours: float = 8.0
    speed_kmh: float = 25.0
    depot_node_id: str = "DEPOT_01"

    def validate(self) -> List[str]:
        """Validate internal constraints."""
        errors = []
        if not self.vehicle_id or not str(self.vehicle_id).strip():
            errors.append("vehicle_id cannot be empty")
        if self.capacity_kg <= 0 or math.isnan(self.capacity_kg):
            errors.append(f"capacity_kg {self.capacity_kg} must be strictly positive")
        if self.max_shift_hours <= 0:
            errors.append(f"max_shift_hours {self.max_shift_hours} must be positive")
        return errors


@dataclass
class OperationalScenario:
    """Complete specification of an operational logistics cycle."""
    scenario_id: str
    description: str
    donors: List[DonorInput]
    ngos: List[NGOInput]
    vehicles: List[VehicleInput]
    depot_node_id: str = "DEPOT_01"
    depot_name: str = "SRM Kattankulathur Central Logistics Depot"
    depot_lat: float = 12.8230
    depot_lon: float = 80.0442
    service_duration_min: float = 15.0
    mandatory_safety_buffer_hours: float = 1.0
    enable_ml_perishability: bool = True
    enable_ml_surplus: bool = True
    enable_ml_demand: bool = True
    road_disruption_pair: Optional[Tuple[str, str]] = None  # If road blocked between two nodes

    def validate(self):
        """Validate complete scenario integrity."""
        all_errors = []
        donor_ids = set()
        for d in self.donors:
            errs = d.validate()
            if errs:
                all_errors.extend([f"Donor {d.donor_id}: {e}" for e in errs])
            if d.donor_id in donor_ids:
                all_errors.append(f"Duplicate donor_id: '{d.donor_id}'")
            donor_ids.add(d.donor_id)

        ngo_ids = set()
        for n in self.ngos:
            errs = n.validate()
            if errs:
                all_errors.extend([f"NGO {n.ngo_id}: {e}" for e in errs])
            if n.ngo_id in ngo_ids:
                all_errors.append(f"Duplicate ngo_id: '{n.ngo_id}'")
            ngo_ids.add(n.ngo_id)

        veh_ids = set()
        for v in self.vehicles:
            errs = v.validate()
            if errs:
                all_errors.extend([f"Vehicle {v.vehicle_id}: {e}" for e in errs])
            if v.vehicle_id in veh_ids:
                all_errors.append(f"Duplicate vehicle_id: '{v.vehicle_id}'")
            veh_ids.add(v.vehicle_id)

        if all_errors:
            raise SchemaValidationError("OperationalScenario", self.scenario_id, "; ".join(all_errors))


# =====================================================================
# 3. Prediction Output Contracts
# =====================================================================

@dataclass
class PredictionProvenance:
    """Scientific metadata and disclosure tags for ML model outputs."""
    model_name: str
    model_class: str
    target_variable: str
    provenance: str
    is_synthetic_benchmark: bool
    scientific_disclosure: str
    reported_r2_metric: float
    reported_rmse_metric: Optional[float] = None


@dataclass
class DonorPredictionResult:
    """Predicted surplus and remaining shelf-life output for a donor batch."""
    donor_id: str
    food_category: str
    effective_quantity_kg: float
    quantity_source: str             # "MEASURED_OPERATIONAL_INPUT" or "ML_SURPLUS_MODEL"
    predicted_surplus_kg: Optional[float]
    effective_shelf_life_hours: float
    shelf_life_source: str           # "REPORTED_OPERATIONAL_INPUT" or "ML_PERISHABILITY_ARRHENIUS"
    predicted_shelf_life_hours: Optional[float]
    provenance: Dict[str, Any] = field(default_factory=dict)


@dataclass
class NGOPredictionResult:
    """Demand estimate and capacity status for an NGO."""
    ngo_id: str
    effective_demand_kg: float
    demand_source: str               # "VERIFIED_BENEFICIARY_DEMAND" or "ML_DEMAND_MODEL"
    predicted_demand_kg: Optional[float]
    effective_storage_capacity_kg: float
    provenance: Dict[str, Any] = field(default_factory=dict)

