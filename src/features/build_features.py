"""Feature Engineering and Chronological Data Preparation for NourishNet.

Enforces:
1. Strict chronological sorting per store to prevent future leakage.
2. Causal lag generation: features at day t only look at days <= t-1.
3. Explicit separation of valid predictors for surplus (unsold) and demand (sales).
"""

import os
import pandas as pd
import numpy as np

def prepare_time_series_features(csv_path="data/processed/commercial_food_surplus_clean.csv"):
    df = pd.read_csv(csv_path)
    df['date'] = pd.to_datetime(df['date'])
    
    # Sort strictly by store and date
    df = df.sort_values(by=['store', 'date']).reset_index(drop=True)
    
    # Generate causal lags per store
    lagged_dfs = []
    for store_id, group in df.groupby('store'):
        g = group.copy()
        
        # Sales lags
        g['sales_lag_1'] = g['sales'].shift(1)
        g['sales_lag_2'] = g['sales'].shift(2)
        g['sales_lag_7'] = g['sales'].shift(7)
        g['sales_rolling_7_mean'] = g['sales'].shift(1).rolling(7, min_periods=1).mean()
        
        # Unsold lags (only computed from past observed unsold)
        g['unsold_lag_1'] = g['unsold'].shift(1)
        g['unsold_lag_7'] = g['unsold'].shift(7)
        g['unsold_rolling_7_mean'] = g['unsold'].shift(1).rolling(7, min_periods=1).mean()
        
        lagged_dfs.append(g)
        
    df_feat = pd.concat(lagged_dfs, axis=0).sort_values(by=['date', 'store']).reset_index(drop=True)
    
    # Preserve raw categorical store identifier before dummy encoding
    df_feat['store_id'] = df_feat['store']
    
    # One-hot encoding for categorical variables
    categorical_cols = ['store', 'is_state_holiday', 'is_school_holiday', 'is_special_day', 'day_of_week']
    df_encoded = pd.get_dummies(df_feat, columns=categorical_cols, drop_first=True, dtype=int)
    
    return df_encoded

def get_chronological_splits(df, split_date="2023-07-01"):
    """Splits data strictly on a timeline boundary without future contamination.
    Train: dates < split_date
    Test: dates >= split_date
    """
    train_df = df[df['date'] < split_date].copy()
    test_df = df[df['date'] >= split_date].copy()
    return train_df, test_df

if __name__ == "__main__":
    df = prepare_time_series_features()
    train_df, test_df = get_chronological_splits(df)
    print(f"Features created successfully.")
    print(f"Total rows: {len(df)}")
    print(f"Train split: {len(train_df)} rows ({train_df['date'].min().strftime('%Y-%m-%d')} to {train_df['date'].max().strftime('%Y-%m-%d')})")
    print(f"Test split:  {len(test_df)} rows ({test_df['date'].min().strftime('%Y-%m-%d')} to {test_df['date'].max().strftime('%Y-%m-%d')})")
