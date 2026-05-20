import pandas as pd
import numpy as np
from config import Config

def prepare_features(mal_df, gdp_df, crisis_threshold=None, n_lags=None):
    if crisis_threshold is None:
        crisis_threshold = Config.CRISIS_THRESHOLD
    if n_lags is None:
        n_lags = Config.N_LAGS
    
    df = pd.merge(mal_df, gdp_df, on=['country', 'year'], how='inner')
    df = df.sort_values(['country', 'year'])
    
    features, labels, processed = [], [], []
    for country, group in df.groupby('country'):
        group = group.copy()
        for lag in range(1, n_lags+1):
            group[f'mal_lag_{lag}'] = group['value'].shift(lag)
            group[f'gdp_lag_{lag}'] = group['gdp'].shift(lag)
        group['mal_rolling_3'] = group['value'].rolling(3, min_periods=1).mean()
        group['gdp_rolling_3'] = group['gdp'].rolling(3, min_periods=1).mean()
        group['future_mal'] = group['value'].shift(-1)
        group['crisis'] = (group['future_mal'] > crisis_threshold).astype(int)
        
        feat_cols = [f'mal_lag_{lag}' for lag in range(1, n_lags+1)] + \
                    [f'gdp_lag_{lag}' for lag in range(1, n_lags+1)] + \
                    ['mal_rolling_3', 'gdp_rolling_3']
        
        clean = group.dropna(subset=feat_cols + ['future_mal'])
        if len(clean) > 0:
            features.append(clean[feat_cols].values)
            labels.append(clean['crisis'].values)
            processed.append(clean)
    
    if not features:
        raise ValueError("Not enough data after feature engineering")
    X = np.vstack(features)
    y = np.hstack(labels)
    processed_df = pd.concat(processed, ignore_index=True)
    return X, y, processed_df