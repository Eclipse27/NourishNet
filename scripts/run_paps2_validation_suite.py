"""PAPS 2.0 Comprehensive Independent Validation Suite."""

import os
import sys
import copy
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath("."))

from src.allocation.models import (
    NGO, Donation, FoodCategory, DietaryType, RejectionReason, AllocationRecord, AllocationCycleResult
)
from src.allocation.constraints import haversine_distance_km
from src.allocation.metrics import (
    compute_jains_fairness_index, compute_gini_coefficient, compute_hhi_concentration
)
from src.allocation.engine import PAPS2AllocationEngine
from src.allocation.baselines import (
    run_fcfs_allocation, run_hpf_allocation, run_proportional_allocation
)
from scripts.run_paps2_experiments import load_chennai_benchmark


def run_metric_edge_cases():
    """Evaluate metric mathematical edge cases and zero-denominator handling."""
    print("--- 1. Evaluating Metric Mathematical Edge Cases ---")
    results = []

    # Case 1: All NGOs equal fulfillment
    f1 = [0.5, 0.5, 0.5, 0.5]
    results.append({
        "case_id": "Case_1_Equal_Fulfillment",
        "description": "All 4 NGOs receive exactly 50% fulfillment",
        "inputs": str(f1),
        "jains_fairness_index": compute_jains_fairness_index(f1),
        "gini_coefficient": compute_gini_coefficient(f1),
        "hhi_concentration": compute_hhi_concentration(f1),
        "expected_behavior": "J=1.0, G=0.0, HHI=0.25 (Perfect equity)"
    })

    # Case 2: One NGO monopolizes all food
    f2 = [1.0, 0.0, 0.0, 0.0]
    results.append({
        "case_id": "Case_2_Total_Monopoly",
        "description": "1 NGO gets 100%, 3 get 0%",
        "inputs": str(f2),
        "jains_fairness_index": compute_jains_fairness_index(f2),
        "gini_coefficient": compute_gini_coefficient(f2),
        "hhi_concentration": compute_hhi_concentration(f2),
        "expected_behavior": "J=0.25 (1/n), G=0.75, HHI=1.0 (Maximal inequality)"
    })

    # Case 3: All NGOs receive zero (total supply exhaustion / blackout)
    f3 = [0.0, 0.0, 0.0, 0.0]
    results.append({
        "case_id": "Case_3_Zero_Allocation_Blackout",
        "description": "All NGOs receive 0 kg (supply = 0)",
        "inputs": str(f3),
        "jains_fairness_index": compute_jains_fairness_index(f3),
        "gini_coefficient": compute_gini_coefficient(f3),
        "hhi_concentration": compute_hhi_concentration(f3),
        "expected_behavior": "J=1.0 (equally unfulfilled), G=0.0, HHI=0.0 (Handled safely)"
    })

    # Case 4: Unequal demand with proportional fulfillment
    # Demands: [200, 100, 50, 50], Allocations: [100, 50, 25, 25] (all 50%)
    f4_ratios = [100/200, 50/100, 25/50, 25/50]
    f4_raw_kg = [100.0, 50.0, 25.0, 25.0]
    results.append({
        "case_id": "Case_4a_Unequal_Demand_Fulfillment_Ratios",
        "description": "Heterogeneous demands [200, 100, 50, 50] all fulfilled at 50%",
        "inputs": str(f4_ratios),
        "jains_fairness_index": compute_jains_fairness_index(f4_ratios),
        "gini_coefficient": compute_gini_coefficient(f4_ratios),
        "hhi_concentration": compute_hhi_concentration(f4_ratios),
        "expected_behavior": "J=1.0 (Proportionally perfectly fair)"
    })
    results.append({
        "case_id": "Case_4b_Unequal_Demand_Raw_Kg_Flawed",
        "description": "Same allocation evaluated on absolute kg [100, 50, 25, 25]",
        "inputs": str(f4_raw_kg),
        "jains_fairness_index": compute_jains_fairness_index(f4_raw_kg),
        "gini_coefficient": compute_gini_coefficient(f4_raw_kg),
        "hhi_concentration": compute_hhi_concentration(f4_raw_kg),
        "expected_behavior": "J=0.727 (Artificially penalizes larger scale charities)"
    })

    # Case 5: Unequal storage capacities (clamping)
    f5 = [0.20, 0.80, 0.80, 0.80]
    results.append({
        "case_id": "Case_5_Storage_Capacity_Clamping",
        "description": "1 NGO clamped at 20% by storage, 3 receive 80%",
        "inputs": str(f5),
        "jains_fairness_index": compute_jains_fairness_index(f5),
        "gini_coefficient": compute_gini_coefficient(f5),
        "hhi_concentration": compute_hhi_concentration(f5),
        "expected_behavior": "J=0.8622, G=0.1731 (Reflects physical storage constraint)"
    })

    # Case 6: Mixture of eligible (2) and ineligible (2) NGOs
    f6 = [0.50, 0.50, 0.0, 0.0]
    results.append({
        "case_id": "Case_6_Ineligible_Exclusion_Impact",
        "description": "2 NGOs eligible and 50% fulfilled; 2 ineligible receiving 0",
        "inputs": str(f6),
        "jains_fairness_index": compute_jains_fairness_index(f6),
        "gini_coefficient": compute_gini_coefficient(f6),
        "hhi_concentration": compute_hhi_concentration(f6),
        "expected_behavior": "J=0.50 across total network; J=1.0 across eligible pool"
    })

    df_metrics = pd.DataFrame(results)
    out_path = "results/paps2_validation/paps2_metric_validation.csv"
    df_metrics.to_csv(out_path, index=False)
    print(f"Saved {out_path}")
    return df_metrics


def run_baseline_revalidation():
    """Re-validate all 4 baselines on identical scenario inputs and verify conservation laws."""
    print("\n--- 2. Re-validating Baselines & Conservation Laws ---")
    base_ngos, don_nodes, dist_matrix = load_chennai_benchmark()

    # Define standard benchmark scenario
    donations = [
        Donation("DON_REV_1", "DON_01", "Tech Park", 12.8242, 80.0458, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 150.0, 4.0),
        Donation("DON_REV_2", "DON_03", "Potheri Banquet", 12.8278, 80.0490, FoodCategory.COOKED_MEALS, DietaryType.NON_VEGETARIAN, 120.0, 3.5),
        Donation("DON_REV_3", "DON_05", "Tambaram Convention", 12.9249, 80.1280, FoodCategory.BAKERY_PASTRY, DietaryType.VEGETARIAN, 80.0, 24.0),
    ]
    total_supply = sum(d.quantity_kg for d in donations)

    reval_rows = []
    for alg_name, func in [
        ("FCFS", lambda d, n: run_fcfs_allocation("REV_FCFS", d, n, dist_matrix)),
        ("HPF", lambda d, n: run_hpf_allocation("REV_HPF", d, n, dist_matrix)),
        ("Pure_Proportional", lambda d, n: run_proportional_allocation("REV_PROP", d, n, dist_matrix)),
        ("PAPS_2.0", lambda d, n: PAPS2AllocationEngine(random_seed=42).allocate("REV_PAPS", d, n, dist_matrix))
    ]:
        res = func(donations, base_ngos)
        sum_alloc = sum(a.allocated_kg for a in res.allocations)
        discrepancy = round(abs(res.total_allocated_kg - sum_alloc), 4)
        conservation_ok = (sum_alloc + res.total_unallocated_kg) <= total_supply + 0.05

        reval_rows.append({
            "algorithm": alg_name,
            "total_supply_kg": total_supply,
            "total_allocated_kg": res.total_allocated_kg,
            "sum_of_records_kg": sum_alloc,
            "record_discrepancy_kg": discrepancy,
            "unallocated_kg": res.total_unallocated_kg,
            "supply_conserved": conservation_ok,
            "capacity_violations": res.capacity_violations,
            "ineligible_allocations": res.ineligible_allocations,
            "demand_fulfillment_pct": res.demand_fulfillment_pct,
            "jains_fairness_index": res.jains_fairness_index,
            "gini_coefficient": res.gini_coefficient,
            "starvation_rate_pct": res.starvation_rate_pct,
            "hhi_concentration": res.hhi_concentration
        })

    df_reval = pd.DataFrame(reval_rows)
    out_path = "results/paps2_validation/paps2_baseline_revalidation.csv"
    df_reval.to_csv(out_path, index=False)
    print(f"Saved {out_path}")
    return df_reval


def run_parameter_sensitivity():
    """Systematically evaluate sensitivity across gamma, beta, kappa."""
    print("\n--- 3. Running Parameter Sensitivity Analysis ---")
    base_ngos, don_nodes, dist_matrix = load_chennai_benchmark()

    # Generate fixed 15-day simulation donations to evaluate multi-cycle stability
    days_data = []
    for day in range(1, 16):
        rng = np.random.RandomState(100 + day)
        tot = rng.uniform(350.0, 550.0)
        q1, q2, q3 = round(tot * 0.5, 1), round(tot * 0.3, 1), round(tot * 0.2, 1)
        dons = [
            Donation(f"DON_D{day}_1", "DON_01", "Tech Park", 12.8242, 80.0458, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, q1, 4.0),
            Donation(f"DON_D{day}_2", "DON_03", "Potheri Banquet", 12.8278, 80.0490, FoodCategory.COOKED_MEALS, DietaryType.NON_VEGETARIAN, q2, 3.5),
            Donation(f"DON_D{day}_3", "DON_05", "Tambaram Convention", 12.9249, 80.1280, FoodCategory.BAKERY_PASTRY, DietaryType.VEGETARIAN, q3, 24.0),
        ]
        days_data.append(dons)

    def evaluate_paps_config(gamma, beta, kappa):
        engine = PAPS2AllocationEngine(
            gamma_fairness_debt=gamma,
            beta_starvation=beta,
            kappa_friction=kappa,
            random_seed=42
        )
        cum_fulfilled = {n.ngo_id: 0.0 for n in base_ngos}
        cum_demand = {n.ngo_id: 0.0 for n in base_ngos}
        max_starve = {n.ngo_id: 0 for n in base_ngos}
        curr_starve = {n.ngo_id: 0 for n in base_ngos}
        total_risk_kg = 0.0
        total_alloc_kg = 0.0

        for day_dons in days_data:
            day_ngos = copy.deepcopy(base_ngos)
            for n in day_ngos:
                cum_demand[n.ngo_id] += n.daily_demand_kg

            res = engine.allocate("CYCLE_SENS", day_dons, day_ngos, dist_matrix)
            day_alloc = {n.ngo_id: 0.0 for n in base_ngos}
            for a in res.allocations:
                day_alloc[a.ngo_id] += a.allocated_kg
                total_alloc_kg += a.allocated_kg
                if a.safety_margin_hours < 3.0:
                    total_risk_kg += a.allocated_kg

            for nid, val in day_alloc.items():
                cum_fulfilled[nid] += val
                if val <= 0.01:
                    curr_starve[nid] += 1
                    max_starve[nid] = max(max_starve[nid], curr_starve[nid])
                else:
                    curr_starve[nid] = 0

        ratios = [cum_fulfilled[n.ngo_id] / cum_demand[n.ngo_id] for n in base_ngos]
        jfi = compute_jains_fairness_index(ratios)
        gini = compute_gini_coefficient(ratios)
        hhi = compute_hhi_concentration(list(cum_fulfilled.values()))
        expiry_pct = (total_risk_kg / total_alloc_kg * 100.0) if total_alloc_kg > 0 else 0.0

        return {
            "jains_fairness_index": round(jfi, 4),
            "gini_coefficient": round(gini, 4),
            "max_consecutive_starvation": max(max_starve.values()),
            "hhi_concentration": round(hhi, 4),
            "expiry_risk_pct": round(expiry_pct, 2),
            "total_allocated_kg": round(total_alloc_kg, 1)
        }

    sensitivity_rows = []

    # 1. Vary Gamma (Holding beta=0.8, kappa=0.25)
    gamma_range = [0.0, 0.5, 1.0, 1.5, 1.8, 2.2, 2.8, 3.5]
    for g in gamma_range:
        m = evaluate_paps_config(gamma=g, beta=0.8, kappa=0.25)
        sensitivity_rows.append({
            "test_type": "Vary_Gamma_Debt",
            "gamma": g, "beta": 0.8, "kappa": 0.25,
            **m
        })

    # 2. Vary Beta (Holding gamma=1.8, kappa=0.25)
    beta_range = [0.0, 0.2, 0.5, 0.8, 1.2, 1.5, 2.0]
    for b in beta_range:
        m = evaluate_paps_config(gamma=1.8, beta=b, kappa=0.25)
        sensitivity_rows.append({
            "test_type": "Vary_Beta_Starvation",
            "gamma": 1.8, "beta": b, "kappa": 0.25,
            **m
        })

    # 3. Vary Kappa (Holding gamma=1.8, beta=0.8)
    kappa_range = [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]
    for k in kappa_range:
        m = evaluate_paps_config(gamma=1.8, beta=0.8, kappa=k)
        sensitivity_rows.append({
            "test_type": "Vary_Kappa_Friction",
            "gamma": 1.8, "beta": 0.8, "kappa": k,
            **m
        })

    # 4. Multi-parameter corner combinations
    corners = [
        ("Low_Sensitivity", 0.5, 0.2, 0.1),
        ("Current_Baseline", 1.8, 0.8, 0.25),
        ("Aggressive_Debt", 2.8, 1.5, 0.5),
        ("Zero_Friction", 1.8, 0.8, 0.0),
        ("Zero_Debt_Zero_Boost", 0.0, 0.0, 0.25)
    ]
    for name, g, b, k in corners:
        m = evaluate_paps_config(gamma=g, beta=b, kappa=k)
        sensitivity_rows.append({
            "test_type": f"Corner_{name}",
            "gamma": g, "beta": b, "kappa": k,
            **m
        })

    df_sens = pd.DataFrame(sensitivity_rows)
    out_path = "results/paps2_validation/paps2_sensitivity_analysis.csv"
    df_sens.to_csv(out_path, index=False)
    print(f"Saved {out_path}")
    return df_sens


def run_multi_seed_evaluation():
    """Run repeated simulations across N=10 independent random seeds and 5 supply regimes."""
    print("\n--- 4. Running Multi-Seed & Multi-Regime Evaluation (N=10 Seeds) ---")
    base_ngos, don_nodes, dist_matrix = load_chennai_benchmark()

    seeds = [42, 101, 202, 303, 404, 505, 606, 707, 808, 909]
    regimes = [
        ("Severe_Scarcity", 0.25),  # Supply 25% of demand
        ("Moderate_Scarcity", 0.50),# Supply 50% of demand
        ("Balanced_Supply", 0.90),  # Supply 90% of demand
        ("Abundant_Surplus", 1.30), # Supply 130% of demand
        ("Volatile_Perturbed", 0.60)# Perturbed demands (+-20%)
    ]

    all_seed_records = []

    for seed in seeds:
        rng = np.random.RandomState(seed)

        for regime_name, supply_ratio in regimes:
            # Generate regime-specific donations
            tot_demand = sum(n.daily_demand_kg for n in base_ngos)
            tot_supply = tot_demand * supply_ratio

            # Vary demands slightly for Volatile regime
            ngos = copy.deepcopy(base_ngos)
            if regime_name == "Volatile_Perturbed":
                for n in ngos:
                    perturb = rng.uniform(0.8, 1.2)
                    n.daily_demand_kg = round(n.daily_demand_kg * perturb, 1)

            # Split supply into 3 realistic batches
            q1 = round(tot_supply * 0.45, 1)
            q2 = round(tot_supply * 0.35, 1)
            q3 = round(tot_supply * 0.20, 1)

            # Randomize RSL between 3.0 and 24.0 hours based on seed
            rsl1 = round(rng.uniform(3.0, 5.0), 1)
            rsl2 = round(rng.uniform(3.5, 6.0), 1)
            rsl3 = 24.0

            donations = [
                Donation(f"DON_S{seed}_1", "DON_01", "Tech Park", 12.8242, 80.0458, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, q1, rsl1),
                Donation(f"DON_S{seed}_2", "DON_03", "Potheri Banquet", 12.8278, 80.0490, FoodCategory.COOKED_MEALS, DietaryType.NON_VEGETARIAN, q2, rsl2),
                Donation(f"DON_S{seed}_3", "DON_05", "Tambaram Convention", 12.9249, 80.1280, FoodCategory.BAKERY_PASTRY, DietaryType.VEGETARIAN, q3, rsl3),
            ]

            # Run all 4 algorithms
            res_fcfs = run_fcfs_allocation(f"S{seed}_{regime_name}_FCFS", donations, ngos, dist_matrix)
            res_hpf = run_hpf_allocation(f"S{seed}_{regime_name}_HPF", donations, ngos, dist_matrix)
            res_prop = run_proportional_allocation(f"S{seed}_{regime_name}_PROP", donations, ngos, dist_matrix)
            paps_engine = PAPS2AllocationEngine(random_seed=seed)
            res_paps = paps_engine.allocate(f"S{seed}_{regime_name}_PAPS", donations, ngos, dist_matrix)

            for res in [res_fcfs, res_hpf, res_prop, res_paps]:
                all_seed_records.append({
                    "seed": seed,
                    "regime": regime_name,
                    "algorithm": res.algorithm,
                    "donated_kg": res.total_donated_kg,
                    "allocated_kg": res.total_allocated_kg,
                    "demand_fulfillment_pct": res.demand_fulfillment_pct,
                    "jains_fairness_index": res.jains_fairness_index,
                    "gini_coefficient": res.gini_coefficient,
                    "starvation_rate_pct": res.starvation_rate_pct,
                    "hhi_concentration": res.hhi_concentration,
                    "expiry_risk_pct": res.expiry_risk_exposure_pct
                })

    df_seeds = pd.DataFrame(all_seed_records)
    out_path = "results/paps2_validation/paps2_multi_seed_results.csv"
    df_seeds.to_csv(out_path, index=False)
    print(f"Saved {out_path}")
    return df_seeds


def run_ablation_study():
    """Execute ablation study evaluating 5 modular configurations of PAPS 2.0."""
    print("\n--- 5. Running Modular Ablation Study ---")
    base_ngos, don_nodes, dist_matrix = load_chennai_benchmark()

    # Multi-cycle 10-day evaluation for ablation
    ablation_configs = [
        ("Full_PAPS_2.0", {"gamma_fairness_debt": 1.8, "beta_starvation": 0.8, "kappa_friction": 0.25}),
        ("No_Historical_Debt_Credit", {"gamma_fairness_debt": 0.0, "beta_starvation": 0.8, "kappa_friction": 0.25}),
        ("No_Anti_Starvation_Boost", {"gamma_fairness_debt": 1.8, "beta_starvation": 0.0, "kappa_friction": 0.25}),
        ("No_Perishability_Friction", {"gamma_fairness_debt": 1.8, "beta_starvation": 0.8, "kappa_friction": 0.0}),
        ("Stateless_Single_Cycle_Only", {"gamma_fairness_debt": 0.0, "beta_starvation": 0.0, "kappa_friction": 0.25})
    ]

    seeds = [42, 101, 202, 303, 404]
    ablation_records = []

    for cfg_name, kwargs in ablation_configs:
        seed_jfi = []
        seed_gini = []
        seed_starve = []
        seed_hhi = []
        seed_risk = []

        for s in seeds:
            engine = PAPS2AllocationEngine(random_seed=s, **kwargs)
            cum_demand = {n.ngo_id: 0.0 for n in base_ngos}
            cum_fulfilled = {n.ngo_id: 0.0 for n in base_ngos}
            max_starve_counter = {n.ngo_id: 0 for n in base_ngos}
            curr_starve = {n.ngo_id: 0 for n in base_ngos}
            tot_risk_kg = 0.0
            tot_alloc_kg = 0.0

            for day in range(1, 11):
                rng = np.random.RandomState(s * 10 + day)
                tot = rng.uniform(360.0, 520.0)
                q1, q2 = round(tot * 0.6, 1), round(tot * 0.4, 1)

                dons = [
                    Donation(f"AB_D{day}_1", "DON_01", "Tech Park", 12.8242, 80.0458, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, q1, 3.2),
                    Donation(f"AB_D{day}_2", "DON_05", "Tambaram", 12.9249, 80.1280, FoodCategory.BAKERY_PASTRY, DietaryType.VEGETARIAN, q2, 24.0),
                ]

                day_ngos = copy.deepcopy(base_ngos)
                for n in day_ngos:
                    cum_demand[n.ngo_id] += n.daily_demand_kg

                if cfg_name == "Stateless_Single_Cycle_Only":
                    engine.ngo_history = {} # wipe state before each round

                res = engine.allocate(f"AB_{cfg_name}", dons, day_ngos, dist_matrix)
                day_alloc = {n.ngo_id: 0.0 for n in base_ngos}
                for a in res.allocations:
                    day_alloc[a.ngo_id] += a.allocated_kg
                    tot_alloc_kg += a.allocated_kg
                    if a.safety_margin_hours < 3.0:
                        tot_risk_kg += a.allocated_kg

                for nid, val in day_alloc.items():
                    cum_fulfilled[nid] += val
                    if val <= 0.01:
                        curr_starve[nid] += 1
                        max_starve_counter[nid] = max(max_starve_counter[nid], curr_starve[nid])
                    else:
                        curr_starve[nid] = 0

            ratios = [cum_fulfilled[n.ngo_id] / cum_demand[n.ngo_id] for n in base_ngos]
            seed_jfi.append(compute_jains_fairness_index(ratios))
            seed_gini.append(compute_gini_coefficient(ratios))
            seed_starve.append(max(max_starve_counter.values()))
            seed_hhi.append(compute_hhi_concentration(list(cum_fulfilled.values())))
            seed_risk.append((tot_risk_kg / tot_alloc_kg * 100.0) if tot_alloc_kg > 0 else 0.0)

        ablation_records.append({
            "configuration": cfg_name,
            "jains_fairness_mean": round(float(np.mean(seed_jfi)), 4),
            "jains_fairness_std": round(float(np.std(seed_jfi)), 4),
            "gini_coefficient_mean": round(float(np.mean(seed_gini)), 4),
            "max_consecutive_starvation_mean": round(float(np.mean(seed_starve)), 1),
            "hhi_concentration_mean": round(float(np.mean(seed_hhi)), 4),
            "expiry_risk_pct_mean": round(float(np.mean(seed_risk)), 2)
        })

    df_ablation = pd.DataFrame(ablation_records)
    out_path = "results/paps2_validation/paps2_ablation_results.csv"
    df_ablation.to_csv(out_path, index=False)
    print(f"Saved {out_path}")
    return df_ablation


def render_validation_figures(df_sens, df_seeds, df_ablation):
    """Render publication-grade 300 DPI figures in results/paps2_validation/."""
    print("\n--- 6. Rendering Validation Figures (300 DPI) ---")

    c_paps = "#1f77b4"
    c_prop = "#2ca02c"
    c_fcfs = "#ff7f0e"
    c_hpf  = "#d62728"

    # Figure 1: Parameter Sensitivity Response Curves
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2), dpi=300)

    # Panel A: Gamma (Debt)
    sub_g = df_sens[df_sens["test_type"] == "Vary_Gamma_Debt"]
    axes[0].plot(sub_g["gamma"], sub_g["jains_fairness_index"], marker="o", color=c_paps, linewidth=2.0, label="Jain's Index")
    axes[0].set_title("(a) Historical Debt Exponent ($\gamma$)", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Debt Exponent $\gamma$", fontsize=10, fontweight="bold")
    axes[0].set_ylabel("Jain's Fairness Index", fontsize=10, fontweight="bold")
    axes[0].axvline(1.8, color="red", linestyle="--", label="Default ($\gamma=1.8$)")
    axes[0].set_ylim(0.70, 1.0)
    axes[0].grid(True, linestyle="--", alpha=0.5)
    axes[0].legend(fontsize=8, loc="lower right")

    # Panel B: Beta (Starvation)
    sub_b = df_sens[df_sens["test_type"] == "Vary_Beta_Starvation"]
    axes[1].plot(sub_b["beta"], sub_b["jains_fairness_index"], marker="s", color=c_prop, linewidth=2.0, label="Jain's Index")
    axes[1].set_title("(b) Anti-Starvation Multiplier ($\\beta$)", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("Starvation Multiplier $\\beta$", fontsize=10, fontweight="bold")
    axes[1].axvline(0.8, color="red", linestyle="--", label="Default ($\\beta=0.8$)")
    axes[1].set_ylim(0.70, 1.0)
    axes[1].grid(True, linestyle="--", alpha=0.5)
    axes[1].legend(fontsize=8, loc="lower right")

    # Panel C: Kappa (Perishability Friction)
    sub_k = df_sens[df_sens["test_type"] == "Vary_Kappa_Friction"]
    axes[2].plot(sub_k["kappa"], sub_k["expiry_risk_pct"], marker="^", color=c_hpf, linewidth=2.0, label="Expiry Risk Exposure %")
    axes[2].set_title("(c) Perishability Friction ($\kappa$)", fontsize=11, fontweight="bold")
    axes[2].set_xlabel("Friction Coefficient $\kappa$", fontsize=10, fontweight="bold")
    axes[2].set_ylabel("Expiry Risk Exposure (%)", fontsize=10, fontweight="bold")
    axes[2].axvline(0.25, color="red", linestyle="--", label="Default ($\kappa=0.25$)")
    axes[2].grid(True, linestyle="--", alpha=0.5)
    axes[2].legend(fontsize=8, loc="upper right")

    plt.tight_layout()
    p1 = "results/paps2_validation/fig_paps2_val_sensitivity_analysis.png"
    plt.savefig(p1, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved {p1}")

    # Figure 2: Multi-Seed Boxplot across Regimes
    fig, ax = plt.subplots(figsize=(10.5, 4.5), dpi=300)
    regime_order = ["Severe_Scarcity", "Moderate_Scarcity", "Balanced_Supply", "Abundant_Surplus", "Volatile_Perturbed"]
    regime_labels = ["Severe\nScarcity (25%)", "Moderate\nScarcity (50%)", "Balanced\nSupply (90%)", "Abundant\nSurplus (130%)", "Volatile\nPerturbed"]

    algs = [
        ("First-Come-First-Served (FCFS)", c_fcfs, "FCFS"),
        ("Highest-Priority-First (HPF)", c_hpf, "HPF"),
        ("Pure Proportional", c_prop, "Proportional"),
        ("PAPS 2.0 (Fair Food Allocation)", c_paps, "PAPS 2.0")
    ]

    x = np.arange(len(regime_order))
    bar_w = 0.20

    for idx, (alg_name, col, lbl) in enumerate(algs):
        means = []
        stds = []
        for reg in regime_order:
            sub = df_seeds[(df_seeds["regime"] == reg) & (df_seeds["algorithm"] == alg_name)]
            means.append(sub["jains_fairness_index"].mean())
            stds.append(sub["jains_fairness_index"].std())
        ax.bar(x + idx * bar_w - 1.5 * bar_w, means, yerr=stds, width=bar_w, label=lbl, color=col, edgecolor="black", linewidth=0.5, capsize=3)

    ax.set_title("Multi-Seed Robustness: Jain's Fairness Index by Supply Regime ($N=10$ Seeds)", fontsize=11, fontweight="bold", pad=10)
    ax.set_ylabel("Jain's Fairness Index (Mean ± Std)", fontsize=10, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(regime_labels, fontsize=9, fontweight="bold")
    ax.set_ylim(0.0, 1.1)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.legend(fontsize=9, loc="lower left", framealpha=0.9)

    plt.tight_layout()
    p2 = "results/paps2_validation/fig_paps2_val_multiseed_comparison.png"
    plt.savefig(p2, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved {p2}")

    # Figure 3: Ablation Study Comparison
    fig, ax = plt.subplots(figsize=(9.0, 4.5), dpi=300)
    ab_labels = [
        "Full PAPS 2.0\n(Complete)",
        "No Historical Debt\n($\gamma = 0$)",
        "No Starvation Boost\n($\\beta = 0$)",
        "No Perish. Friction\n($\kappa = 0$)",
        "Stateless\n(Single-Cycle Only)"
    ]
    y_pos = np.arange(len(ab_labels))

    bar_h = 0.35
    ax.barh(y_pos - bar_h/2, df_ablation["jains_fairness_mean"], xerr=df_ablation["jains_fairness_std"], height=bar_h, label="Jain's Fairness Index", color=c_paps, edgecolor="black", linewidth=0.5, capsize=3)
    ax.barh(y_pos + bar_h/2, 1.0 - df_ablation["gini_coefficient_mean"], height=bar_h, label="Equality Score (1 - Gini)", color=c_prop, edgecolor="black", linewidth=0.5)

    ax.set_title("PAPS 2.0 Architectural Ablation Study: Impact of Algorithmic Modules", fontsize=11, fontweight="bold", pad=10)
    ax.set_xlabel("Metric Score [0.0 - 1.0]", fontsize=10, fontweight="bold")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(ab_labels, fontsize=9, fontweight="bold")
    ax.set_xlim(0.0, 1.05)
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    ax.legend(fontsize=9, loc="lower right")

    plt.tight_layout()
    p3 = "results/paps2_validation/fig_paps2_val_ablation_study.png"
    plt.savefig(p3, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved {p3}")

    # Figure 4: Fairness vs Fulfillment Trade-off
    fig, ax = plt.subplots(figsize=(8.0, 4.5), dpi=300)

    for alg_name, col, lbl in algs:
        sub = df_seeds[df_seeds["algorithm"] == alg_name]
        ax.scatter(sub["demand_fulfillment_pct"], sub["jains_fairness_index"], label=lbl, color=col, alpha=0.7, edgecolors="black", s=60)

    ax.set_title("NourishNet Allocation Frontier: Fairness vs. Demand Fulfillment", fontsize=11, fontweight="bold", pad=10)
    ax.set_xlabel("Regional Demand Fulfillment (%)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Jain's Fairness Index", fontsize=10, fontweight="bold")
    ax.set_ylim(0.15, 1.05)
    ax.set_xlim(15, 105)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(fontsize=9, loc="lower right", framealpha=0.9)

    plt.tight_layout()
    p4 = "results/paps2_validation/fig_paps2_val_fairness_fulfilment_tradeoff.png"
    plt.savefig(p4, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved {p4}")

    print("\nAll validation artifacts successfully rendered at 300 DPI!")


if __name__ == "__main__":
    df_met = run_metric_edge_cases()
    df_rev = run_baseline_revalidation()
    df_sen = run_parameter_sensitivity()
    df_see = run_multi_seed_evaluation()
    df_abl = run_ablation_study()
    render_validation_figures(df_sen, df_see, df_abl)
    print("\nPAPS 2.0 Validation Suite completed successfully.")

