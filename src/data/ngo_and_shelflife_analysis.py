"""Experiments 3 & 4: NGO Profiling and Static Shelf-Life Empirical Analysis.

Experiment 3: GiveFood NGO & Food Bank Directory Analysis.
- Spatial K-Means clustering on coordinates.
- Charity network and regional distributions.
- Needs frequency extraction.
- Note: Strictly descriptive profiling; no invented quantitative targets.

Experiment 4: USDA FoodKeeper Static Storage Analysis.
- Descriptive statistical benchmarking across Pantry, Refrigeration, and Freezer.
- Category-wise shelf-life variance.
- Note: Static guidelines; no claims of supervised machine learning accuracy.
"""

import os
import json
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score

CSV_CLUSTER = "results/csv/clustering"
TABLES_DIR = "results/tables"
FIG_EDA = "results/figures/eda"
for d in [CSV_CLUSTER, TABLES_DIR, FIG_EDA]:
    os.makedirs(d, exist_ok=True)

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams.update({'figure.dpi': 300, 'savefig.dpi': 300, 'savefig.bbox': 'tight'})

def wgs84_to_bng(lat, lon):
    """Converts WGS84 latitude/longitude to British National Grid (EPSG:27700) coordinates.
    Standard Ordnance Survey Transverse Mercator formulation on the Airy 1830 ellipsoid.
    Returns (easting_m, northing_m).
    """
    a = 6377563.396
    b = 6356256.909
    F0 = 0.9996012717
    lat0 = math.radians(49.0)
    lon0 = math.radians(-2.0)
    N0 = -100000.0
    E0 = 400000.0
    e2 = 1.0 - (b * b) / (a * a)
    n = (a - b) / (a + b)

    lat_rad = math.radians(lat)
    lon_rad = math.radians(lon)

    cos_lat = math.cos(lat_rad)
    sin_lat = math.sin(lat_rad)
    tan_lat = math.tan(lat_rad)
    nu = a * F0 / math.sqrt(1.0 - e2 * sin_lat * sin_lat)
    rho = a * F0 * (1.0 - e2) / math.pow(1.0 - e2 * sin_lat * sin_lat, 1.5)
    eta2 = nu / rho - 1.0

    M = b * F0 * (
        (1.0 + n + (5.0/4.0) * n**2 + (5.0/4.0) * n**3) * (lat_rad - lat0)
        - (3.0*n + 3.0*n**2 + (21.0/8.0) * n**3) * math.sin(lat_rad - lat0) * math.cos(lat_rad + lat0)
        + ((15.0/8.0) * n**2 + (15.0/8.0) * n**3) * math.sin(2.0 * (lat_rad - lat0)) * math.cos(2.0 * (lat_rad + lat0))
        - (35.0/24.0) * n**3 * math.sin(3.0 * (lat_rad - lat0)) * math.cos(3.0 * (lat_rad + lat0))
    )

    dlon = lon_rad - lon0
    I = M + N0
    II = (nu / 2.0) * sin_lat * cos_lat
    III = (nu / 24.0) * sin_lat * math.pow(cos_lat, 3) * (5.0 - math.pow(tan_lat, 2) + 9.0 * eta2)
    IIIA = (nu / 720.0) * sin_lat * math.pow(cos_lat, 5) * (61.0 - 58.0 * math.pow(tan_lat, 2) + math.pow(tan_lat, 4))

    northing = I + II * math.pow(dlon, 2) + III * math.pow(dlon, 4) + IIIA * math.pow(dlon, 6)

    IV = nu * cos_lat
    V = (nu / 6.0) * math.pow(cos_lat, 3) * (nu / rho - math.pow(tan_lat, 2))
    VI = (nu / 120.0) * math.pow(cos_lat, 5) * (5.0 - 18.0 * math.pow(tan_lat, 2) + math.pow(tan_lat, 4) + 14.0 * eta2 - 58.0 * math.pow(tan_lat, 2) * eta2)

    easting = E0 + IV * dlon + V * math.pow(dlon, 3) + VI * math.pow(dlon, 5)
    return easting, northing

def run_ngo_profiling():
    print("=" * 70)
    print("EXPERIMENT 3: NGO & WELFARE CENTER PROFILING (GiveFood UK Registry)")
    print("NOTE: GiveFood data represents UK food-bank charities (descriptive only).")
    print("      This analysis DOES NOT validate Chennai routing or Indian NGO demand.")
    print("=" * 70)
    
    csv_path = "data/processed/foodbank_welfare_centers_clean.csv"
    df_ngo = pd.read_csv(csv_path)
    print(f"Total active registered welfare entities: {len(df_ngo)}")
    
    # 1. Network Distribution
    net_dist = df_ngo['network'].value_counts().reset_index()
    net_dist.columns = ['charity_network', 'center_count']
    net_dist['percentage'] = (net_dist['center_count'] / len(df_ngo) * 100).round(2)
    net_dist.to_csv(os.path.join(CSV_CLUSTER, "ngo_network_distribution.csv"), index=False)
    print("\nCharity Network Breakdown:\n", net_dist)
    
    # 2. Country / Regional Distribution
    country_dist = df_ngo['country'].value_counts().reset_index()
    country_dist.columns = ['country', 'center_count']
    country_dist['percentage'] = (country_dist['center_count'] / len(df_ngo) * 100).round(2)
    country_dist.to_csv(os.path.join(CSV_CLUSTER, "ngo_country_distribution.csv"), index=False)
    
    # 3. Metric Coordinate Transformation (EPSG:27700 British National Grid)
    bng_coords = []
    for _, row in df_ngo.iterrows():
        e, n = wgs84_to_bng(row['latitude'], row['longitude'])
        bng_coords.append((e / 1000.0, n / 1000.0))  # Convert to Kilometers for scale balance
    
    df_ngo['bng_easting_km'] = [c[0] for c in bng_coords]
    df_ngo['bng_northing_km'] = [c[1] for c in bng_coords]
    metric_coords = df_ngo[['bng_easting_km', 'bng_northing_km']].values
    
    # Evaluate K Selection (K=2 to 8) on Metric CRS
    k_eval_records = []
    for k_cand in range(2, 9):
        km_test = KMeans(n_clusters=k_cand, random_state=42, n_init=10)
        cand_labels = km_test.fit_predict(metric_coords)
        cand_sil = silhouette_score(metric_coords, cand_labels)
        k_eval_records.append({
            "k": k_cand,
            "silhouette_score_metric": round(cand_sil, 4),
            "inertia": round(km_test.inertia_, 2)
        })
    df_k_eval = pd.DataFrame(k_eval_records)
    df_k_eval.to_csv(os.path.join(CSV_CLUSTER, "ngo_cluster_k_evaluation.csv"), index=False)
    print("\nK-Selection Evaluation (Metric British National Grid):\n", df_k_eval)
    
    # Chosen K=4 (Preserving 4 administrative welfare quadrants)
    k = 4
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(metric_coords)
    df_ngo['spatial_cluster'] = cluster_labels
    sil_score = silhouette_score(metric_coords, cluster_labels)
    print(f"\nMetric Spatial Clustering (K={k}) Silhouette Score: {sil_score:.4f}")
    
    # Cluster Stability Check across 5 random seeds (Adjusted Rand Index)
    ari_scores = []
    for seed in [1, 7, 21, 42, 99]:
        km_s = KMeans(n_clusters=k, random_state=seed, n_init=10)
        s_labels = km_s.fit_predict(metric_coords)
        if seed != 42:
            ari_scores.append(adjusted_rand_score(cluster_labels, s_labels))
    mean_ari = np.mean(ari_scores) if ari_scores else 1.0
    print(f"Cluster Stability (Mean Adjusted Rand Index across seeds): {mean_ari:.4f}")
    
    # Calculate radius and centroid summaries per cluster
    cluster_summary_list = []
    for c_id in range(k):
        c_df = df_ngo[df_ngo['spatial_cluster'] == c_id]
        c_coords = c_df[['bng_easting_km', 'bng_northing_km']].values
        center = kmeans.cluster_centers_[c_id]
        dists = np.sqrt(np.sum((c_coords - center)**2, axis=1))
        
        cluster_summary_list.append({
            "spatial_cluster": c_id,
            "total_centers": len(c_df),
            "pct_of_total": round(len(c_df) / len(df_ngo) * 100, 2),
            "mean_bng_easting_km": round(center[0], 2),
            "mean_bng_northing_km": round(center[1], 2),
            "mean_lat": round(c_df['latitude'].mean(), 4),
            "mean_lon": round(c_df['longitude'].mean(), 4),
            "radius_p50_km": round(float(np.median(dists)), 2),
            "radius_max_km": round(float(np.max(dists)), 2),
            "top_network": c_df['network'].mode()[0],
            "silhouette_score_metric": round(sil_score, 4),
            "cluster_stability_ari": round(mean_ari, 4)
        })
        
    cluster_summary = pd.DataFrame(cluster_summary_list)
    cluster_summary.to_csv(os.path.join(CSV_CLUSTER, "ngo_cluster_summary.csv"), index=False)
    print("\nCorrected Cluster Summary (EPSG:27700 Metric Grid):\n", cluster_summary)
    
    # 4. Top Needs Frequency from Raw Needs JSON
    needs_path = "data/raw/givefood_needs_raw.json"
    if os.path.exists(needs_path):
        with open(needs_path, 'r', encoding='utf-8') as f:
            needs_data = json.load(f)
        all_needs = []
        for n in needs_data:
            text = n.get('needs', '')
            if text:
                for line in text.split('\n'):
                    item = line.strip()
                    if item:
                        all_needs.append(item)
        needs_series = pd.Series(all_needs).value_counts().head(15).reset_index()
        needs_series.columns = ['demanded_item', 'frequency']
        needs_series['percentage'] = (needs_series['frequency'] / len(all_needs) * 100).round(2)
        needs_series.to_csv(os.path.join(CSV_CLUSTER, "ngo_top_needs_frequency.csv"), index=False)
    
    # Visual Figures (300 DPI)
    # Fig 3.1: Metric Spatial Clusters on British National Grid
    plt.figure(figsize=(7, 6))
    scatter = plt.scatter(df_ngo['bng_easting_km'], df_ngo['bng_northing_km'], 
                          c=df_ngo['spatial_cluster'], cmap='tab10', alpha=0.6, s=25)
    plt.title(f"Fig. 3.1: Metric Spatial Clustering of UK Food Banks\n(EPSG:27700 BNG, K={k}, Metric Sil={sil_score:.2f})")
    plt.xlabel("British National Grid Easting (km)")
    plt.ylabel("British National Grid Northing (km)")
    cbar = plt.colorbar(scatter, label='Spatial Cluster ID')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_EDA, "fig_ngo_spatial_clusters.png"))
    plt.close()
    
    # Fig 3.2: Network Distribution
    plt.figure(figsize=(6, 4))
    sns.barplot(data=net_dist, x="charity_network", y="center_count", hue="charity_network", palette="mako", legend=False)
    plt.title("Fig. 3.2: Operational Distribution Across Welfare Networks (GiveFood UK)")
    plt.ylabel("Number of Centers")
    plt.xlabel("Network Association")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_EDA, "fig_ngo_network_distribution.png"))
    plt.close()
    
    # Fig 3.3: K-Selection Silhouette Curve
    plt.figure(figsize=(6, 4))
    plt.plot(df_k_eval['k'], df_k_eval['silhouette_score_metric'], marker='o', lw=2, color='#2ca02c')
    plt.title("Fig. 3.3: Silhouette Score vs. Number of Clusters K (EPSG:27700)")
    plt.xlabel("Number of Clusters (K)")
    plt.ylabel("Metric Silhouette Score")
    plt.xticks(range(2, 9))
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_EDA, "fig_ngo_k_selection_silhouette.png"))
    plt.close()
    
    print("Experiment 3 successfully completed with metric BNG projection.")

def run_foodkeeper_analysis():
    print("\n" + "=" * 70)
    print("EXPERIMENT 4: STATIC SHELF-LIFE REFERENCE (USDA FoodKeeper)")
    print("=" * 70)
    
    csv_path = "data/processed/foodkeeper_shelf_life_clean.csv"
    df_fk = pd.read_csv(csv_path)
    print(f"Total cataloged food items: {len(df_fk)} across {df_fk['category_name'].nunique()} categories")
    
    # Storage Mode Descriptive Comparison
    storage_summary = []
    for mode, col in [("Pantry", "pantry_shelf_life_days"), 
                      ("Refrigerated", "refrigerate_shelf_life_days"), 
                      ("Frozen", "freeze_shelf_life_days")]:
        valid_vals = df_fk[col].dropna()
        storage_summary.append({
            "storage_mode": mode,
            "applicable_items": len(valid_vals),
            "coverage_pct": round(len(valid_vals) / len(df_fk) * 100, 2),
            "mean_days": round(valid_vals.mean(), 2),
            "median_days": round(valid_vals.median(), 2),
            "std_days": round(valid_vals.std(), 2),
            "min_days": round(valid_vals.min(), 1),
            "max_days": round(valid_vals.max(), 1),
            "iqr_days": round(valid_vals.quantile(0.75) - valid_vals.quantile(0.25), 2)
        })
    df_storage = pd.DataFrame(storage_summary)
    df_storage.to_csv(os.path.join(TABLES_DIR, "foodkeeper_storage_comparison.csv"), index=False)
    print("\nStorage Modality Comparison:\n", df_storage)
    
    # Category-Wise Breakdown for Top Categories
    top_cats = df_fk['category_name'].value_counts().head(8).index
    df_top = df_fk[df_fk['category_name'].isin(top_cats)].copy()
    
    cat_summary = df_top.groupby('category_name').agg(
        total_items=('item_name', 'count'),
        refrigerate_mean=('refrigerate_shelf_life_days', 'mean'),
        refrigerate_median=('refrigerate_shelf_life_days', 'median'),
        freeze_mean=('freeze_shelf_life_days', 'mean'),
        pantry_mean=('pantry_shelf_life_days', 'mean')
    ).round(2).reset_index()
    cat_summary.to_csv(os.path.join(TABLES_DIR, "foodkeeper_category_summary.csv"), index=False)
    print("\nTop Category Shelf-Life Summary:\n", cat_summary)
    
    # Visual Figures
    # Fig 4.1: Category Boxplots for Refrigerated Shelf Life
    plt.figure(figsize=(9, 4.5))
    df_ref_valid = df_top.dropna(subset=['refrigerate_shelf_life_days'])
    sns.boxplot(data=df_ref_valid, x="refrigerate_shelf_life_days", y="category_name", hue="category_name", palette="Set3", legend=False)
    plt.title("Fig. 4.1: Refrigerated Shelf-Life Distributions Across Major Food Groups")
    plt.xlabel("Refrigerated Shelf Life (Days)")
    plt.ylabel("Food Group")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_EDA, "fig_foodkeeper_category_boxplots.png"))
    plt.close()
    
    # Fig 4.2: Storage Mode Median Comparison Bar
    plt.figure(figsize=(6, 4))
    sns.barplot(data=df_storage, x="storage_mode", y="median_days", hue="storage_mode", palette="coolwarm", legend=False)
    plt.title("Fig. 4.2: Median Preservation Duration by Storage Mode")
    plt.ylabel("Median Shelf Life (Days)")
    plt.xlabel("Preservation Mode")
    for idx, row in df_storage.iterrows():
        plt.text(idx, row['median_days'] + 5, f"{row['median_days']:.0f}d", ha='center', fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_EDA, "fig_foodkeeper_storage_comparison.png"))
    plt.close()
    print("Experiment 4 completed.")

if __name__ == "__main__":
    run_ngo_profiling()
    run_foodkeeper_analysis()

