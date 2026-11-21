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
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

CSV_CLUSTER = "results/csv/clustering"
TABLES_DIR = "results/tables"
FIG_EDA = "results/figures/eda"
for d in [CSV_CLUSTER, TABLES_DIR, FIG_EDA]:
    os.makedirs(d, exist_ok=True)

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams.update({'figure.dpi': 300, 'savefig.dpi': 300, 'savefig.bbox': 'tight'})

def run_ngo_profiling():
    print("=" * 70)
    print("EXPERIMENT 3: NGO & WELFARE CENTER PROFILING (GiveFood Registry)")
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
    
    # 3. Spatial Density & K-Means Clustering on Coordinates
    coords = df_ngo[['latitude', 'longitude']].dropna()
    k = 4
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(coords)
    df_ngo['spatial_cluster'] = cluster_labels
    sil_score = silhouette_score(coords, cluster_labels)
    print(f"\nSpatial Clustering (K={k}) Silhouette Score: {sil_score:.4f}")
    
    cluster_summary = df_ngo.groupby('spatial_cluster').agg(
        total_centers=('name', 'count'),
        mean_lat=('latitude', 'mean'),
        mean_lon=('longitude', 'mean'),
        top_network=('network', lambda s: s.mode()[0])
    ).reset_index()
    cluster_summary['silhouette_score'] = round(sil_score, 4)
    cluster_summary.to_csv(os.path.join(CSV_CLUSTER, "ngo_cluster_summary.csv"), index=False)
    
    # 4. Top Needs Frequency from Raw Needs JSON
    needs_path = "data/raw/givefood_needs_raw.json"
    top_needs_df = pd.DataFrame()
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
        top_needs_df = needs_series
        top_needs_df.to_csv(os.path.join(CSV_CLUSTER, "ngo_top_needs_frequency.csv"), index=False)
    
    # Visual Figures
    # Fig 3.1: Spatial Clusters
    plt.figure(figsize=(7, 6))
    scatter = plt.scatter(df_ngo['longitude'], df_ngo['latitude'], c=df_ngo['spatial_cluster'], cmap='tab10', alpha=0.6, s=25)
    plt.title(f"Fig. 3.1: Spatial Clustering of Registered Food Banks (K={k}, Sil={sil_score:.2f})")
    plt.xlabel("Longitude (Degrees)")
    plt.ylabel("Latitude (Degrees)")
    plt.colorbar(scatter, label='Spatial Cluster')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_EDA, "fig_ngo_spatial_clusters.png"))
    plt.close()
    
    # Fig 3.2: Network Distribution
    plt.figure(figsize=(6, 4))
    sns.barplot(data=net_dist, x="charity_network", y="center_count", hue="charity_network", palette="mako", legend=False)
    plt.title("Fig. 3.2: Operational Distribution Across Welfare Networks")
    plt.ylabel("Number of Centers")
    plt.xlabel("Network Association")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_EDA, "fig_ngo_network_distribution.png"))
    plt.close()
    print("Experiment 3 completed.")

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

