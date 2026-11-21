"""Experiment 2: Retail Daily Demand Forecasting Pipeline.

Target: `sales` (retail pastry demand volume).
Note: This models commercial retail pastry demand, NOT NGO demand.
Evaluates:
- Historical / Seasonal Naive Baseline (lag 7 days)
- Ridge Regression
- Random Forest Regressor
- Gradient Boosting Regressor
- XGBoost Regressor
Strict chronological train/test split. CPU-first execution (max 2 workers).
"""

import os
import time
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler

import sys
sys.path.append(os.path.abspath("."))
from src.features.build_features import prepare_time_series_features, get_chronological_splits

CSV_OUT = "results/csv/demand"
FIG_OUT = "results/figures/demand"
MODEL_OUT = "models/demand"
for d in [CSV_OUT, FIG_OUT, MODEL_OUT]:
    os.makedirs(d, exist_ok=True)

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams.update({'figure.dpi': 300, 'savefig.dpi': 300, 'savefig.bbox': 'tight'})

def run_demand_experiments():
    print("=" * 70)
    print("EXPERIMENT 2: RETAIL DEMAND FORECASTING (Target: sales)")
    print("=" * 70)
    
    # 1. Feature Preparation
    df_feat = prepare_time_series_features()
    
    # Total observations and target statistics
    print(f"Total Observations: {len(df_feat)}")
    print(f"Target 'sales' Mean: {df_feat['sales'].mean():.4f}, Std: {df_feat['sales'].std():.4f}")
    
    # Chronological Split: Cutoff at 2023-07-01
    train_df, test_df = get_chronological_splits(df_feat, split_date="2023-07-01")
    print(f"Train period: {train_df['date'].min().strftime('%Y-%m-%d')} to {train_df['date'].max().strftime('%Y-%m-%d')} (N={len(train_df)})")
    print(f"Test period:  {test_df['date'].min().strftime('%Y-%m-%d')} to {test_df['date'].max().strftime('%Y-%m-%d')} (N={len(test_df)})")
    
    # Base predictor columns available prior to prediction time
    # Strictly exclude target 'sales', 'unsold', 'ordered', raw 'store_id', and all unsold-derived features
    exclude_cols = ['date', 'sales', 'unsold', 'ordered', 'store_id']
    feat_cols = [c for c in df_feat.columns if c not in exclude_cols and not c.startswith('unsold_')]
    
    # Handle initial lag nulls using rolling training medians (only on legitimate historical sales lags)
    for col in ['sales_lag_1', 'sales_lag_2', 'sales_lag_7', 'sales_rolling_7_mean']:
        if col in feat_cols:
            med = train_df[col].median()
            train_df[col] = train_df[col].fillna(med)
            test_df[col] = test_df[col].fillna(med)
            
    print(f"Feature count: {len(feat_cols)}")
    
    # Scale features
    scaler = StandardScaler()
    X_train = scaler.fit_transform(train_df[feat_cols])
    X_test = scaler.transform(test_df[feat_cols])
    y_train = train_df['sales'].values
    y_test = test_df['sales'].values
    
    results_list = []
    
    # 1. Baseline: Seasonal Naive (y_t = sales_lag_7, same day of last week)
    t0 = time.time()
    y_pred_naive = test_df['sales_lag_7'].values
    naive_time = time.time() - t0
    mae_naive = mean_absolute_error(y_test, y_pred_naive)
    rmse_naive = root_mean_squared_error(y_test, y_pred_naive)
    r2_naive = r2_score(y_test, y_pred_naive)
    wape_naive = np.sum(np.abs(y_test - y_pred_naive)) / np.maximum(np.sum(np.abs(y_test)), 1e-5) * 100
    
    results_list.append({
        "model": "Seasonal_Naive_Baseline",
        "train_obs": len(train_df),
        "test_obs": len(test_df),
        "num_features": 1,
        "mae": round(mae_naive, 4),
        "rmse": round(rmse_naive, 4),
        "r2": round(r2_naive, 4),
        "wape_pct": round(wape_naive, 2),
        "training_time_sec": round(naive_time, 4),
        "random_seed": 42
    })
    print(f"[Seasonal_Naive] MAE: {mae_naive:.4f} | RMSE: {rmse_naive:.4f} | R2: {r2_naive:.4f} | WAPE: {wape_naive:.2f}%")
    
    # Candidate ML Models
    models_dict = {
        "Ridge_Regression": Ridge(alpha=1.0, random_state=42),
        "Random_Forest": RandomForestRegressor(n_estimators=100, max_depth=12, max_features='sqrt', n_jobs=2, random_state=42),
        "Gradient_Boosting": GradientBoostingRegressor(n_estimators=100, max_depth=5, learning_rate=0.08, random_state=42),
        "XGBoost": XGBRegressor(n_estimators=100, max_depth=5, learning_rate=0.08, n_jobs=2, random_state=42)
    }
    
    best_r2 = -float("inf")
    best_model = None
    best_name = None
    best_preds = None
    
    for m_name, model in models_dict.items():
        t0 = time.time()
        model.fit(X_train, y_train)
        train_time = time.time() - t0
        
        y_pred = model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = root_mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        wape = np.sum(np.abs(y_test - y_pred)) / np.maximum(np.sum(np.abs(y_test)), 1e-5) * 100
        
        print(f"[{m_name}] MAE: {mae:.4f} | RMSE: {rmse:.4f} | R2: {r2:.4f} | WAPE: {wape:.2f}% | Time: {train_time:.2f}s")
        
        results_list.append({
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
        
        if r2 > best_r2:
            best_r2 = r2
            best_model = model
            best_name = m_name
            best_preds = y_pred
            
    # Save Model Comparison CSV
    res_df = pd.DataFrame(results_list)
    res_df.to_csv(os.path.join(CSV_OUT, "model_comparison_demand.csv"), index=False)
    print(f"\nSaved demand model comparisons to {CSV_OUT}/model_comparison_demand.csv")
    
    # Save Best Model Artifacts
    joblib.dump(best_model, os.path.join(MODEL_OUT, "best_demand_model.joblib"))
    joblib.dump(scaler, os.path.join(MODEL_OUT, "best_demand_scaler.joblib"))
    with open(os.path.join(MODEL_OUT, "best_demand_features.json"), "w") as f:
        json.dump({"best_model": best_name, "features": feat_cols, "r2": best_r2}, f, indent=2)
    print(f"Best demand model: {best_name} (R2={best_r2:.4f}) saved to {MODEL_OUT}")
    
    # Evaluation DataFrame
    test_eval_df = test_df[['date', 'month', 'year', 'day_of_week_Monday', 'sales']].copy()
    test_eval_df['store'] = test_df['store_id'].values
    test_eval_df['predicted_sales'] = best_preds
    test_eval_df['naive_predicted_sales'] = y_pred_naive
    test_eval_df['residual'] = test_eval_df['sales'] - test_eval_df['predicted_sales']
    test_eval_df['abs_error'] = np.abs(test_eval_df['residual'])
    test_eval_df.to_csv(os.path.join(CSV_OUT, "best_model_predictions_demand.csv"), index=False)
    
    # Store-Level Comparison
    store_err = test_eval_df.groupby('store').agg(
        obs_count=('sales', 'count'),
        mae=('abs_error', 'mean'),
        rmse=('residual', lambda r: np.sqrt(np.mean(r**2))),
        mean_actual=('sales', 'mean'),
        mean_predicted=('predicted_sales', 'mean')
    ).reset_index()
    store_err.to_csv(os.path.join(CSV_OUT, "store_level_error_demand.csv"), index=False)
    print(f"Saved store-level error to {CSV_OUT}/store_level_error_demand.csv")
    
    # Weekly & Seasonal Analysis
    weekly_err = test_eval_df.groupby(test_eval_df['date'].dt.day_name()).agg(
        obs_count=('sales', 'count'),
        mae=('abs_error', 'mean'),
        rmse=('residual', lambda r: np.sqrt(np.mean(r**2))),
        mean_actual_sales=('sales', 'mean')
    ).reindex(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']).reset_index()
    weekly_err.rename(columns={'date': 'day_of_week'}, inplace=True)
    weekly_err.to_csv(os.path.join(CSV_OUT, "weekly_seasonal_error_demand.csv"), index=False)
    
    # Feature Importance / Model Coefficients
    if hasattr(best_model, "feature_importances_"):
        fi_df = pd.DataFrame({
            "feature": feat_cols,
            "importance": best_model.feature_importances_
        }).sort_values(by="importance", ascending=False)
        fi_df.to_csv(os.path.join(CSV_OUT, "feature_importance_demand.csv"), index=False)
    elif hasattr(best_model, "coef_"):
        fi_df = pd.DataFrame({
            "feature": feat_cols,
            "coefficient": best_model.coef_,
            "abs_importance": np.abs(best_model.coef_)
        }).sort_values(by="abs_importance", ascending=False)
        fi_df.to_csv(os.path.join(CSV_OUT, "feature_importance_demand.csv"), index=False)
        
    # --- VISUAL FIGURES (300 DPI) ---
    # 1. Model Comparison RMSE & R2
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))
    sns.barplot(data=res_df, x="model", y="rmse", ax=ax1, hue="model", palette="Set1", legend=False)
    ax1.set_title("Demand Forecasting Out-of-Time RMSE")
    ax1.set_ylabel("RMSE (Lower is Better)")
    ax1.tick_params(axis='x', rotation=30)
    
    sns.barplot(data=res_df, x="model", y="r2", ax=ax2, hue="model", palette="Set1", legend=False)
    ax2.set_title("Demand Forecasting Out-of-Time R²")
    ax2.set_ylabel("R² Coefficient of Determination")
    ax2.tick_params(axis='x', rotation=30)
    plt.suptitle("Fig. 2.1: Model Comparison for Retail Pastry Demand Forecasting", fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_demand_model_comparison_rmse.png"))
    plt.close()
    
    # 2. Actual vs. Predicted Time Series (Aggregate Multi-Store Trajectory - Rolling 1-Day-Ahead)
    plt.figure(figsize=(10, 4.5))
    ts_agg = test_eval_df.groupby('date')[['sales', 'predicted_sales', 'naive_predicted_sales']].mean()
    plt.plot(ts_agg.index, ts_agg['sales'], label='Actual Pastry Sales (Demand)', color='#1f77b4', lw=2)
    plt.plot(ts_agg.index, ts_agg['predicted_sales'], label=f'Best Model ({best_name})', color='#ff7f0e', lw=1.8, linestyle='--')
    plt.plot(ts_agg.index, ts_agg['naive_predicted_sales'], label='Seasonal Naive (Lag-7)', color='#7f7f7f', lw=1.2, linestyle=':')
    plt.title(f"Fig. 2.2: Rolling 1-Day-Ahead Demand Forecast Across 5-Month Holdout (R²={best_r2:.4f})")
    plt.xlabel("Date Timeline")
    plt.ylabel("Mean Normalized Sales Volume")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_demand_actual_vs_predicted_ts.png"))
    plt.close()
    
    # 3. Store-Level Comparison Bar
    plt.figure(figsize=(8, 4))
    sns.barplot(data=store_err, x="store", y="rmse", hue="store", palette="mako", legend=False)
    plt.title("Fig. 2.3: Store-Level Forecast Error (RMSE) on Unseen Test Window")
    plt.ylabel("Root Mean Squared Error")
    plt.xlabel("Retail Store ID")
    plt.xticks(rotation=25)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_demand_store_level_comparison.png"))
    plt.close()
    
    # 4. Weekly Profile Plot
    plt.figure(figsize=(8, 4))
    plt.plot(weekly_err['day_of_week'], weekly_err['mean_actual_sales'], marker='o', lw=2, color='#1f77b4', label='Actual Mean Sales')
    plt.plot(weekly_err['day_of_week'], weekly_err['mae'], marker='s', lw=1.8, color='#d62728', linestyle='--', label='Forecast MAE')
    plt.title("Fig. 2.4: Weekly Day-of-Week Demand Profile & Forecast Error")
    plt.ylabel("Volume / Error")
    plt.xlabel("Day of Week")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_demand_weekly_seasonal_profile.png"))
    plt.close()
    
    # 5. Residual Diagnostics
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    sns.histplot(test_eval_df['residual'], kde=True, ax=ax1, color='#17becf', bins=35)
    ax1.set_title("Demand Forecast Residual Distribution")
    ax1.set_xlabel("Residual (Actual - Predicted)")
    
    ax2.scatter(test_eval_df['predicted_sales'], test_eval_df['residual'], alpha=0.35, color='#9467bd', s=20)
    ax2.axhline(0, color='black', linestyle='--', lw=1)
    ax2.set_title("Residuals vs. Fitted Sales")
    ax2.set_xlabel("Predicted Sales Volume")
    ax2.set_ylabel("Residual")
    plt.suptitle("Fig. 2.5: Demand Forecast Residual Diagnostics", fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_OUT, "fig_demand_residual_diagnostics.png"))
    plt.close()
    
    print("Experiment 2 successfully completed and all artifacts logged.")

if __name__ == "__main__":
    run_demand_experiments()

