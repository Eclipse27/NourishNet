"""Baseline food allocation engines: First-Come-First-Served (FCFS), Highest-Priority-First (HPF), and Pure Proportional."""

import copy
from typing import Dict, List, Optional
from src.allocation.models import NGO, Donation, AllocationRecord, AllocationCycleResult, RejectionReason
from src.allocation.constraints import check_eligibility_and_compatibility
from src.allocation.metrics import evaluate_cycle_metrics


def run_fcfs_allocation(
    cycle_id: str,
    donations: List[Donation],
    ngos: List[NGO],
    distance_matrix: Optional[Dict[str, Dict[str, float]]] = None
) -> AllocationCycleResult:
    """
    First-Come-First-Served (FCFS) Allocation Baseline.
    Iterates sequentially through NGOs in submission order, greedily fulfilling demand.
    """
    active_ngos = copy.deepcopy(ngos)
    active_donations = copy.deepcopy(donations)
    allocations: List[AllocationRecord] = []
    rejections: List[AllocationRecord] = []

    # Sort donations by perishability (most urgent shelf life first)
    active_donations.sort(key=lambda d: d.remaining_shelf_life_hours)
    total_donated_kg = sum(d.quantity_kg for d in active_donations)

    for donation in active_donations:
        if donation.remaining_quantity_kg <= 0.001:
            continue

        for ngo in active_ngos:
            if donation.remaining_quantity_kg <= 0.001:
                break

            dist = None
            if distance_matrix and donation.donor_id in distance_matrix:
                dist = distance_matrix[donation.donor_id].get(ngo.ngo_id)

            is_ok, reason, explanation, d_km, t_hours = check_eligibility_and_compatibility(
                ngo, donation, distance_km=dist
            )

            if not is_ok:
                rejections.append(AllocationRecord(
                    donation_id=donation.donation_id,
                    donor_id=donation.donor_id,
                    ngo_id=ngo.ngo_id,
                    ngo_name=ngo.name,
                    food_category=donation.food_category.value,
                    allocated_kg=0.0,
                    remaining_shelf_life_hours=donation.remaining_shelf_life_hours,
                    distance_km=d_km,
                    estimated_transit_hours=t_hours,
                    safety_margin_hours=donation.remaining_shelf_life_hours - t_hours,
                    priority_score_used=ngo.vulnerability_weight,
                    fairness_debt_credit=1.0,
                    rejection_reason=reason,
                    audit_explanation=f"FCFS: {explanation}"
                ))
                continue

            # Greedy allocation: take as much as needed and available up to storage capacity
            alloc_kg = min(
                donation.remaining_quantity_kg,
                ngo.remaining_demand_kg,
                ngo.remaining_storage_capacity_kg
            )

            if alloc_kg < donation.minimum_drop_size_kg and donation.remaining_quantity_kg >= donation.minimum_drop_size_kg:
                # If below drop size, FCFS skips or rounds down
                continue

            if alloc_kg > 0.001:
                donation.remaining_quantity_kg -= alloc_kg
                ngo.current_inventory_kg += alloc_kg
                safety_margin = donation.remaining_shelf_life_hours - t_hours

                allocations.append(AllocationRecord(
                    donation_id=donation.donation_id,
                    donor_id=donation.donor_id,
                    ngo_id=ngo.ngo_id,
                    ngo_name=ngo.name,
                    food_category=donation.food_category.value,
                    allocated_kg=round(alloc_kg, 2),
                    remaining_shelf_life_hours=donation.remaining_shelf_life_hours,
                    distance_km=round(d_km, 2),
                    estimated_transit_hours=round(t_hours, 2),
                    safety_margin_hours=round(safety_margin, 2),
                    priority_score_used=ngo.vulnerability_weight,
                    fairness_debt_credit=1.0,
                    rejection_reason=RejectionReason.NONE,
                    audit_explanation=f"FCFS: First-in-queue allocation of {alloc_kg:.2f} kg."
                ))

    return evaluate_cycle_metrics(cycle_id, "First-Come-First-Served (FCFS)", active_ngos, total_donated_kg, allocations, rejections)


def run_hpf_allocation(
    cycle_id: str,
    donations: List[Donation],
    ngos: List[NGO],
    distance_matrix: Optional[Dict[str, Dict[str, float]]] = None
) -> AllocationCycleResult:
    """
    Highest-Priority-First (HPF / Greedy Priority) Baseline.
    Greedily satisfies NGOs strictly in descending order of vulnerability weight.
    """
    active_ngos = copy.deepcopy(ngos)
    active_donations = copy.deepcopy(donations)
    allocations: List[AllocationRecord] = []
    rejections: List[AllocationRecord] = []

    active_donations.sort(key=lambda d: d.remaining_shelf_life_hours)
    total_donated_kg = sum(d.quantity_kg for d in active_donations)

    # Sort NGOs by priority weight descending
    active_ngos.sort(key=lambda n: n.vulnerability_weight, reverse=True)

    for donation in active_donations:
        if donation.remaining_quantity_kg <= 0.001:
            continue

        for ngo in active_ngos:
            if donation.remaining_quantity_kg <= 0.001:
                break

            dist = None
            if distance_matrix and donation.donor_id in distance_matrix:
                dist = distance_matrix[donation.donor_id].get(ngo.ngo_id)

            is_ok, reason, explanation, d_km, t_hours = check_eligibility_and_compatibility(
                ngo, donation, distance_km=dist
            )

            if not is_ok:
                rejections.append(AllocationRecord(
                    donation_id=donation.donation_id,
                    donor_id=donation.donor_id,
                    ngo_id=ngo.ngo_id,
                    ngo_name=ngo.name,
                    food_category=donation.food_category.value,
                    allocated_kg=0.0,
                    remaining_shelf_life_hours=donation.remaining_shelf_life_hours,
                    distance_km=d_km,
                    estimated_transit_hours=t_hours,
                    safety_margin_hours=donation.remaining_shelf_life_hours - t_hours,
                    priority_score_used=ngo.vulnerability_weight,
                    fairness_debt_credit=1.0,
                    rejection_reason=reason,
                    audit_explanation=f"HPF: {explanation}"
                ))
                continue

            alloc_kg = min(
                donation.remaining_quantity_kg,
                ngo.remaining_demand_kg,
                ngo.remaining_storage_capacity_kg
            )

            if alloc_kg < donation.minimum_drop_size_kg and donation.remaining_quantity_kg >= donation.minimum_drop_size_kg:
                continue

            if alloc_kg > 0.001:
                donation.remaining_quantity_kg -= alloc_kg
                ngo.current_inventory_kg += alloc_kg
                safety_margin = donation.remaining_shelf_life_hours - t_hours

                allocations.append(AllocationRecord(
                    donation_id=donation.donation_id,
                    donor_id=donation.donor_id,
                    ngo_id=ngo.ngo_id,
                    ngo_name=ngo.name,
                    food_category=donation.food_category.value,
                    allocated_kg=round(alloc_kg, 2),
                    remaining_shelf_life_hours=donation.remaining_shelf_life_hours,
                    distance_km=round(d_km, 2),
                    estimated_transit_hours=round(t_hours, 2),
                    safety_margin_hours=round(safety_margin, 2),
                    priority_score_used=ngo.vulnerability_weight,
                    fairness_debt_credit=1.0,
                    rejection_reason=RejectionReason.NONE,
                    audit_explanation=f"HPF: Priority-greedy allocation of {alloc_kg:.2f} kg (Priority: {ngo.vulnerability_weight:.2f})."
                ))

    return evaluate_cycle_metrics(cycle_id, "Highest-Priority-First (HPF)", active_ngos, total_donated_kg, allocations, rejections)


def run_proportional_allocation(
    cycle_id: str,
    donations: List[Donation],
    ngos: List[NGO],
    distance_matrix: Optional[Dict[str, Dict[str, float]]] = None
) -> AllocationCycleResult:
    """
    Pure Proportional Allocation Baseline.
    Splits available quantity strictly in proportion to current nominal demand.
    """
    active_ngos = copy.deepcopy(ngos)
    active_donations = copy.deepcopy(donations)
    allocations: List[AllocationRecord] = []
    rejections: List[AllocationRecord] = []

    active_donations.sort(key=lambda d: d.remaining_shelf_life_hours)
    total_donated_kg = sum(d.quantity_kg for d in active_donations)

    for donation in active_donations:
        if donation.remaining_quantity_kg <= 0.001:
            continue

        # Find eligible NGOs
        eligible_candidates = []
        for ngo in active_ngos:
            dist = None
            if distance_matrix and donation.donor_id in distance_matrix:
                dist = distance_matrix[donation.donor_id].get(ngo.ngo_id)

            is_ok, reason, explanation, d_km, t_hours = check_eligibility_and_compatibility(
                ngo, donation, distance_km=dist
            )

            if is_ok:
                eligible_candidates.append((ngo, d_km, t_hours))
            else:
                rejections.append(AllocationRecord(
                    donation_id=donation.donation_id,
                    donor_id=donation.donor_id,
                    ngo_id=ngo.ngo_id,
                    ngo_name=ngo.name,
                    food_category=donation.food_category.value,
                    allocated_kg=0.0,
                    remaining_shelf_life_hours=donation.remaining_shelf_life_hours,
                    distance_km=d_km,
                    estimated_transit_hours=t_hours,
                    safety_margin_hours=donation.remaining_shelf_life_hours - t_hours,
                    priority_score_used=ngo.vulnerability_weight,
                    fairness_debt_credit=1.0,
                    rejection_reason=reason,
                    audit_explanation=f"Proportional: {explanation}"
                ))

        if not eligible_candidates:
            continue

        total_demand = sum(ngo.remaining_demand_kg for ngo, _, _ in eligible_candidates)
        if total_demand <= 0.001:
            continue

        for ngo, d_km, t_hours in eligible_candidates:
            if donation.remaining_quantity_kg <= 0.001:
                break

            share = ngo.remaining_demand_kg / total_demand
            nominal_alloc = donation.quantity_kg * share
            actual_alloc = min(
                nominal_alloc,
                donation.remaining_quantity_kg,
                ngo.remaining_demand_kg,
                ngo.remaining_storage_capacity_kg
            )

            if actual_alloc > 0.001:
                donation.remaining_quantity_kg -= actual_alloc
                ngo.current_inventory_kg += actual_alloc
                safety_margin = donation.remaining_shelf_life_hours - t_hours

                allocations.append(AllocationRecord(
                    donation_id=donation.donation_id,
                    donor_id=donation.donor_id,
                    ngo_id=ngo.ngo_id,
                    ngo_name=ngo.name,
                    food_category=donation.food_category.value,
                    allocated_kg=round(actual_alloc, 2),
                    remaining_shelf_life_hours=donation.remaining_shelf_life_hours,
                    distance_km=round(d_km, 2),
                    estimated_transit_hours=round(t_hours, 2),
                    safety_margin_hours=round(safety_margin, 2),
                    priority_score_used=ngo.vulnerability_weight,
                    fairness_debt_credit=1.0,
                    rejection_reason=RejectionReason.NONE,
                    audit_explanation=f"Proportional: Share {share*100:.1f}% based purely on demand ({actual_alloc:.2f} kg)."
                ))

    return evaluate_cycle_metrics(cycle_id, "Pure Proportional", active_ngos, total_donated_kg, allocations, rejections)

