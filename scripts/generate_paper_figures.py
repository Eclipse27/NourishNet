"""Generate publication-grade 300 DPI IEEE figures for paper/figures/.

Reads strictly from frozen Phase A artifacts (CSVs, processed datasets, and
trained Random Forest checkpoint) without modifying any existing experimental
results or original figures in results/figures/.
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

import sys
sys.path.append(os.path.abspath("."))
from src.data.ngo_and_shelflife_analysis import wgs84_to_bng

OUT_DIR = os.path.join("paper", "figures")
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "font.size": 8.5,
    "axes.titlesize": 9.5,
    "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.5,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def make_fig01_workflow():
    fig, ax = plt.subplots(figsize=(7.6, 2.25))
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 3.15)
    ax.axis("off")

    boxes = [
        (0.08, 0.90, 2.02, 1.98, "#E8EEF5", "#2C5282",
         "1. Data Acquisition\n& Provenance",
         "• Green-AI Hub (5,142)\n• GiveFood UK (1,025)\n• FoodKeeper (661)\n• Synth. Arrh. (2,500)"),
        (2.34, 0.90, 2.02, 1.98, "#EDF7ED", "#276749",
         "2. Preprocessing &\nSpatial CRS",
         "• Null-safe filtering\n• EPSG:27700 BNG (km)\n• ±1.5 °C sensor noise\n• Train-only scaling"),
        (4.60, 0.90, 2.02, 1.98, "#FFF5F5", "#9B2C2C",
         "3. Leakage-Free\nFeatures",
         "• Causal lags (t-1,2,7)\n• Purge unsold_lag_*\n• Drop initial_rsl_h\n• Calendar & weather"),
        (6.86, 0.90, 2.02, 1.98, "#FAF5FF", "#553C9A",
         "4. Chronological &\nOOD Validation",
         "• Split ≥ 2023-07-01\n• K-Means (5 seeds)\n• LOCO 5-category CV\n• Heatwave (>30 °C)"),
        (9.12, 0.90, 2.00, 1.98, "#FFFBEB", "#975A16",
         "5. Empirical ML\nFindings",
         "• Demand R² = 0.8267\n• Surplus R² = 0.0966\n• UK Sil = 0.5012\n• OOD bounds found"),
    ]

    for x, y, w, h, fc, ec, title, body in boxes:
        rect = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.03,rounding_size=0.07",
            facecolor=fc, edgecolor=ec, linewidth=1.15
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.31, title, ha="center", va="center",
                fontsize=6.6, fontweight="bold", color=ec)
        ax.plot([x + 0.08, x + w - 0.08], [y + h - 0.60, y + h - 0.60],
                color=ec, lw=0.7, alpha=0.5)
        ax.text(x + 0.08, y + h - 0.72, body, ha="left", va="top",
                fontsize=5.8, color="#1A202C", linespacing=1.45)

    for idx in range(len(boxes) - 1):
        x1 = boxes[idx][0] + boxes[idx][2] + 0.04
        x2 = boxes[idx + 1][0] - 0.04
        ym = 1.89
        ax.annotate("", xy=(x2, ym), xytext=(x1, ym),
                    arrowprops=dict(arrowstyle="-|>", color="#4A5568", lw=1.1))

    guard = patches.FancyBboxPatch(
        (0.08, 0.14), 11.04, 0.46,
        boxstyle="round,pad=0.03,rounding_size=0.06",
        facecolor="#F7FAFC", edgecolor="#718096", linewidth=0.9, linestyle="--"
    )
    ax.add_patch(guard)
    ax.text(5.60, 0.37,
            "Audit Guardrails: Zero Future Leakage  |  No Synthetic Target Imputation  |  Explicit Domain-Boundary Disclosure",
            ha="center", va="center", fontsize=6.2, fontweight="bold", color="#2D3748")

    plt.savefig(os.path.join(OUT_DIR, "fig01_research_workflow.png"), pad_inches=0.04)
    plt.close()


def make_fig02_demand_prediction():
    df_pred = pd.read_csv("results/csv/final_demand_predictions.csv")
    df_pred["date"] = pd.to_datetime(df_pred["date"])
    ts = df_pred.groupby("date")[["sales", "predicted_sales", "naive_predicted_sales"]].mean()

    df_met = pd.read_csv("results/csv/final_demand_metrics.csv")
    label_map = {
        "Seasonal_Naive_Baseline": "Seasonal Naive",
        "Ridge_Regression": "Ridge",
        "Random_Forest": "Random Forest",
        "Gradient_Boosting": "GBDT",
        "XGBoost": "XGBoost",
    }
    df_met["short"] = df_met["model"].map(label_map)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.1, 2.55), gridspec_kw={"width_ratios": [1.85, 1.0]})

    ax1.plot(ts.index, ts["sales"], color="#1B4F72", lw=1.5, label="Actual Sales")
    ax1.plot(ts.index, ts["predicted_sales"], color="#D35400", lw=1.3, ls="--", label="Random Forest (R²=0.8267)")
    ax1.plot(ts.index, ts["naive_predicted_sales"], color="#7F8C8D", lw=1.0, ls=":", label="Seasonal Naive (R²=0.7507)")
    ax1.set_title("(a) Rolling 1-Day-Ahead Holdout Trajectory (N=1,284)")
    ax1.set_xlabel("Holdout Date (Jul–Nov 2023)")
    ax1.set_ylabel("Mean Z-Normalized Sales")
    ax1.grid(True, alpha=0.3, lw=0.6)
    ax1.legend(loc="upper left", frameon=True, framealpha=0.9, fontsize=7.0)
    for tick in ax1.get_xticklabels():
        tick.set_rotation(25)

    colors = ["#7F8C8D", "#2E86C1", "#27AE60", "#8E44AD", "#D35400"]
    y_pos = np.arange(len(df_met))
    bars = ax2.barh(y_pos, df_met["r2"], color=colors, height=0.6)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(df_met["short"])
    ax2.invert_yaxis()
    ax2.set_xlim(0, 1.02)
    ax2.set_xlabel("Out-of-Time Test R²")
    ax2.set_title("(b) Model R² (Clean 33 Features)")
    ax2.grid(True, axis="x", alpha=0.3, lw=0.6)
    for b, val in zip(bars, df_met["r2"]):
        ax2.text(val + 0.015, b.get_y() + b.get_height() / 2, f"{val:.4f}", va="center", fontsize=7.0)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig02_demand_prediction.png"), pad_inches=0.05)
    plt.close()


def make_fig03_demand_feature_importance():
    model = joblib.load("models/demand/best_demand_model.joblib")
    with open("models/demand/best_demand_features.json", "r") as f:
        feats = json.load(f)["features"]

    fi = pd.DataFrame({"feature": feats, "importance": model.feature_importances_})
    fi = fi.sort_values("importance", ascending=False).head(10).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(3.5, 2.35))
    palette = ["#1B4F72" if "sales" in f else "#2E86C1" if "day" in f or "weekend" in f else "#5D6D7E" for f in fi["feature"]]
    y_pos = np.arange(len(fi))
    bars = ax.barh(y_pos, fi["importance"] * 100.0, color=palette, height=0.68)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(fi["feature"], fontsize=7.3)
    ax.invert_yaxis()
    ax.set_xlim(0, 23.5)
    ax.set_xlabel("Gini Feature Importance (%)")
    ax.grid(True, axis="x", alpha=0.3, lw=0.6)

    for b, val in zip(bars, fi["importance"] * 100.0):
        ax.text(val + 0.35, b.get_y() + b.get_height() / 2, f"{val:.2f}%", va="center", fontsize=6.9)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig03_demand_feature_importance.png"), pad_inches=0.05)
    plt.close()


def make_fig04_ngo_spatial_clustering():
    df_ngo = pd.read_csv("data/processed/foodbank_welfare_centers_clean.csv")
    coords = np.array([wgs84_to_bng(r["latitude"], r["longitude"]) for _, r in df_ngo.iterrows()]) / 1000.0
    km = KMeans(n_clusters=4, random_state=42, n_init=10)
    labels = km.fit_predict(coords)
    sil = silhouette_score(coords, labels)

    cluster_names = {
        0: "C0: London & SE (n=342)",
        1: "C1: Scotland & North (n=152)",
        2: "C2: Midlands & N. Eng (n=352)",
        3: "C3: SW & Wales (n=179)",
    }
    colors = ["#1F77B4", "#D62728", "#9467BD", "#17BECF"]

    fig, ax = plt.subplots(figsize=(3.5, 2.85))
    for cid in range(4):
        mask = labels == cid
        ax.scatter(coords[mask, 0], coords[mask, 1], s=9, alpha=0.65, color=colors[cid], label=cluster_names[cid], edgecolors="none")
    centers = km.cluster_centers_
    ax.scatter(centers[:, 0], centers[:, 1], s=55, c="black", marker="x", linewidths=1.3, label="Centroids")

    ax.set_xlabel("British National Grid Easting (km)")
    ax.set_ylabel("British National Grid Northing (km)")
    ax.set_ylim(-140, 1340)
    ax.set_title(f"UK GiveFood Charities (EPSG:27700, N=1,025, Sil={sil:.4f})", fontsize=8.3)
    ax.grid(True, alpha=0.3, lw=0.6)
    ax.legend(loc="upper right", fontsize=6.2, frameon=True, framealpha=0.94, markerscale=1.2)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig04_ngo_spatial_clustering.png"), pad_inches=0.05)
    plt.close()


def make_fig05_perishability_prediction():
    df_p = pd.read_csv("results/csv/final_perishability_predictions.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.1, 2.55))

    # Panel (a): Parity scatter
    ax1.scatter(df_p["remaining_shelf_life_hours"], df_p["predicted_rsl_hours"],
                s=12, alpha=0.45, color="#1E8449", edgecolors="none")
    max_h = 25.0
    ax1.plot([0, max_h], [0, max_h], "r--", lw=1.2, label="1:1 Parity")
    ax1.set_xlim(-0.5, max_h)
    ax1.set_ylim(-0.5, max_h)
    ax1.set_xlabel("Actual Synthetic Arrhenius RSL (h)")
    ax1.set_ylabel("Predicted RSL (h)")
    ax1.set_title("(a) Primary Holdout RF (R²=0.9990, MAE=0.1573 h)")
    ax1.grid(True, alpha=0.3, lw=0.6)
    ax1.legend(loc="upper left", frameon=True, fontsize=7.2)

    # Panel (b): Analytical Arrhenius trajectories at 35°C ambient (Chennai heat stress)
    R = 8.314
    T_ref = 298.15
    T_35 = 35.0 + 273.15
    t = np.linspace(0.0, 8.0, 120)
    profiles = [
        ("Bakery/Pastry (24h, Ea=40kJ)", 24.0, 0.3, 40000, "#8E44AD"),
        ("Fresh Produce (10h, Ea=50kJ)", 10.0, 0.6, 50000, "#27AE60"),
        ("Dairy/Paneer (8h, Ea=55kJ)", 8.0, 0.8, 55000, "#2980B9"),
        ("Cooked Rice (6h, Ea=65kJ)", 6.0, 1.0, 65000, "#D35400"),
        ("Cooked Meat (5h, Ea=70kJ)", 5.0, 1.2, 70000, "#C0392B"),
    ]
    for label, rsl0, kref, ea, col in profiles:
        accel = np.exp((-ea / R) * ((1.0 / T_35) - (1.0 / T_ref)))
        rsl = np.maximum(0.0, rsl0 - t * kref * accel)
        ax2.plot(t, rsl, lw=1.6, color=col, label=label)

    ax2.set_xlabel("Elapsed Exposure Time (h)")
    ax2.set_ylabel("Remaining Shelf Life (h)")
    ax2.set_title("(b) Simulated Arrhenius Decay at 35 °C Ambient")
    ax2.set_xlim(0, 8)
    ax2.set_ylim(-0.5, 25.0)
    ax2.grid(True, alpha=0.3, lw=0.6)
    ax2.legend(loc="center right", fontsize=6.4, frameon=True, framealpha=0.92)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig05_perishability_prediction.png"), pad_inches=0.05)
    plt.close()


def make_fig06_loco_generalisation():
    df_loco = pd.read_csv("archive/pre_final_verification/csv/perishability/loco_perishability_generalization.csv")
    df_loco = df_loco.sort_values("mae_hours", ascending=True).reset_index(drop=True)
    short_names = {
        "Fresh Produce/Cut Salad": "Produce / Salad",
        "Dairy/Paneer": "Dairy / Paneer",
        "Cooked Rice/Curry": "Cooked Rice",
        "Cooked Meat/Biryani": "Cooked Meat",
        "Bakery/Pastry": "Bakery / Pastry",
    }
    df_loco["short"] = df_loco["held_out_category"].map(short_names)

    fig, ax = plt.subplots(figsize=(3.5, 2.25))
    colors = ["#2E4053", "#5B2C6F", "#1F618D", "#B03A2E", "#C0392B"]
    y_pos = np.arange(len(df_loco))
    bars = ax.barh(y_pos, df_loco["mae_hours"], color=colors, height=0.62)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(df_loco["short"])
    ax.invert_yaxis()
    ax.set_xlim(0, 22.8)
    ax.set_xlabel("Leave-One-Category-Out MAE (Hours)")
    ax.grid(True, axis="x", alpha=0.3, lw=0.6)
    for b, val in zip(bars, df_loco["mae_hours"]):
        ax.text(val + 0.35, b.get_y() + b.get_height() / 2, f"{val:.2f} h", va="center", fontsize=7.2)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig06_loco_generalisation.png"), pad_inches=0.05)
    plt.close()


def make_fig07_heatwave_ood():
    df_id = pd.read_csv("results/csv/final_perishability_metrics.csv")
    df_ood = pd.read_csv("archive/pre_final_verification/csv/perishability/thermal_extrapolation_perishability.csv")

    models = ["Ridge_Regression", "Random_Forest", "XGBoost"]
    labels = ["Ridge Regression", "Random Forest", "XGBoost"]
    id_mae = [float(df_id[df_id["model"] == m]["mae_hours"].iloc[0]) for m in models]
    ood_mae = [float(df_ood[df_ood["model"] == m]["mae_hours"].iloc[0]) for m in models]

    x = np.arange(len(models))
    width = 0.34

    fig, ax = plt.subplots(figsize=(3.5, 2.25))
    b1 = ax.bar(x - width / 2, id_mae, width, label="In-Distribution (N=500)", color="#2E86C1")
    b2 = ax.bar(x + width / 2, ood_mae, width, label="OOD Heatwave >30 °C (N=1,009)", color="#C0392B")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7.5)
    ax.set_ylim(0, 1.32)
    ax.set_ylabel("Mean Absolute Error (Hours)")
    ax.grid(True, axis="y", alpha=0.3, lw=0.6)
    ax.legend(loc="upper right", fontsize=6.7, frameon=True, framealpha=0.92)

    for b in b1:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.025, f"{h:.2f}h", ha="center", va="bottom", fontsize=6.8)
    for b in b2:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.025, f"{h:.2f}h", ha="center", va="bottom", fontsize=6.8)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig07_heatwave_ood_evaluation.png"), pad_inches=0.05)
    plt.close()


if __name__ == "__main__":
    make_fig01_workflow()
    make_fig02_demand_prediction()
    make_fig03_demand_feature_importance()
    make_fig04_ngo_spatial_clustering()
    make_fig05_perishability_prediction()
    make_fig06_loco_generalisation()
    make_fig07_heatwave_ood()
    print("Generated all 7 300-DPI paper figures in paper/figures/.")

