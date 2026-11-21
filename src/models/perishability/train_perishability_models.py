"""Experiment 5: Dynamic Perishability Simulation Modeling (Restructured).

Physical Basis: Controlled Arrhenius Physical Chemical Deterioration Model.
IMPORTANT RESEARCH DISCLOSURE:
- This is a synthetic physics-based simulation benchmark.
- Clearly segregated into data/synthetic/.
- Do NOT claim physical laboratory or real-world microbial validation.

Restructured Experimental Formulation:
1. `initial_rsl_hours` is STRICTLY EXCLUDED from model features.
2. Simulated IoT temperature sensor measurement noise is injected: +/- 1.5°C uncertainty.
3. True environmental temperatures vs. noisy observed sensor temperatures are strictly separated.
4. Leave-One-Category-Out (LOCO) generalization evaluation across all 5 food categories.
5. Unseen thermal regime extrapolation (Train <= 30°C vs Test > 30°C).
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
    print("EXPERIMENT 5: DYNAMIC PERISHABILITY SIMULATION (Arrhenius Kinetics - Restructured)")
    print("NOTE: Strictly synthetic simulation benchmark. No real-world plate counts claimed.")
    print("=" * 70)
    
    csv_path = "data/synthetic/dynamic_perishability_kinetics.csv"
    df = pd.read_csv(csv_path)
    print(f"Total synthetic simulation observations: {len(df)}")
    
    # 1. Inject Realistic IoT Temperature Sensor Uncertainty (+/- 1.5 C)
    np.random.seed(42)
    sensor_noise_ambient = np.random.uniform(-1.5, 1.5, size=len(df))
    sensor_noise_effective = np.random.uniform(-1.5, 1.5, size=len(df))
    
    df['sensor_ambient_temp_c'] = np.round(df['ambient_temp_c'] + sensor_noise_ambient, 2)
    df['sensor_effective_temp_c'] = np.round(df['effective_temp_c'] + sensor_noise_effective, 2)
    
    # 2. One-hot encode observable categoricals
    df_encoded = pd.get_dummies(df, columns=['food_category', 'storage_type'], drop_first=True, dtype=int)
    
    # STRICT FEATURE EXCLUSION:
    # Strictly exclude 'initial_rsl_hours', 'observation_id', 'remaining_shelf_life_hours',
    # 'spoilage_risk_index', 'is_spoiled', and true noise-free temperatures
    feature_cols = [c for c in df_encoded.columns if c in [
        'elapsed_hours', 'sensor_ambient_temp_c', 'sensor_effective_temp_c'
    ] or c.startswith('food_category_') or c.startswith('storage_type_')]
    
    target_col = 'remaining_shelf_life_hours'
    
    print(f"Feature set ({len(feature_cols)} features - initial_rsl_hours EXCLUDED):")
    print(feature_cols)
    
    X = df_encoded[feature_cols].copy()
    y = df_encoded[target_col].values
    
    # 3. Primary In-Distribution Evaluation (80/20 train/test split with sensor noise)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
    print(f"\nPrimary Benchmark: Train samples={len(X_train)} | Test samples={len(X_test)}")
    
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
        
        print(f"[{name}] MAE: {mae:.4f}h ({mae*60:.1f}m) | RMSE: {rmse:.4f}h | R2: {r2:.4f} | Time: {fit_time:.2f}s")
        
        results.append({
            "model": name,
            "benchmark_type": "Synthetic Arrhenius (Sensor Noise +/-1.5C, No Initial RSL Feature)",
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
    print(f"\nSaved model comparison to {CSV_OUT}/model_comparison_perishability.csv")
    
    # Save Best Model Checkpoint
    joblib.dump(best_model, os.path.join(MODEL_OUT, "best_perishability_model.joblib"))
    joblib.dump(scaler, os.path.join(MODEL_OUT, "best_perishability_scaler.joblib"))
    with open(os.path.join(MODEL_OUT, "best_perishability_features.json"), "w") as f:
        json.dump({"best_model": best_name, "features": feature_cols, "r2": best_r2}, f, indent=2)
    print(f"Best model ({best_name}) saved to {MODEL_OUT}")
    
    # Save Test Predictions Table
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
    
    # 4. LEAVE-ONE-CATEGORY-OUT (LOCO) EVALUATION
    print("\n--- Running Leave-One-Category-Out (LOCO) Evaluation ---")
    categories = df['food_category'].unique().tolist()
    loco_records = []
    
    base_feat_cols = ['elapsed_hours', 'sensor_ambient_temp_c', 'sensor_effective_temp_c']
    storage_enc = pd.get_dummies(df[['storage_type']], drop_first=True, dtype=int)
    
    for held_cat in categories:
        train_mask = (df['food_category'] != held_cat)
        test_mask = (df['food_category'] == held_cat)
        
        X_loco_train = pd.concat([df.loc[train_mask, base_feat_cols], storage_enc.loc[train_mask]], axis=1)
        X_loco_test = pd.concat([df.loc[test_mask, base_feat_cols], storage_enc.loc[test_mask]], axis=1)
        
        y_loco_train = df.loc[train_mask, target_col].values
        y_loco_test = df.loc[test_mask, target_col].values
        
        loco_scaler = StandardScaler()
        X_loco_train_s = loco_scaler.fit_transform(X_loco_train)
        X_loco_test_s = loco_scaler.transform(X_loco_test)
        
        loco_rf = RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42, n_jobs=2)
        loco_rf.fit(X_loco_train_s, y_loco_train)
        loco_preds = loco_rf.predict(X_loco_test_s)
        
        l_mae = mean_absolute_error(y_loco_test, loco_preds)
        l_rmse = root_mean_squared_error(y_loco_test, loco_preds)
        l_r2 = r2_score(y_loco_test, loco_preds)
        
        print(f"Held out: {held_cat:25s} | Test N={len(y_loco_test):3d} | MAE={l_mae:.2f}h | RMSE={l_rmse:.2f}h | R2={l_r2:.2f}")
        
        loco_records.append({
            "held_out_category": held_cat,
            "train_samples": len(y_loco_train),
            "test_samples": len(y_loco_test),
            "mae_hours": round(l_mae, 4),
            "rmse_hours": round(l_rmse, 4),
            "r2_score": round(l_r2, 4)
        })
        
    df_loco = pd.DataFrame(loco_records)
    df_loco.to_csv(os.path.join(CSV_OUT, "loco_perishability_generalization.csv"), index=False)
    print(f"Saved LOCO results to {CSV_OUT}/loco_perishability_generalization.csv")
    
    # 5. THERMAL REGIME EXTRAPOLATION EVALUATION (Train <= 30C vs Test > 30C)
    print("\n--- Running Thermal Extrapolation Evaluation (Train <= 30C vs Test > 30C) ---")
    train_therm_mask = (df['sensor_ambient_temp_c'] <= 30.0)
    test_therm_mask = (df['sensor_ambient_temp_c'] > 30.0)
    
    X_therm_train = X.loc[train_therm_mask]
    y_therm_train = y[train_therm_mask]
    X_therm_test = X.loc[test_therm_mask]
    y_therm_test = y[test_therm_mask]
    
    therm_scaler = StandardScaler()
    X_therm_train_s = therm_scaler.fit_transform(X_therm_train)
    X_therm_test_s = therm_scaler.transform(X_therm_test)
    
    therm_records = []
    for m_name, model in [
        ("Ridge_Regression", Ridge(alpha=1.0, random_state=42)),
        ("Random_Forest", RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=2)),
        ("XGBoost", XGBRegressor(n_estimators=100, max_depth=4, learning_rate=0.08, random_state=42, n_jobs=2))
    ]:
        model.fit(X_therm_train_s, y_therm_train)
        th_pred = model.predict(X_therm_test_s)
        th_mae = mean_absolute_error(y_therm_test, th_pred)
        th_rmse = root_mean_squared_error(y_therm_test, th_pred)
        th_r2 = r2_score(y_therm_test, th_pred)
        
        print(f"[{m_name}] Extrapolation MAE: {th_mae:.4f}h | RMSE: {th_rmse:.4f}h | R2: {th_r2:.4f}")
        
        therm_records.append({
            "model": m_name,
            "train_samples": len(X_therm_train),
            "test_samples": len(X_therm_test),
            "train_temp_regime": "<= 30°C",
            "test_temp_regime": "> 30°C (Heatwave)",
            "mae_hours": round(th_mae, 4),
            "rmse_hours": round(th_rmse, 4),
            "r2_score": round(th_r2, 4)
        })
    df_therm = pd.DataFrame(therm_records)
    df_therm.to_csv(os.path.join(CSV_OUT, "thermal_extrapolation_perishability.csv"), index=False)
    print(f"Saved thermal extrapolation results to {CSV_OUT}/thermal_extrapolation_perishability.csv")
    
    # --- VISUAL FIGURES (300 DPI) ---
    # Fig 5.1: Model Comparison Bar Chart
    plt.figure(figsize=(7, 4))
    sns.barplot(data=res_df, x="model", y="rmse_hours", hue="model", palette="viridis", legend=False)
    plt.title("Fig. 5.1: Model Comparison on Simulated Arrhenius Perishability\n(Sensor Noise +/-1.5°C, No Initial RSL Feature)")
    plt.ylabel("RMSE in Hours (Lower is Better)")
    plt.xlabel("Candidate Algorithm")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_perishability_model_comparison.png"))
    plt.close()
    
    # Fig 5.2: Simulated Decay Curves (Clearly Labeled "Simulated", NOT "Empirical")
    plt.figure(figsize=(8, 4.5))
    sns.lineplot(
        data=test_eval_df,
        x='elapsed_hours',
        y='remaining_shelf_life_hours',
        hue='food_category',
        palette='tab10',
        lw=2
    )
    plt.title("Fig. 5.2: Simulated Arrhenius Dynamic Shelf-Life Decay Curves Across Food Categories")
    plt.xlabel("Elapsed Time Post-Preparation (Hours)")
    plt.ylabel("Remaining Shelf Life (Hours)")
    plt.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_perishability_decay_curves.png"))
    plt.close()
    
    # Fig 5.3: Thermal Decay Sensitivity
    plt.figure(figsize=(8, 4.5))
    sns.scatterplot(
        data=test_eval_df,
        x='sensor_effective_temp_c',
        y='remaining_shelf_life_hours',
        hue='food_category',
        alpha=0.6,
        s=30,
        palette='Set1'
    )
    plt.title("Fig. 5.3: Simulated Thermal Decay Sensitivity vs Observed Microclimate Temp")
    plt.xlabel("Observed Sensor Temperature (°C)")
    plt.ylabel("Remaining Shelf Life (Hours)")
    plt.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_perishability_temp_sensitivity.png"))
    plt.close()
    
    # Fig 5.4: Actual vs Predicted Parity Plot
    plt.figure(figsize=(5.5, 5.5))
    plt.scatter(test_eval_df['remaining_shelf_life_hours'], test_eval_df['predicted_rsl_hours'], alpha=0.35, color='#2ca02c', s=25)
    max_h = max(test_eval_df['remaining_shelf_life_hours'].max(), test_eval_df['predicted_rsl_hours'].max())
    plt.plot([0, max_h], [0, max_h], 'r--', lw=1.5, label='Ideal Parity')
    plt.title(f"Fig. 5.4: Actual vs. Predicted RSL ({best_name})\nPrimary Holdout (R² = {best_r2:.4f}, MAE = {mae:.2f}h)")
    plt.xlabel("Actual Arrhenius RSL (Hours)")
    plt.ylabel("Predicted RSL (Hours)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_perishability_actual_vs_predicted.png"))
    plt.close()
    
    # Fig 5.5: LOCO Generalization Error Across Categories
    plt.figure(figsize=(8, 4))
    sns.barplot(data=df_loco, x="held_out_category", y="mae_hours", hue="held_out_category", palette="magma", legend=False)
    plt.title("Fig. 5.5: Leave-One-Category-Out (LOCO) Generalization Error (MAE Hours)")
    plt.ylabel("Holdout MAE in Hours")
    plt.xlabel("Held-Out Food Category")
    plt.xticks(rotation=25)
    for idx, row in df_loco.iterrows():
        plt.text(idx, row['mae_hours'] + 0.3, f"{row['mae_hours']:.1f}h", ha='center', fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_perishability_loco_generalization.png"))
    plt.close()
    
    print("Experiment 5 successfully completed with full LOCO and thermal extrapolation suite.")

if __name__ == "__main__":
    run_perishability_experiments()
