"""PAPS 2.0 (Priority-Aware Proportional Selection) Fair Food Allocation Engine."""

import math
import copy
from typing import Dict, List, Optional, Tuple
from src.allocation.models import (
    NGO, Donation, AllocationRecord, AllocationCycleResult, RejectionReason
)
from src.allocation.constraints import check_eligibility_and_compatibility
from src.allocation.metrics import evaluate_cycle_metrics


class PAPS2AllocationEngine:
    """
    Priority-Aware Proportional Selection (PAPS 2.0) Allocation Engine.

    Balances:
    1. Beneficiary vulnerability and operational urgency.
    2. Dynamic perishability & transit spoilage boundaries (Arrhenius kinetics).
    3. Multi-cycle historical equity and deficit debt credit.
    4. Anti-starvation boosting for consecutively bypassed charities.
    5. Storage capacity and minimum viable delivery batching.
    """

    def __init__(
        self,
        alpha_vulnerability: float = 1.0,
        gamma_fairness_debt: float = 1.5,
        beta_starvation: float = 0.5,
        kappa_friction: float = 0.25,
        min_drop_size_kg: float = 5.0,
        random_seed: int = 42,
        enforce_min_drop_size: bool = False
    ):
        self.alpha = alpha_vulnerability
        self.gamma = gamma_fairness_debt
        self.beta = beta_starvation
        self.kappa = kappa_friction
        self.min_drop_size_kg = min_drop_size_kg
        self.random_seed = random_seed
        # When True, drops smaller than min_drop_size_kg are not created unless they
        # complete the NGO's remaining demand. Default False keeps the audited
        # (results/phase_d) behaviour, where min_drop_size_kg was defined but unused.
        self.enforce_min_drop_size = enforce_min_drop_size

        # Internal state tracking for multi-cycle longitudinal simulations
        self.cycle_count = 0
        self.ngo_history: Dict[str, Dict[str, float]] = {}

    def _get_ngo_state(self, ngo: NGO) -> Tuple[float, int]:
        """Retrieve cumulative fulfillment ratio and consecutive starvation rounds."""
        if ngo.ngo_id not in self.ngo_history:
            return (ngo.historical_fulfillment_ratio, ngo.consecutive_starvation_rounds)
        hist = self.ngo_history[ngo.ngo_id]
        cum_demand = hist["cum_demand"]
        cum_fulfilled = hist["cum_fulfilled"]
        f_ratio = (cum_fulfilled / cum_demand) if cum_demand > 0 else 1.0
        return (min(1.0, f_ratio), int(hist["starvation_rounds"]))

    def _update_ngo_history(self, ngo_id: str, cycle_demand: float, cycle_fulfilled: float):
        """Update multi-cycle cumulative metrics and starvation counter."""
        if ngo_id not in self.ngo_history:
            self.ngo_history[ngo_id] = {
                "cum_demand": 0.0,
                "cum_fulfilled": 0.0,
                "starvation_rounds": 0
            }
        hist = self.ngo_history[ngo_id]
        hist["cum_demand"] += cycle_demand
        hist["cum_fulfilled"] += cycle_fulfilled

        if cycle_demand > 0.01:
            if cycle_fulfilled <= 0.01:
                hist["starvation_rounds"] += 1
            else:
                hist["starvation_rounds"] = 0

    def calculate_paps_weight(
        self,
        ngo: NGO,
        donation: Donation,
        distance_km: float
    ) -> Tuple[float, float, float, float]:
        """
        Calculate composite PAPS 2.0 allocation weight:
        W_ij = (p_i)^alpha * (1 - F_i + epsilon)^gamma * (1 + beta * S_i) * exp(-kappa * d_ij / RSL_j)

        Returns:
            (total_weight, vulnerability_component, fairness_debt_credit, perishability_friction)
        """
        f_ratio, starvation_rounds = self._get_ngo_state(ngo)

        # 1. Beneficiary vulnerability component
        v_comp = (max(1.0, ngo.vulnerability_weight)) ** self.alpha

        # 2. Historical fairness debt credit (higher for historically underserved NGOs)
        # Epsilon prevents zero weight for fully satisfied NGOs
        unfulfilled_ratio = max(0.05, 1.0 - f_ratio)
        debt_credit = (unfulfilled_ratio) ** self.gamma

        # 3. Anti-starvation booster
        starvation_boost = 1.0 + (self.beta * starvation_rounds)

        # 4. Perishability-distance friction penalty
        # Cooked food with 2h RSL heavily penalizes distance; shelf-stable goods have near-zero friction
        rsl_effective = max(1.0, donation.remaining_shelf_life_hours)
        friction = math.exp(-self.kappa * (distance_km / rsl_effective))

        composite_weight = v_comp * debt_credit * starvation_boost * friction
        return (composite_weight, v_comp, debt_credit * starvation_boost, friction)

    def allocate(
        self,
        cycle_id: str,
        donations: List[Donation],
        ngos: List[NGO],
        distance_matrix: Optional[Dict[str, Dict[str, float]]] = None
    ) -> AllocationCycleResult:
        """
        Execute PAPS 2.0 Fair Food Allocation on a set of donations and NGOs.
        """
        self.cycle_count += 1
        active_ngos = copy.deepcopy(ngos)
        active_donations = copy.deepcopy(donations)
        allocations: List[AllocationRecord] = []
        rejections: List[AllocationRecord] = []

        # Sort donations deterministically: most perishable first (lowest RSL), then donation ID
        active_donations.sort(key=lambda d: (d.remaining_shelf_life_hours, d.donation_id))
        total_donated_kg = sum(d.quantity_kg for d in active_donations)

        # Track cycle allocations per NGO
        cycle_alloc_by_ngo: Dict[str, float] = {ngo.ngo_id: 0.0 for ngo in active_ngos}

        for donation in active_donations:
            if donation.remaining_quantity_kg <= 0.001:
                continue

            # Step 1: Filter eligible candidates and evaluate constraints
            candidate_pool = []
            for ngo in active_ngos:
                dist = None
                if distance_matrix and donation.donor_id in distance_matrix:
                    dist = distance_matrix[donation.donor_id].get(ngo.ngo_id)

                is_ok, reason, explanation, d_km, t_hours = check_eligibility_and_compatibility(
                    ngo, donation, distance_km=dist
                )

                if is_ok:
                    w, v_c, d_c, f_c = self.calculate_paps_weight(ngo, donation, d_km)
                    candidate_pool.append({
                        "ngo": ngo,
                        "distance_km": d_km,
                        "transit_hours": t_hours,
                        "safety_margin": donation.remaining_shelf_life_hours - t_hours,
                        "weight": w,
                        "vulnerability_comp": v_c,
                        "fairness_debt_credit": d_c,
                        "friction_comp": f_c
                    })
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
                        audit_explanation=f"PAPS 2.0: {explanation}"
                    ))

            if not candidate_pool:
                continue

            # Step 2: Priority-Aware Proportional Allocation with iterative redistribution
            # Iteratively allocate until supply exhausted or all candidates saturated
            iteration = 0
            max_iterations = 10

            while donation.remaining_quantity_kg > 0.01 and iteration < max_iterations:
                iteration += 1

                # Active candidates with unmet demand and capacity
                active_candidates = [
                    c for c in candidate_pool
                    if c["ngo"].remaining_demand_kg > 0.01 and c["ngo"].remaining_storage_capacity_kg > 0.01
                ]
                if not active_candidates:
                    break

                total_weight = sum(c["weight"] for c in active_candidates)
                if total_weight <= 1e-9:
                    break

                allocated_in_iteration = 0.0
                round_supply = donation.remaining_quantity_kg

                for cand in active_candidates:
                    ngo = cand["ngo"]
                    share = cand["weight"] / total_weight
                    nominal_qty = round_supply * share

                    # Feasible quantity clamped by demand, capacity, and remaining supply
                    feasible_qty = min(
                        nominal_qty,
                        donation.remaining_quantity_kg,
                        ngo.remaining_demand_kg,
                        ngo.remaining_storage_capacity_kg
                    )

                    # Enforce minimum drop size if possible
                    effective_drop_min = min(donation.minimum_drop_size_kg, donation.remaining_quantity_kg)
                    if feasible_qty < effective_drop_min and iteration == 1:
                        # On first iteration, if proportional share is below drop size,
                        # allow if remaining demand is smaller, otherwise hold for residual or pool
                        if feasible_qty < min(ngo.remaining_demand_kg, 2.0):
                            feasible_qty = 0.0

                    if self.enforce_min_drop_size and feasible_qty > 0.01:
                        already = any(a.donation_id == donation.donation_id and a.ngo_id == ngo.ngo_id
                                      for a in allocations)
                        completes_need = feasible_qty >= ngo.remaining_demand_kg - 0.01
                        if (not already and not completes_need
                                and feasible_qty < self.min_drop_size_kg - 1e-9):
                            feasible_qty = 0.0

                    if feasible_qty > 0.01:
                        donation.remaining_quantity_kg -= feasible_qty
                        ngo.current_inventory_kg += feasible_qty
                        cycle_alloc_by_ngo[ngo.ngo_id] += feasible_qty
                        allocated_in_iteration += feasible_qty

                        allocations.append(AllocationRecord(
                            donation_id=donation.donation_id,
                            donor_id=donation.donor_id,
                            ngo_id=ngo.ngo_id,
                            ngo_name=ngo.name,
                            food_category=donation.food_category.value,
                            allocated_kg=round(feasible_qty, 2),
                            remaining_shelf_life_hours=donation.remaining_shelf_life_hours,
                            distance_km=round(cand["distance_km"], 2),
                            estimated_transit_hours=round(cand["transit_hours"], 2),
                            safety_margin_hours=round(cand["safety_margin"], 2),
                            priority_score_used=round(cand["weight"], 4),
                            fairness_debt_credit=round(cand["fairness_debt_credit"], 4),
                            rejection_reason=RejectionReason.NONE,
                            audit_explanation=(
                                f"PAPS 2.0: Allocated {feasible_qty:.2f} kg (Share {share*100:.1f}%, "
                                f"Weight {cand['weight']:.3f}, Debt Credit {cand['fairness_debt_credit']:.2f}, "
                                f"Safety Margin {cand['safety_margin']:.1f}h)."
                            )
                        ))

                if allocated_in_iteration <= 0.01:
                    # No candidate could absorb additional food in this round
                    break

        # Step 3: Consolidate multi-allocations to same NGO from same donation if any
        consolidated_allocations: List[AllocationRecord] = []
        alloc_map: Dict[Tuple[str, str], AllocationRecord] = {}

        for rec in allocations:
            key = (rec.donation_id, rec.ngo_id)
            if key not in alloc_map:
                alloc_map[key] = copy.deepcopy(rec)
            else:
                existing = alloc_map[key]
                existing.allocated_kg = round(existing.allocated_kg + rec.allocated_kg, 2)
                existing.audit_explanation += f" + Redistribution {rec.allocated_kg:.2f} kg."

        consolidated_allocations = list(alloc_map.values())

        # Step 4: Update multi-cycle state for longitudinal fairness tracking
        for ngo in active_ngos:
            fulfilled = cycle_alloc_by_ngo.get(ngo.ngo_id, 0.0)
            self._update_ngo_history(ngo.ngo_id, ngo.daily_demand_kg, fulfilled)

        return evaluate_cycle_metrics(
            cycle_id=cycle_id,
            algorithm="PAPS 2.0 (Fair Food Allocation)",
            ngos=active_ngos,
            total_donated_kg=total_donated_kg,
            allocations=consolidated_allocations,
            rejections=rejections
        )

