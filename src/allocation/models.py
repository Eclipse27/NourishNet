"""Data models and entity definitions for the PAPS 2.0 fair food allocation engine."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set


class FoodCategory(str, Enum):
    """Food categories aligned with Phase A research taxonomy."""
    COOKED_MEALS = "Cooked_Meals"      # Rice/Curry, Biryani (high perishability, 2-6h)
    DAIRY_PANEER = "Dairy_Paneer"      # Milk, Yogurt, Paneer (cold chain, 4-24h)
    BAKERY_PASTRY = "Bakery_Pastry"    # Bread, Pastry (ambient, 24-48h)
    FRESH_PRODUCE = "Fresh_Produce"    # Fruit, Vegetables (ambient/cool, 48-96h)
    PACKAGED_PANTRY = "Packaged_Pantry"# Grains, Canned goods, Pulses (ambient, > 720h)


class DietaryType(str, Enum):
    """Dietary classifications for compatibility filtering."""
    VEGETARIAN = "Vegetarian"
    NON_VEGETARIAN = "Non_Vegetarian"
    VEGAN = "Vegan"
    HALAL = "Halal"
    ANY = "Any"


class RejectionReason(str, Enum):
    """Standardized causal rejection and filtering reason codes."""
    NONE = "None"
    NOT_VERIFIED = "NGO_NOT_VERIFIED_OR_INACTIVE"
    CATEGORY_INCOMPATIBLE = "CATEGORY_OR_DIETARY_INCOMPATIBLE"
    PERISHABILITY_EXPIRED_IN_TRANSIT = "SHELF_LIFE_EXCEEDED_BY_TRANSIT"
    CAPACITY_EXCEEDED = "RECIPIENT_STORAGE_CAPACITY_EXCEEDED"
    DEMAND_ALREADY_SATISFIED = "RECIPIENT_DEMAND_ALREADY_SATISFIED"
    BELOW_MINIMUM_BATCH_SIZE = "ALLOCATION_BELOW_MIN_BATCH_THRESHOLD"
    DISTANCE_UNFEASIBLE = "DISTANCE_EXCEEDS_RESCUE_RADIUS"
    DEPLETED_SUPPLY = "DONATION_SUPPLY_EXHAUSTED"


@dataclass
class NGO:
    """Recipient community organization / charity node."""
    ngo_id: str
    name: str
    lat: float
    lon: float
    daily_demand_kg: float
    storage_capacity_kg: float
    current_inventory_kg: float = 0.0
    vulnerability_weight: float = 1.0     # Baseline priority [1.0, 2.0]
    accepted_categories: Set[str] = field(default_factory=lambda: {c.value for c in FoodCategory})
    accepted_dietary: Set[str] = field(default_factory=lambda: {DietaryType.ANY.value, DietaryType.VEGETARIAN.value, DietaryType.NON_VEGETARIAN.value})
    is_verified: bool = True
    is_active: bool = True
    consecutive_starvation_rounds: int = 0
    historical_demand_kg: float = 0.0
    historical_fulfilled_kg: float = 0.0

    @property
    def remaining_demand_kg(self) -> float:
        """Net demand unsatisfied in current cycle."""
        return max(0.0, self.daily_demand_kg - self.current_inventory_kg)

    @property
    def remaining_storage_capacity_kg(self) -> float:
        """Net available storage capacity."""
        return max(0.0, self.storage_capacity_kg - self.current_inventory_kg)

    @property
    def historical_fulfillment_ratio(self) -> float:
        """Cumulative historical fulfillment fraction [0.0, 1.0]."""
        if self.historical_demand_kg <= 0:
            return 1.0
        return min(1.0, self.historical_fulfilled_kg / self.historical_demand_kg)


@dataclass
class Donation:
    """Available perishable or shelf-stable food donation batch."""
    donation_id: str
    donor_id: str
    donor_name: str
    donor_lat: float
    donor_lon: float
    food_category: FoodCategory
    dietary_type: DietaryType
    quantity_kg: float
    remaining_shelf_life_hours: float
    requires_cold_chain: bool = False
    minimum_drop_size_kg: float = 5.0

    remaining_quantity_kg: float = field(init=False)

    def __post_init__(self):
        self.remaining_quantity_kg = self.quantity_kg


@dataclass
class AllocationRecord:
    """Individual allocation pairing donation j -> NGO i."""
    donation_id: str
    donor_id: str
    ngo_id: str
    ngo_name: str
    food_category: str
    allocated_kg: float
    remaining_shelf_life_hours: float
    distance_km: float
    estimated_transit_hours: float
    safety_margin_hours: float
    priority_score_used: float
    fairness_debt_credit: float
    rejection_reason: RejectionReason = RejectionReason.NONE
    audit_explanation: str = ""


@dataclass
class AllocationCycleResult:
    """Summary of decisions produced in a single allocation cycle."""
    cycle_id: str
    algorithm: str
    total_donated_kg: float
    total_allocated_kg: float
    total_unallocated_kg: float
    total_demand_kg: float
    total_fulfilled_demand_kg: float
    allocation_efficiency_pct: float
    demand_fulfillment_pct: float
    jains_fairness_index: float
    gini_coefficient: float
    hhi_concentration: float
    starvation_rate_pct: float
    expiry_risk_exposure_pct: float
    capacity_violations: int
    ineligible_allocations: int
    allocations: List[AllocationRecord] = field(default_factory=list)
    rejections: List[AllocationRecord] = field(default_factory=list)

