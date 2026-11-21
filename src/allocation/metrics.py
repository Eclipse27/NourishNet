"""Mathematical formulations for fairness, efficiency, equity, and operational metrics in food rescue allocation."""

import numpy as np
from typing import Dict, List, Optional
from src.allocation.models import NGO, AllocationRecord, AllocationCycleResult, RejectionReason


def compute_jains_fairness_index(fulfillment_ratios: List[float]) -> float:
    """
    Compute Jain's Fairness Index:
    J = (sum(x_i))^2 / (n * sum(x_i^2))

    Bounded in [1/n, 1.0], where 1.0 indicates perfect fairness.
    If all ratios are zero, returns 1.0 (equally unfulfilled).
    """
    n = len(fulfillment_ratios)
    if n == 0:
        return 1.0
    arr = np.array(fulfillment_ratios, dtype=float)
    sum_val = float(np.sum(arr))
    sum_sq = float(np.sum(arr ** 2))

    if sum_sq <= 1e-12:
        return 1.0

    jfi = (sum_val ** 2) / (n * sum_sq)
    return float(np.clip(jfi, 1.0 / n, 1.0))


def compute_gini_coefficient(values: List[float]) -> float:
    """
    Compute the Gini coefficient of inequality:
    G = sum_i sum_j |x_i - x_j| / (2 * n * sum(x_i))

    0.0 = perfect equality, 1.0 = maximal inequality.
    """
    n = len(values)
    if n <= 1:
        return 0.0
    arr = np.array(values, dtype=float)
    if np.all(arr <= 1e-9):
        return 0.0
    arr = np.sort(arr)
    index = np.arange(1, n + 1)
    return float((2.0 * np.sum(index * arr) / (n * np.sum(arr))) - ((n + 1.0) / n))


def compute_hhi_concentration(allocated_quantities: List[float]) -> float:
    """
    Compute Herfindahl-Hirschman Index (HHI) of allocation distribution:
    HHI = sum((x_i / sum(x_k))^2)

    Ranges from 1/n (perfectly even) to 1.0 (single entity receives all).
    """
    arr = np.array(allocated_quantities, dtype=float)
    total = np.sum(arr)
    if total <= 1e-9:
        return 0.0
    shares = arr / total
    return float(np.sum(shares ** 2))


def evaluate_cycle_metrics(
    cycle_id: str,
    algorithm: str,
    ngos: List[NGO],
    total_donated_kg: float,
    allocations: List[AllocationRecord],
    rejections: List[AllocationRecord],
    risk_shelf_life_threshold_hours: float = 3.0
) -> AllocationCycleResult:
    """
    Synthesize complete performance and fairness scorecard for an allocation cycle.
    """
    # Sum allocations by NGO
    ngo_allocated_map: Dict[str, float] = {ngo.ngo_id: 0.0 for ngo in ngos}
    for rec in allocations:
        ngo_allocated_map[rec.ngo_id] = ngo_allocated_map.get(rec.ngo_id, 0.0) + rec.allocated_kg

    total_allocated_kg = float(sum(rec.allocated_kg for rec in allocations))
    total_unallocated_kg = max(0.0, total_donated_kg - total_allocated_kg)
    total_demand_kg = float(sum(ngo.daily_demand_kg for ngo in ngos))
    total_fulfilled_demand_kg = float(sum(min(ngo_allocated_map[ngo.ngo_id], ngo.daily_demand_kg) for ngo in ngos))

    # Fulfillment ratios f_i = allocated_i / demand_i
    fulfillment_ratios = [
        min(1.0, ngo_allocated_map[ngo.ngo_id] / max(0.001, ngo.daily_demand_kg))
        for ngo in ngos
    ]

    # Starvation count: active NGOs with demand > 0 that received 0 kg
    active_ngos_with_demand = [ngo for ngo in ngos if ngo.daily_demand_kg > 0.01 and ngo.is_active]
    starving_ngos = [
        ngo for ngo in active_ngos_with_demand
        if ngo_allocated_map.get(ngo.ngo_id, 0.0) <= 0.001
    ]
    starvation_rate_pct = (
        (len(starving_ngos) / len(active_ngos_with_demand) * 100.0)
        if active_ngos_with_demand else 0.0
    )

    # Expiry-risk exposure: fraction of allocated food delivered with slim margin (< threshold hours)
    at_risk_kg = sum(
        rec.allocated_kg for rec in allocations
        if rec.safety_margin_hours < risk_shelf_life_threshold_hours
    )
    expiry_risk_pct = (
        (at_risk_kg / total_allocated_kg * 100.0)
        if total_allocated_kg > 0 else 0.0
    )

    # Constraint violations
    capacity_violations = sum(
        1 for ngo in ngos
        if ngo_allocated_map[ngo.ngo_id] > ngo.storage_capacity_kg + 0.01
    )
    ineligible_allocations = sum(
        1 for rec in allocations
        if rec.rejection_reason != RejectionReason.NONE
    )

    # High-level indices
    alloc_eff_pct = (total_allocated_kg / total_donated_kg * 100.0) if total_donated_kg > 0 else 0.0
    demand_fulf_pct = (total_fulfilled_demand_kg / total_demand_kg * 100.0) if total_demand_kg > 0 else 0.0
    jfi = compute_jains_fairness_index(fulfillment_ratios)
    gini = compute_gini_coefficient(fulfillment_ratios)
    hhi = compute_hhi_concentration(list(ngo_allocated_map.values()))

    return AllocationCycleResult(
        cycle_id=cycle_id,
        algorithm=algorithm,
        total_donated_kg=round(total_donated_kg, 2),
        total_allocated_kg=round(total_allocated_kg, 2),
        total_unallocated_kg=round(total_unallocated_kg, 2),
        total_demand_kg=round(total_demand_kg, 2),
        total_fulfilled_demand_kg=round(total_fulfilled_demand_kg, 2),
        allocation_efficiency_pct=round(alloc_eff_pct, 2),
        demand_fulfillment_pct=round(demand_fulf_pct, 2),
        jains_fairness_index=round(jfi, 4),
        gini_coefficient=round(gini, 4),
        hhi_concentration=round(hhi, 4),
        starvation_rate_pct=round(starvation_rate_pct, 2),
        expiry_risk_exposure_pct=round(expiry_risk_pct, 2),
        capacity_violations=capacity_violations,
        ineligible_allocations=ineligible_allocations,
        allocations=allocations,
        rejections=rejections
    )
