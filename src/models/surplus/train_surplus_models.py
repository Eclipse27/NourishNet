"""Experiment 1: Food Surplus Prediction Pipeline.

Target: `unsold` (food surplus / waste volume).
Evaluates:
- Pre-Production Forecasting (without `ordered`)
- Operational Dispatch Staging (with `ordered`)
Algorithms: Linear (Ridge), Random Forest, Gradient Boosting, Extra Trees, XGBoost.
Strict chronological train/test split. CPU-first execution (max 2 workers).
"""

import os
import time
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, ExtraTreesRegressor
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler

import sys
sys.path.append(os.path.abspath("."))
from src.features.build_features import prepare_time_series_features, get_chronological_splits

# Setup directories
CSV_OUT = "results/csv/surplus"
FIG_OUT = "results/figures/surplus"
MODEL_OUT = "models/surplus"
for d in [CSV_OUT, FIG_OUT, MODEL_OUT]:
    os.makedirs(d, exist_ok=True)

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams.update({'figure.dpi': 300, 'savefig.dpi': 300, 'savefig.bbox': 'tight'})

def run_surplus_experiments():
    print("=" * 70)
    print("EXPERIMENT 1: FOOD SURPLUS PREDICTION (Target: unsold)")
    print("=" * 70)
    
    # 1. Feature Preparation
    df_feat = prepare_time_series_features()
    
    # Target missingness audit
    total_obs = len(df_feat)
    null_surplus = df_feat['unsold'].isnull().sum()
    valid_surplus = df_feat['unsold'].notnull().sum()
    print(f"Total Observations: {total_obs}")
    print(f"Missing 'unsold' count: {null_surplus} ({null_surplus/total_obs*100:.2f}%)")
    print(f"Valid 'unsold' count:   {valid_surplus} ({valid_surplus/total_obs*100:.2f}%)")
    
    # Filter to valid target records without target leakage or synthetic target imputation
    df_valid = df_feat.dropna(subset=['unsold']).copy()
    
    # Chronological Split: Cutoff at 2023-07-01
    train_df, test_df = get_chronological_splits(df_valid, split_date="2023-07-01")
    print(f"Train period: {train_df['date'].min().strftime('%Y-%m-%d')} to {train_df['date'].max().strftime('%Y-%m-%d')} (N={len(train_df)})")
    print(f"Test period:  {test_df['date'].min().strftime('%Y-%m-%d')} to {test_df['date'].max().strftime('%Y-%m-%d')} (N={len(test_df)})")
    
    # Base predictor columns available prior to prediction
    base_exclude = ['date', 'sales', 'unsold', 'ordered', 'store_id']
    candidate_features = [c for c in df_valid.columns if c not in base_exclude]
    
    # Fill remaining causal lag nulls with rolling past medians to maintain mathematical continuity
    for col in ['sales_lag_1', 'sales_lag_2', 'sales_lag_7', 'sales_rolling_7_mean', 
                'unsold_lag_1', 'unsold_lag_7', 'unsold_rolling_7_mean']:
        if col in candidate_features:
            train_df[col] = train_df[col].fillna(train_df[col].median())
            test_df[col] = test_df[col].fillna(train_df[col].median())
            
    # SCENARIO A: Pre-Production Surplus Forecasting (WITHOUT 'ordered')
    # SCENARIO B: Operational Surplus Staging (WITH 'ordered')
    scenarios = {
        "Pre_Production": candidate_features,
        "Operational_With_Ordered": candidate_features + ['ordered']
    }
    
    # Candidate Algorithms
    models_dict = {
        "Ridge_Regression": Ridge(alpha=1.0, random_state=42),
        "Random_Forest": RandomForestRegressor(n_estimators=100, max_depth=10, max_features='sqrt', n_jobs=2, random_state=42),
        "Gradient_Boosting": GradientBoostingRegressor(n_estimators=100, max_depth=4, learning_rate=0.08, random_state=42),
        "Extra_Trees": ExtraTreesRegressor(n_estimators=100, max_depth=10, max_features='sqrt', n_jobs=2, random_state=42),
        "XGBoost": XGBRegressor(n_estimators=100, max_depth=4, learning_rate=0.08, n_jobs=2, random_state=42)
    }
    
    results_list = []
    best_overall_r2 = -float("inf")
    best_overall_model = None
    best_overall_name = None
    best_overall_preds = None
    best_features = None
    best_scaler = None
    best_scenario = None
    
    for scen_name, feat_cols in scenarios.items():
        print(f"\n--- Running Scenario: {scen_name} ({len(feat_cols)} features) ---")
        scaler = StandardScaler()
        X_train = scaler.fit_transform(train_df[feat_cols])
        X_test = scaler.transform(test_df[feat_cols])
        y_train = train_df['unsold'].values
        y_test = test_df['unsold'].values
        
        for m_name, model in models_dict.items():
            t0 = time.time()
            model.fit(X_train, y_train)
            train_time = time.time() - t0
            
            y_pred = model.predict(X_test)
            mae = mean_absolute_error(y_test, y_pred)
            rmse = root_mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            # Weighted Absolute Percentage Error (WAPE)
            wape = np.sum(np.abs(y_test - y_pred)) / np.maximum(np.sum(np.abs(y_test)), 1e-5) * 100
            
            print(f"[{m_name}] MAE: {mae:.4f} | RMSE: {rmse:.4f} | R2: {r2:.4f} | WAPE: {wape:.2f}% | Time: {train_time:.2f}s")
            
            results_list.append({
                "scenario": scen_name,
                "model": m_name,
                "train_obs": len(train_df),
                "test_obs": len(test_df),
                "num_features": len(feat_cols),
                "mae": round(mae, 4),
                "rmse": round(rmse, 4),
                "r2": round(r2, 4),
                "wape_pct": round(wape, 2),
                "training_time_sec": round(train_time, 3),
                "random_seed": 42
            })
            
            if r2 > best_overall_r2:
                best_overall_r2 = r2
                best_overall_model = model
                best_overall_name = f"{m_name}_{scen_name}"
                best_overall_preds = y_pred
                best_features = feat_cols
                best_scaler = scaler
                best_scenario = scen_name
                
    # Save Model Comparison CSV
    res_df = pd.DataFrame(results_list)
    res_df.to_csv(os.path.join(CSV_OUT, "model_comparison_surplus.csv"), index=False)
    print(f"\nSaved model comparisons to {CSV_OUT}/model_comparison_surplus.csv")
    
    # Save Best Model Artifacts
    joblib.dump(best_overall_model, os.path.join(MODEL_OUT, "best_surplus_model.joblib"))
    joblib.dump(best_scaler, os.path.join(MODEL_OUT, "best_surplus_scaler.joblib"))
    with open(os.path.join(MODEL_OUT, "best_surplus_features.json"), "w") as f:
        import json
        json.dump({"best_model": best_overall_name, "features": best_features, "scenario": best_scenario}, f, indent=2)
    print(f"Best overall model: {best_overall_name} (R2={best_overall_r2:.4f}) saved to {MODEL_OUT}")
    
    # Detailed Evaluation on Best Model
    test_eval_df = test_df[['date', 'month', 'year', 'unsold']].copy()
    test_eval_df['predicted_unsold'] = best_overall_preds
    test_eval_df['residual'] = test_eval_df['unsold'] - test_eval_df['predicted_unsold']
    test_eval_df['abs_error'] = np.abs(test_eval_df['residual'])
    
    # Re-extract store names from encoded dummy columns if needed or merge
    test_eval_df['store'] = test_df['store_id'].values
    test_eval_df.to_csv(os.path.join(CSV_OUT, "best_model_predictions_surplus.csv"), index=False)
    
    # Store-Level Error Analysis
    store_err = test_eval_df.groupby('store').agg(
        obs_count=('unsold', 'count'),
        mae=('abs_error', 'mean'),
        rmse=('residual', lambda r: np.sqrt(np.mean(r**2))),
        mean_actual=('unsold', 'mean'),
        mean_predicted=('predicted_unsold', 'mean')
    ).reset_index()
    store_err.to_csv(os.path.join(CSV_OUT, "store_level_error_surplus.csv"), index=False)
    print(f"Saved store-level error analysis to {CSV_OUT}/store_level_error_surplus.csv")
    
    # Temporal Error Analysis (Monthly & Weekly)
    temporal_err = test_eval_df.groupby(test_eval_df['date'].dt.to_period('W')).agg(
        obs_count=('unsold', 'count'),
        mae=('abs_error', 'mean'),
        rmse=('residual', lambda r: np.sqrt(np.mean(r**2)))
    ).reset_index()
    temporal_err['date'] = temporal_err['date'].astype(str)
    temporal_err.to_csv(os.path.join(CSV_OUT, "temporal_error_surplus.csv"), index=False)
    
    # Feature Importance (for tree-based models)
    if hasattr(best_overall_model, "feature_importances_"):
        fi_df = pd.DataFrame({
            "feature": best_features,
            "importance": best_overall_model.feature_importances_
        }).sort_values(by="importance", ascending=False)
        fi_df.to_csv(os.path.join(CSV_OUT, "feature_importance_surplus.csv"), index=False)
        
        plt.figure(figsize=(8, 5))
        sns.barplot(data=fi_df.head(12), x="importance", y="feature", palette="Blues_r")
        plt.title(f"Fig. 1.1: Top 12 Feature Importances ({best_overall_name})")
        plt.xlabel("Gini / Gain Importance")
        plt.tight_layout()
        plt.savefig(os.path.join(FIG_OUT, "fig_surplus_feature_importance.png"))
        plt.close()
        
    # --- VISUAL FIGURES ---
    # 1. Model Comparison Chart
    plt.figure(figsize=(9, 4.5))
    sns.barplot(data=res_df, x="model", y="rmse", hue="scenario", palette="tab10")
    plt.title("Fig. 1.2: Model Comparison on Food Surplus Prediction (Test RMSE)")
    plt.ylabel("Root Mean Squared Error (Lower is Better)")
    plt.xlabel("Candidate Model Family")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_surplus_model_comparison_rmse.png"))
    plt.close()
    
    # 2. Actual vs Predicted Scatter
    plt.figure(figsize=(6, 6))
    plt.scatter(test_eval_df['unsold'], test_eval_df['predicted_unsold'], alpha=0.4, color='#1f77b4', edgecolors='none', s=25)
    min_val = min(test_eval_df['unsold'].min(), test_eval_df['predicted_unsold'].min())
    max_val = max(test_eval_df['unsold'].max(), test_eval_df['predicted_unsold'].max())
    plt.plot([min_val, max_val], [min_val, max_val], 'r--', lw=1.5, label='Ideal 1:1 Parity')
    plt.title(f"Fig. 1.3: Actual vs. Predicted Food Surplus ({best_overall_name})\nTest R² = {best_overall_r2:.4f}")
    plt.xlabel("Actual Unsold Surplus (Normalized)")
    plt.ylabel("Predicted Unsold Surplus (Normalized)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_surplus_actual_vs_predicted.png"))
    plt.close()
    
    # 3. Residual Plots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    sns.histplot(test_eval_df['residual'], kde=True, ax=ax1, color='#2ca02c', bins=30)
    ax1.set_title("Residual Distribution (Unsold)")
    ax1.set_xlabel("Residual (Actual - Predicted)")
    
    ax2.scatter(test_eval_df['predicted_unsold'], test_eval_df['residual'], alpha=0.4, color='#ff7f0e', s=25)
    ax2.axhline(0, color='black', linestyle='--', lw=1)
    ax2.set_title("Residuals vs. Fitted Values")
    ax2.set_xlabel("Predicted Unsold Surplus")
    ax2.set_ylabel("Residual")
    plt.suptitle("Fig. 1.4: Surplus Prediction Residual Diagnostics", fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_surplus_residual_diagnostics.png"))
    plt.close()
    
    # 4. Store-Level Error Plot
    plt.figure(figsize=(8, 4))
    sns.barplot(data=store_err, x="store", y="mae", palette="crest")
    plt.title("Fig. 1.5: Out-of-Time MAE Across Retail Donor Establishments")
    plt.ylabel("Mean Absolute Error")
    plt.xlabel("Donor Store ID")
    plt.xticks(rotation=25)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_surplus_store_level_error.png"))
    plt.close()
    
    # 5. Temporal Error Analysis
    plt.figure(figsize=(10, 4))
    plt.plot(temporal_err['date'], temporal_err['mae'], marker='o', color='#8c564b', lw=1.8, label='Weekly MAE')
    plt.plot(temporal_err['date'], temporal_err['rmse'], marker='s', color='#d62728', linestyle='--', lw=1.8, label='Weekly RMSE')
    plt.title("Fig. 1.6: Longitudinal Error Trajectory across the 5-Month Test Window")
    plt.ylabel("Error Metric")
    plt.xlabel("Test Timeline (Weekly Period)")
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_surplus_temporal_error_trajectory.png"))
    plt.close()
    
    print("Experiment 1 successfully completed and all artifacts logged.")

if __name__ == "__main__":
    run_surplus_experiments()
