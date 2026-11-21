"""Comprehensive Evaluation Testbed for PAPS 2.0 Fair Food Allocation vs Baselines."""

import os
import sys
sys.path.insert(0, os.path.abspath("."))

import copy
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from src.allocation.models import (
    NGO, Donation, FoodCategory, DietaryType, AllocationRecord, AllocationCycleResult
)
from src.allocation.constraints import haversine_distance_km
from src.allocation.metrics import (
    compute_jains_fairness_index, compute_gini_coefficient, compute_hhi_concentration
)
from src.allocation.engine import PAPS2AllocationEngine
from src.allocation.baselines import (
    run_fcfs_allocation, run_hpf_allocation, run_proportional_allocation
)


def load_chennai_benchmark():
    """Load real-world Chennai recipient NGOs and donors."""
    df_nodes = pd.read_csv("data/processed/chennai_rescue_nodes_clean.csv")
    df_dist = pd.read_csv("data/processed/chennai_rescue_distance_matrix.csv", index_col="node_id")

    dist_matrix = {}
    for r in df_dist.index:
        dist_matrix[r] = df_dist.loc[r].to_dict()

    rec_nodes = df_nodes[df_nodes["node_type"] == "recipient"].copy()
    don_nodes = df_nodes[df_nodes["node_type"] == "donor"].copy()

    # Create base recipient NGOs
    # Specific dietary and category profiles based on mission
    base_ngos = []
    demand_schedule = {
        "REC_01": 100.0, # Anbagam Rehab (Chengalpattu)
        "REC_02": 80.0,  # Guduvanchery Child Mission (Guduvanchery - Strict Veg)
        "REC_03": 150.0, # Udavum Karangal (Tambaram - High demand)
        "REC_04": 70.0,  # Tambaram Senior Care (Tambaram)
        "REC_05": 180.0, # Pallavaram Migrant Shelter (Pallavaram)
        "REC_06": 120.0, # Singaperumal Koil Rural Slum (Singaperumal Koil)
        "REC_07": 90.0,  # Kattankulathur Relief (SRM Campus - Low priority 1.5)
        "REC_08": 210.0  # St. Thomas Mount Free Kitchen (St. Thomas Mount - Distant)
    }

    for _, row in rec_nodes.iterrows():
        nid = row["node_id"]
        # Custom dietary restriction for child mission
        accepted_dietary = {DietaryType.VEGETARIAN.value} if nid == "REC_02" else {
            DietaryType.ANY.value, DietaryType.VEGETARIAN.value, DietaryType.NON_VEGETARIAN.value
        }
        ngo = NGO(
            ngo_id=nid,
            name=row["name"],
            lat=float(row["lat"]),
            lon=float(row["lon"]),
            daily_demand_kg=demand_schedule.get(nid, 100.0),
            storage_capacity_kg=float(row["capacity_kg"]),
            current_inventory_kg=0.0,
            vulnerability_weight=float(row["priority_weight"]),
            accepted_categories={c.value for c in FoodCategory},
            accepted_dietary=accepted_dietary,
            is_verified=True,
            is_active=True
        )
        base_ngos.append(ngo)

    return base_ngos, don_nodes, dist_matrix


def run_experiment_suite():
    """Run all 6 experimental scenarios across 4 allocation algorithms."""
    np.random.seed(42)
    random.seed(42)

    base_ngos, don_nodes, dist_matrix = load_chennai_benchmark()
    os.makedirs("results/csv", exist_ok=True)
    os.makedirs("results/figures", exist_ok=True)

    scenarios = []

    # -------------------------------------------------------------
    # Scenario 1: Scarcity Regime (Supply = 350 kg, Demand = 1000 kg)
    # -------------------------------------------------------------
    sc1_donations = [
        Donation("DON_SC1_1", "DON_01", "SRM Tech Park", 12.8242, 80.0458, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 120.0, 4.0),
        Donation("DON_SC1_2", "DON_03", "Potheri Banquet", 12.8278, 80.0490, FoodCategory.COOKED_MEALS, DietaryType.NON_VEGETARIAN, 100.0, 3.5),
        Donation("DON_SC1_3", "DON_05", "Tambaram Convention", 12.9249, 80.1280, FoodCategory.BAKERY_PASTRY, DietaryType.VEGETARIAN, 80.0, 24.0),
        Donation("DON_SC1_4", "DON_07", "Vandalur Restaurant", 12.8912, 80.0815, FoodCategory.FRESH_PRODUCE, DietaryType.VEGETARIAN, 50.0, 48.0),
    ]
    scenarios.append(("Scarcity_Regime", sc1_donations, copy.deepcopy(base_ngos)))

    # -------------------------------------------------------------
    # Scenario 2: Abundance / Surplus Regime (Supply = 1200 kg, Demand = 1000 kg)
    # -------------------------------------------------------------
    sc2_donations = [
        Donation("DON_SC2_1", "DON_01", "SRM Tech Park", 12.8242, 80.0458, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 250.0, 5.0),
        Donation("DON_SC2_2", "DON_02", "SRM Java Green", 12.8215, 80.0429, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 180.0, 4.5),
        Donation("DON_SC2_3", "DON_03", "Potheri Banquet", 12.8278, 80.0490, FoodCategory.COOKED_MEALS, DietaryType.NON_VEGETARIAN, 300.0, 4.0),
        Donation("DON_SC2_4", "DON_05", "Tambaram Convention", 12.9249, 80.1280, FoodCategory.BAKERY_PASTRY, DietaryType.VEGETARIAN, 250.0, 24.0),
        Donation("DON_SC2_5", "DON_08", "Chromepet Pavilion", 12.9516, 80.1408, FoodCategory.PACKAGED_PANTRY, DietaryType.VEGETARIAN, 220.0, 720.0),
    ]
    scenarios.append(("Abundance_Regime", sc2_donations, copy.deepcopy(base_ngos)))

    # -------------------------------------------------------------
    # Scenario 3: Perishability & Transit Stress (Ultra-short RSL)
    # -------------------------------------------------------------
    sc3_donations = [
        Donation("DON_SC3_1", "DON_01", "SRM Tech Park", 12.8242, 80.0458, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 150.0, 2.2), # tight 2.2h
        Donation("DON_SC3_2", "DON_02", "SRM Java Green", 12.8215, 80.0429, FoodCategory.COOKED_MEALS, DietaryType.NON_VEGETARIAN, 120.0, 2.5),
        Donation("DON_SC3_3", "DON_06", "Maraimalai Canteen", 12.7938, 80.0210, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 180.0, 2.8),
    ]
    scenarios.append(("Perishability_Stress", sc3_donations, copy.deepcopy(base_ngos)))

    # -------------------------------------------------------------
    # Scenario 4: Storage Capacity Bottleneck
    # -------------------------------------------------------------
    sc4_ngos = copy.deepcopy(base_ngos)
    for n in sc4_ngos:
        if n.ngo_id in ["REC_03", "REC_05", "REC_08"]:
            # Fill 90% of capacity with existing stock
            n.current_inventory_kg = n.storage_capacity_kg * 0.90

    sc4_donations = [
        Donation("DON_SC4_1", "DON_01", "SRM Tech Park", 12.8242, 80.0458, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 200.0, 5.0),
        Donation("DON_SC4_2", "DON_03", "Potheri Banquet", 12.8278, 80.0490, FoodCategory.COOKED_MEALS, DietaryType.NON_VEGETARIAN, 200.0, 5.0),
        Donation("DON_SC4_3", "DON_05", "Tambaram Convention", 12.9249, 80.1280, FoodCategory.BAKERY_PASTRY, DietaryType.VEGETARIAN, 150.0, 24.0),
    ]
    scenarios.append(("Capacity_Bottleneck", sc4_donations, sc4_ngos))

    # -------------------------------------------------------------
    # Scenario 5: Dietary & Ineligibility Handling
    # -------------------------------------------------------------
    sc5_ngos = copy.deepcopy(base_ngos)
    # Mark REC_07 as unverified
    for n in sc5_ngos:
        if n.ngo_id == "REC_07":
            n.is_verified = False

    sc5_donations = [
        # All non-veg: REC_02 must reject; REC_07 must be rejected (unverified)
        Donation("DON_SC5_1", "DON_03", "Potheri Banquet", 12.8278, 80.0490, FoodCategory.COOKED_MEALS, DietaryType.NON_VEGETARIAN, 200.0, 4.0),
        Donation("DON_SC5_2", "DON_06", "Maraimalai Canteen", 12.7938, 80.0210, FoodCategory.COOKED_MEALS, DietaryType.NON_VEGETARIAN, 250.0, 4.0),
    ]
    scenarios.append(("Dietary_Ineligibility", sc5_donations, sc5_ngos))

    # Run comparisons for scenarios 1-5
    comparison_rows = []
    detailed_allocations = []

    for sc_name, dons, ngos in scenarios:
        # 1. FCFS
        res_fcfs = run_fcfs_allocation(f"{sc_name}_FCFS", dons, ngos, dist_matrix)
        # 2. HPF
        res_hpf = run_hpf_allocation(f"{sc_name}_HPF", dons, ngos, dist_matrix)
        # 3. Proportional
        res_prop = run_proportional_allocation(f"{sc_name}_PROP", dons, ngos, dist_matrix)
        # 4. PAPS 2.0
        paps_engine = PAPS2AllocationEngine(random_seed=42)
        res_paps = paps_engine.allocate(f"{sc_name}_PAPS2", dons, ngos, dist_matrix)

        for res in [res_fcfs, res_hpf, res_prop, res_paps]:
            row = {
                "scenario": sc_name,
                "algorithm": res.algorithm,
                "total_donated_kg": res.total_donated_kg,
                "total_allocated_kg": res.total_allocated_kg,
                "total_unallocated_kg": res.total_unallocated_kg,
                "allocation_efficiency_pct": res.allocation_efficiency_pct,
                "demand_fulfillment_pct": res.demand_fulfillment_pct,
                "jains_fairness_index": res.jains_fairness_index,
                "gini_coefficient": res.gini_coefficient,
                "hhi_concentration": res.hhi_concentration,
                "starvation_rate_pct": res.starvation_rate_pct,
                "expiry_risk_exposure_pct": res.expiry_risk_exposure_pct,
                "capacity_violations": res.capacity_violations,
                "ineligible_allocations": res.ineligible_allocations
            }
            comparison_rows.append(row)

            # Store allocations for inspectability
            for a in res.allocations:
                detailed_allocations.append({
                    "scenario": sc_name,
                    "algorithm": res.algorithm,
                    "donation_id": a.donation_id,
                    "ngo_id": a.ngo_id,
                    "ngo_name": a.ngo_name,
                    "allocated_kg": a.allocated_kg,
                    "distance_km": a.distance_km,
                    "safety_margin_hours": a.safety_margin_hours,
                    "priority_score_used": a.priority_score_used,
                    "fairness_debt_credit": a.fairness_debt_credit
                })

    df_comp = pd.DataFrame(comparison_rows)
    df_comp.to_csv("results/csv/paps_2_baseline_comparison.csv", index=False)
    print("Saved results/csv/paps_2_baseline_comparison.csv")

    # -------------------------------------------------------------
    # Scenario 6: Longitudinal Multi-Cycle Simulation (20 Days)
    # -------------------------------------------------------------
    print("\nExecuting Longitudinal Multi-Cycle Simulation (20 Days)...")
    num_cycles = 20

    longitudinal_records = []
    paps_long_engine = PAPS2AllocationEngine(beta_starvation=0.8, gamma_fairness_debt=1.8, random_seed=42)

    # State tracking for multi-cycle
    hpf_cum_fulfilled = {n.ngo_id: 0.0 for n in base_ngos}
    fcfs_cum_fulfilled = {n.ngo_id: 0.0 for n in base_ngos}
    prop_cum_fulfilled = {n.ngo_id: 0.0 for n in base_ngos}
    paps_cum_fulfilled = {n.ngo_id: 0.0 for n in base_ngos}

    cum_demand_total = {n.ngo_id: 0.0 for n in base_ngos}

    # Tracking starvation consecutive rounds
    hpf_starve_counter = {n.ngo_id: 0 for n in base_ngos}
    paps_starve_counter = {n.ngo_id: 0 for n in base_ngos}

    history_snapshots = []

    for day in range(1, num_cycles + 1):
        # Generate daily fluctuating donation batch (350 to 650 kg)
        # Seeded for exact reproducibility
        rng = np.random.RandomState(42 + day)
        daily_total = rng.uniform(380.0, 580.0)

        # 3 donation drops per day
        q1 = round(daily_total * 0.45, 1)
        q2 = round(daily_total * 0.35, 1)
        q3 = round(daily_total * 0.20, 1)

        daily_donations = [
            Donation(f"DON_D{day}_1", "DON_01", "SRM Tech Park", 12.8242, 80.0458, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, q1, 4.5),
            Donation(f"DON_D{day}_2", "DON_03", "Potheri Banquet", 12.8278, 80.0490, FoodCategory.COOKED_MEALS, DietaryType.NON_VEGETARIAN, q2, 4.0),
            Donation(f"DON_D{day}_3", "DON_05", "Tambaram Convention", 12.9249, 80.1280, FoodCategory.BAKERY_PASTRY, DietaryType.VEGETARIAN, q3, 24.0),
        ]

        # Reset daily NGO demand
        current_ngos = copy.deepcopy(base_ngos)
        for n in current_ngos:
            cum_demand_total[n.ngo_id] += n.daily_demand_kg

        # Run day's allocation across algorithms
        res_fcfs = run_fcfs_allocation(f"DAY_{day}_FCFS", daily_donations, current_ngos, dist_matrix)
        res_hpf = run_hpf_allocation(f"DAY_{day}_HPF", daily_donations, current_ngos, dist_matrix)
        res_prop = run_proportional_allocation(f"DAY_{day}_PROP", daily_donations, current_ngos, dist_matrix)
        res_paps = paps_long_engine.allocate(f"DAY_{day}_PAPS", daily_donations, current_ngos, dist_matrix)

        # Update cumulative fulfilled
        day_hpf_alloc = {n.ngo_id: 0.0 for n in base_ngos}
        for a in res_hpf.allocations:
            day_hpf_alloc[a.ngo_id] += a.allocated_kg
        for nid, val in day_hpf_alloc.items():
            hpf_cum_fulfilled[nid] += val
            if val <= 0.01:
                hpf_starve_counter[nid] += 1
            else:
                hpf_starve_counter[nid] = 0

        day_fcfs_alloc = {n.ngo_id: 0.0 for n in base_ngos}
        for a in res_fcfs.allocations:
            day_fcfs_alloc[a.ngo_id] += a.allocated_kg
        for nid, val in day_fcfs_alloc.items():
            fcfs_cum_fulfilled[nid] += val

        day_prop_alloc = {n.ngo_id: 0.0 for n in base_ngos}
        for a in res_prop.allocations:
            day_prop_alloc[a.ngo_id] += a.allocated_kg
        for nid, val in day_prop_alloc.items():
            prop_cum_fulfilled[nid] += val

        day_paps_alloc = {n.ngo_id: 0.0 for n in base_ngos}
        for a in res_paps.allocations:
            day_paps_alloc[a.ngo_id] += a.allocated_kg
        for nid, val in day_paps_alloc.items():
            paps_cum_fulfilled[nid] += val
            if val <= 0.01:
                paps_starve_counter[nid] += 1
            else:
                paps_starve_counter[nid] = 0

        # Compute cumulative fulfillment ratios
        ratios_hpf = [hpf_cum_fulfilled[n.ngo_id] / cum_demand_total[n.ngo_id] for n in base_ngos]
        ratios_fcfs = [fcfs_cum_fulfilled[n.ngo_id] / cum_demand_total[n.ngo_id] for n in base_ngos]
        ratios_prop = [prop_cum_fulfilled[n.ngo_id] / cum_demand_total[n.ngo_id] for n in base_ngos]
        ratios_paps = [paps_cum_fulfilled[n.ngo_id] / cum_demand_total[n.ngo_id] for n in base_ngos]

        jfi_hpf = compute_jains_fairness_index(ratios_hpf)
        jfi_fcfs = compute_jains_fairness_index(ratios_fcfs)
        jfi_prop = compute_jains_fairness_index(ratios_prop)
        jfi_paps = compute_jains_fairness_index(ratios_paps)

        gini_hpf = compute_gini_coefficient(ratios_hpf)
        gini_paps = compute_gini_coefficient(ratios_paps)

        longitudinal_records.append({
            "cycle_day": day,
            "daily_donated_kg": round(sum(d.quantity_kg for d in daily_donations), 2),
            "jains_fcfs": round(jfi_fcfs, 4),
            "jains_hpf": round(jfi_hpf, 4),
            "jains_proportional": round(jfi_prop, 4),
            "jains_paps_2": round(jfi_paps, 4),
            "gini_hpf": round(gini_hpf, 4),
            "gini_paps_2": round(gini_paps, 4),
            "starvation_hpf_max_consecutive": max(hpf_starve_counter.values()),
            "starvation_paps_max_consecutive": max(paps_starve_counter.values())
        })

        for n in base_ngos:
            history_snapshots.append({
                "cycle_day": day,
                "ngo_id": n.ngo_id,
                "ngo_name": n.name,
                "priority_weight": n.vulnerability_weight,
                "cum_demand_kg": cum_demand_total[n.ngo_id],
                "cum_fulfilled_hpf": hpf_cum_fulfilled[n.ngo_id],
                "ratio_hpf": ratios_hpf[[b.ngo_id for b in base_ngos].index(n.ngo_id)],
                "cum_fulfilled_paps": paps_cum_fulfilled[n.ngo_id],
                "ratio_paps": ratios_paps[[b.ngo_id for b in base_ngos].index(n.ngo_id)],
            })

    df_long = pd.DataFrame(longitudinal_records)
    df_long.to_csv("results/csv/paps_2_fairness_metrics.csv", index=False)
    print("Saved results/csv/paps_2_fairness_metrics.csv")

    df_hist = pd.DataFrame(history_snapshots)

    # -------------------------------------------------------------
    # Visualization: 4 Standardized Publication Figures (300 DPI)
    # -------------------------------------------------------------
    print("\nRendering Standardized 300 DPI Publication Figures...")

    # Color palette (IEEE compliant)
    c_paps = "#1f77b4"  # Bold Blue
    c_prop = "#2ca02c"  # Green
    c_fcfs = "#ff7f0e"  # Orange
    c_hpf  = "#d62728"  # Crimson

    # -------------------------------------------------------------
    # Figure 1: Multi-Scenario Fairness Comparison (Bar Chart)
    # -------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.5), dpi=300)

    # Panel A: Jain's Fairness Index across scenarios
    sc_order = ["Scarcity_Regime", "Abundance_Regime", "Perishability_Stress", "Capacity_Bottleneck"]
    sc_labels = ["Scarcity\n(Supply 35%)", "Abundance\n(Supply 120%)", "Perishability\nStress", "Capacity\nBottleneck"]

    bar_w = 0.18
    x_pos = np.arange(len(sc_order))

    for idx, (alg, col, lbl) in enumerate([
        ("First-Come-First-Served (FCFS)", c_fcfs, "FCFS"),
        ("Highest-Priority-First (HPF)", c_hpf, "HPF"),
        ("Pure Proportional", c_prop, "Proportional"),
        ("PAPS 2.0 (Fair Food Allocation)", c_paps, "PAPS 2.0")
    ]):
        sub = df_comp[df_comp["algorithm"] == alg]
        vals = [sub[sub["scenario"] == s]["jains_fairness_index"].values[0] for s in sc_order]
        axes[0].bar(x_pos + idx * bar_w - 1.5 * bar_w, vals, width=bar_w, label=lbl, color=col, edgecolor="black", linewidth=0.5)

    axes[0].set_title("(a) Jain's Fairness Index by Scenario", fontsize=11, fontweight="bold", pad=8)
    axes[0].set_ylabel("Jain's Fairness Index (Higher is Better)", fontsize=10, fontweight="bold")
    axes[0].set_xticks(x_pos)
    axes[0].set_xticklabels(sc_labels, fontsize=9)
    axes[0].set_ylim(0.0, 1.05)
    axes[0].grid(axis="y", linestyle="--", alpha=0.5)
    axes[0].legend(fontsize=8, loc="lower left", framealpha=0.9)

    # Panel B: Starvation Rate (%) in Scarcity and Perishability
    for idx, (alg, col, lbl) in enumerate([
        ("First-Come-First-Served (FCFS)", c_fcfs, "FCFS"),
        ("Highest-Priority-First (HPF)", c_hpf, "HPF"),
        ("Pure Proportional", c_prop, "Proportional"),
        ("PAPS 2.0 (Fair Food Allocation)", c_paps, "PAPS 2.0")
    ]):
        sub = df_comp[df_comp["algorithm"] == alg]
        vals = [sub[sub["scenario"] == s]["starvation_rate_pct"].values[0] for s in sc_order]
        axes[1].bar(x_pos + idx * bar_w - 1.5 * bar_w, vals, width=bar_w, label=lbl, color=col, edgecolor="black", linewidth=0.5)

    axes[1].set_title("(b) Starvation Rate (% Active NGOs Unserved)", fontsize=11, fontweight="bold", pad=8)
    axes[1].set_ylabel("Starvation Rate (%) (Lower is Better)", fontsize=10, fontweight="bold")
    axes[1].set_xticks(x_pos)
    axes[1].set_xticklabels(sc_labels, fontsize=9)
    axes[1].set_ylim(0.0, 75.0)
    axes[1].grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()
    p1 = "results/figures/fig_paps2_final_fairness_comparison.png"
    plt.savefig(p1, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved {p1}")

    # -------------------------------------------------------------
    # Figure 2: Longitudinal Fairness & Starvation Tracking (20 Cycles)
    # -------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=300)

    # Panel A: Cumulative Jain's Fairness Index Trajectory
    days = df_long["cycle_day"].values
    axes[0].plot(days, df_long["jains_paps_2"], label="PAPS 2.0", color=c_paps, linewidth=2.2, marker="o", markersize=4)
    axes[0].plot(days, df_long["jains_proportional"], label="Proportional", color=c_prop, linewidth=1.8, linestyle="--")
    axes[0].plot(days, df_long["jains_fcfs"], label="FCFS", color=c_fcfs, linewidth=1.5, linestyle=":")
    axes[0].plot(days, df_long["jains_hpf"], label="HPF (Greedy)", color=c_hpf, linewidth=2.0, marker="x", markersize=4)

    axes[0].set_title("(a) Longitudinal Jain's Fairness Index (20 Days)", fontsize=11, fontweight="bold", pad=8)
    axes[0].set_xlabel("Cumulative Allocation Day", fontsize=10, fontweight="bold")
    axes[0].set_ylabel("Jain's Fairness Index", fontsize=10, fontweight="bold")
    axes[0].set_ylim(0.55, 1.02)
    axes[0].set_xlim(1, 20)
    axes[0].grid(True, linestyle="--", alpha=0.5)
    axes[0].legend(fontsize=9, loc="lower right", framealpha=0.9)

    # Panel B: NGO-Wise Cumulative Fulfillment Ratio at Day 20 (HPF vs PAPS 2.0)
    day20 = df_hist[df_hist["cycle_day"] == 20].sort_values("priority_weight", ascending=False)
    ngo_labels = [f"{row['ngo_id']}\n(p={row['priority_weight']:.1f})" for _, row in day20.iterrows()]
    y_pos = np.arange(len(ngo_labels))

    bar_h = 0.35
    axes[1].barh(y_pos - bar_h/2, day20["ratio_hpf"] * 100, height=bar_h, label="HPF (Greedy)", color=c_hpf, edgecolor="black", linewidth=0.5)
    axes[1].barh(y_pos + bar_h/2, day20["ratio_paps"] * 100, height=bar_h, label="PAPS 2.0", color=c_paps, edgecolor="black", linewidth=0.5)

    axes[1].set_title("(b) Recipient Cumulative Fulfillment (Day 20)", fontsize=11, fontweight="bold", pad=8)
    axes[1].set_xlabel("Cumulative Demand Fulfilled (%)", fontsize=10, fontweight="bold")
    axes[1].set_yticks(y_pos)
    axes[1].set_yticklabels(ngo_labels, fontsize=8)
    axes[1].set_xlim(0, 105)
    axes[1].axvline(100, color="gray", linestyle=":", alpha=0.7)
    axes[1].grid(axis="x", linestyle="--", alpha=0.5)
    axes[1].legend(fontsize=9, loc="lower right", framealpha=0.9)

    plt.tight_layout()
    p2 = "results/figures/fig_paps2_final_longitudinal_tracking.png"
    plt.savefig(p2, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved {p2}")

    # -------------------------------------------------------------
    # Figure 3: Operational Trade-Off Radar / Bar Chart
    # -------------------------------------------------------------
    # Normalized scores [0, 1] for 5 dimensions in Scarcity:
    # 1. Equity (Jain's Index)
    # 2. Equality (1 - Gini)
    # 3. Anti-Starvation (1 - Starvation Rate/100)
    # 4. Anti-Concentration (1 - HHI)
    # 5. Allocation Efficiency (Allocated / Donated)
    sc1 = df_comp[df_comp["scenario"] == "Scarcity_Regime"].set_index("algorithm")

    dimensions = ["Fairness\n(Jain's J)", "Equality\n(1 - Gini)", "Inclusion\n(1 - Starve)", "Dispersion\n(1 - HHI)", "Efficiency\n(Util. %)"]

    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=300)

    x = np.arange(len(dimensions))
    width = 0.20

    for idx, (alg, col, lbl) in enumerate([
        ("First-Come-First-Served (FCFS)", c_fcfs, "FCFS"),
        ("Highest-Priority-First (HPF)", c_hpf, "HPF"),
        ("Pure Proportional", c_prop, "Proportional"),
        ("PAPS 2.0 (Fair Food Allocation)", c_paps, "PAPS 2.0")
    ]):
        row = sc1.loc[alg]
        scores = [
            row["jains_fairness_index"],
            1.0 - row["gini_coefficient"],
            1.0 - (row["starvation_rate_pct"] / 100.0),
            1.0 - row["hhi_concentration"],
            row["allocation_efficiency_pct"] / 100.0
        ]
        ax.bar(x + idx * width - 1.5 * width, scores, width=width, label=lbl, color=col, edgecolor="black", linewidth=0.5)

    ax.set_title("NourishNet PAPS 2.0 vs. Baselines: Multi-Criteria Scarcity Trade-Off", fontsize=11, fontweight="bold", pad=10)
    ax.set_ylabel("Normalized Score [0.0 - 1.0]", fontsize=10, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(dimensions, fontsize=9, fontweight="bold")
    ax.set_ylim(0.0, 1.15)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.legend(fontsize=9, loc="upper right", ncol=2, framealpha=0.9)

    plt.tight_layout()
    p3 = "results/figures/fig_paps2_final_tradeoff_radar.png"
    plt.savefig(p3, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved {p3}")

    # -------------------------------------------------------------
    # Figure 4: Perishability & Spoilage Safety Margins
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=300)

    df_alloc = pd.DataFrame(detailed_allocations)
    df_paps_alloc = df_alloc[df_alloc["algorithm"] == "PAPS 2.0 (Fair Food Allocation)"]

    categories = df_paps_alloc["scenario"].unique()
    margins_by_sc = [df_paps_alloc[df_paps_alloc["scenario"] == s]["safety_margin_hours"].values for s in categories]

    ax.boxplot(margins_by_sc, tick_labels=[s.replace("_", "\n") for s in categories], patch_artist=True,
               boxprops=dict(facecolor="#aec7e8", color=c_paps),
               medianprops=dict(color=c_paps, linewidth=2.0),
               whiskerprops=dict(color=c_paps),
               capprops=dict(color=c_paps))

    ax.axhline(1.0, color="red", linestyle="--", linewidth=1.5, label="Mandatory Safety Margin (1.0h)")
    ax.set_title("PAPS 2.0 Transit Safety Margin Distribution (Remaining Shelf Life - Transit Time)", fontsize=11, fontweight="bold", pad=10)
    ax.set_ylabel("Transit Safety Margin (Hours)", fontsize=10, fontweight="bold")
    ax.set_ylim(-0.5, max(df_paps_alloc["safety_margin_hours"].max() * 1.1, 5.0))
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.legend(fontsize=9, loc="upper right")

    plt.tight_layout()
    p4 = "results/figures/fig_paps2_final_perishability_margins.png"
    plt.savefig(p4, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved {p4}")

    print("\nAll experiments and figures successfully executed!")


if __name__ == "__main__":
    run_experiment_suite()
