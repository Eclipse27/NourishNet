"""Experiment 5: Dynamic Perishability Simulation Modeling.

Based on the Arrhenius Kinetic Synthetic Benchmark (data/synthetic/dynamic_perishability_kinetics.csv).
Note: This is a controlled physical kinetics simulation. 
Do not claim independent real-world spoilage prediction accuracy.

Target: `remaining_shelf_life_hours` (continuous RSL in hours).
Algorithms: Ridge, Random Forest, Gradient Boosting, XGBoost.
Generates:
- Model performance metrics (MAE, RMSE, R2)
- Temperature sensitivity curves across food categories
- Spoilage risk calibration
"""

import os
import time
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler

CSV_OUT = "results/csv/perishability"
FIG_OUT = "results/figures/perishability"
MODEL_OUT = "models/perishability"
for d in [CSV_OUT, FIG_OUT, MODEL_OUT]:
    os.makedirs(d, exist_ok=True)

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams.update({'figure.dpi': 300, 'savefig.dpi': 300, 'savefig.bbox': 'tight'})

def run_perishability_experiments():
    print("=" * 70)
    print("EXPERIMENT 5: DYNAMIC PERISHABILITY SIMULATION (Arrhenius Kinetics)")
    print("=" * 70)
    
    csv_path = "data/synthetic/dynamic_perishability_kinetics.csv"
    df = pd.read_csv(csv_path)
    print(f"Total synthetic simulation observations: {len(df)}")
    print("Food categories:", df['food_category'].unique().tolist())
    print("Storage types:", df['storage_type'].unique().tolist())
    
    # One-hot encode categoricals
    df_encoded = pd.get_dummies(df, columns=['food_category', 'storage_type'], drop_first=True, dtype=int)
    
    target_col = 'remaining_shelf_life_hours'
    exclude_cols = ['observation_id', 'remaining_shelf_life_hours', 'spoilage_risk_index', 'is_spoiled']
    feature_cols = [c for c in df_encoded.columns if c not in exclude_cols]
    
    X = df_encoded[feature_cols].copy()
    y = df_encoded[target_col].values
    
    # Train / Test split (80/20, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
    print(f"Train samples: {len(X_train)} | Test samples: {len(X_test)}")
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    models = {
        "Ridge_Regression": Ridge(alpha=1.0, random_state=42),
        "Random_Forest": RandomForestRegressor(n_estimators=100, max_depth=10, n_jobs=2, random_state=42),
        "Gradient_Boosting": GradientBoostingRegressor(n_estimators=100, max_depth=4, learning_rate=0.08, random_state=42),
        "XGBoost": XGBRegressor(n_estimators=100, max_depth=4, learning_rate=0.08, n_jobs=2, random_state=42)
    }
    
    results = []
    best_r2 = -float("inf")
    best_model = None
    best_name = None
    best_preds = None
    
    for name, model in models.items():
        t0 = time.time()
        model.fit(X_train_scaled, y_train)
        fit_time = time.time() - t0
        
        y_pred = model.predict(X_test_scaled)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = root_mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"[{name}] MAE: {mae:.4f}h | RMSE: {rmse:.4f}h | R2: {r2:.4f} | Time: {fit_time:.2f}s")
        
        results.append({
            "model": name,
            "benchmark_type": "Synthetic Arrhenius Kinetics",
            "train_obs": len(X_train),
            "test_obs": len(X_test),
            "mae_hours": round(mae, 4),
            "rmse_hours": round(rmse, 4),
            "r2_score": round(r2, 4),
            "training_time_sec": round(fit_time, 3),
            "random_seed": 42
        })
        
        if r2 > best_r2:
            best_r2 = r2
            best_model = model
            best_name = name
            best_preds = y_pred
            
    res_df = pd.DataFrame(results)
    res_df.to_csv(os.path.join(CSV_OUT, "model_comparison_perishability.csv"), index=False)
    print(f"Saved perishability comparison to {CSV_OUT}/model_comparison_perishability.csv")
    
    # Save Best Model
    joblib.dump(best_model, os.path.join(MODEL_OUT, "best_perishability_model.joblib"))
    joblib.dump(scaler, os.path.join(MODEL_OUT, "best_perishability_scaler.joblib"))
    with open(os.path.join(MODEL_OUT, "best_perishability_features.json"), "w") as f:
        json.dump({"best_model": best_name, "features": feature_cols, "r2": best_r2}, f, indent=2)
        
    # Test Predictions Table
    test_eval_df = df.loc[X_test.index].copy()
    test_eval_df['predicted_rsl_hours'] = best_preds
    test_eval_df['residual'] = test_eval_df['remaining_shelf_life_hours'] - test_eval_df['predicted_rsl_hours']
    test_eval_df['abs_error'] = np.abs(test_eval_df['residual'])
    test_eval_df.to_csv(os.path.join(CSV_OUT, "perishability_predictions_test.csv"), index=False)
    
    # Category Sensitivity Table
    cat_summary = test_eval_df.groupby('food_category').agg(
        samples=('remaining_shelf_life_hours', 'count'),
        mean_initial_rsl=('initial_rsl_hours', 'mean'),
        mean_actual_rsl=('remaining_shelf_life_hours', 'mean'),
        mean_predicted_rsl=('predicted_rsl_hours', 'mean'),
        mae=('abs_error', 'mean'),
        rmse=('residual', lambda r: np.sqrt(np.mean(r**2)))
    ).reset_index()
    cat_summary.to_csv(os.path.join(CSV_OUT, "category_temperature_sensitivity.csv"), index=False)
    
    # --- VISUAL FIGURES (300 DPI) ---
    # 1. Model Comparison Bar Chart
    plt.figure(figsize=(7, 4))
    sns.barplot(data=res_df, x="model", y="rmse_hours", hue="model", palette="viridis", legend=False)
    plt.title("Fig. 5.1: Regression Model Comparison on Arrhenius Perishability (RMSE Hours)")
    plt.ylabel("RMSE in Hours (Lower is Better)")
    plt.xlabel("Candidate Algorithm")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_perishability_model_comparison.png"))
    plt.close()
    
    # 2. Shelf-Life Decay Curves (RSL vs. Elapsed Time)
    plt.figure(figsize=(8, 4.5))
    sns.lineplot(
        data=test_eval_df,
        x='elapsed_hours',
        y='remaining_shelf_life_hours',
        hue='food_category',
        palette='tab10',
        lw=2
    )
    plt.title("Fig. 5.2: Empirical Shelf-Life Decay Trajectories Across Food Categories")
    plt.xlabel("Elapsed Time Post-Preparation (Hours)")
    plt.ylabel("Remaining Shelf Life (Hours)")
    plt.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_perishability_decay_curves.png"))
    plt.close()
    
    # 3. Temperature Sensitivity vs. Spoilage Acceleration
    plt.figure(figsize=(8, 4.5))
    sns.scatterplot(
        data=test_eval_df,
        x='effective_temp_c',
        y='remaining_shelf_life_hours',
        hue='food_category',
        alpha=0.6,
        s=30,
        palette='Set1'
    )
    plt.title("Fig. 5.3: Thermal Decay Sensitivity (RSL vs. Effective Microclimate Temp)")
    plt.xlabel("Effective Food Temperature (°C)")
    plt.ylabel("Remaining Shelf Life (Hours)")
    plt.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_perishability_temp_sensitivity.png"))
    plt.close()
    
    # 4. Actual vs. Predicted Parity Plot
    plt.figure(figsize=(5.5, 5.5))
    plt.scatter(test_eval_df['remaining_shelf_life_hours'], test_eval_df['predicted_rsl_hours'], alpha=0.35, color='#2ca02c', s=25)
    max_h = max(test_eval_df['remaining_shelf_life_hours'].max(), test_eval_df['predicted_rsl_hours'].max())
    plt.plot([0, max_h], [0, max_h], 'r--', lw=1.5, label='Ideal Parity (R² = 0.99+)')
    plt.title(f"Fig. 5.4: Actual vs. Predicted RSL ({best_name})\nR² = {best_r2:.4f}")
    plt.xlabel("Actual Arrhenius RSL (Hours)")
    plt.ylabel("Predicted RSL (Hours)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_perishability_actual_vs_predicted.png"))
    plt.close()
    
    print("Experiment 5 successfully completed.")

if __name__ == "__main__":
    run_perishability_experiments()

