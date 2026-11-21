"""Fairness-aware allocation algorithms (PAPS 2.0)."""

from src.allocation.models import (
    NGO, Donation, FoodCategory, DietaryType, RejectionReason,
    AllocationRecord, AllocationCycleResult
)
from src.allocation.constraints import (
    check_eligibility_and_compatibility,
    haversine_distance_km,
    estimate_transit_time_hours
)
from src.allocation.metrics import (
    compute_jains_fairness_index,
    compute_gini_coefficient,
    compute_hhi_concentration,
    evaluate_cycle_metrics
)
from src.allocation.engine import PAPS2AllocationEngine
from src.allocation.baselines import (
    run_fcfs_allocation,
    run_hpf_allocation,
    run_proportional_allocation
)
from src.allocation.interface import allocate_donations_api

__all__ = [
    "NGO",
    "Donation",
    "FoodCategory",
    "DietaryType",
    "RejectionReason",
    "AllocationRecord",
    "AllocationCycleResult",
    "PAPS2AllocationEngine",
    "run_fcfs_allocation",
    "run_hpf_allocation",
    "run_proportional_allocation",
    "allocate_donations_api",
    "compute_jains_fairness_index",
    "compute_gini_coefficient",
    "compute_hhi_concentration",
    "check_eligibility_and_compatibility",
    "haversine_distance_km",
    "estimate_transit_time_hours",
]
