import pandas as pd, numpy as np
from config import Config

def prepare_features(df, crisis_threshold=None, n_lags=None):
    if crisis_threshold is None: crisis_threshold = Config.CRISIS_THRESHOLD
    if n_lags is None: n_lags = Config.N_LAGS
    
    df = df.sort_values(['country','year'])
    features, labels, processed = [], [], []
    for country, group in df.groupby('country'):
        group = group.copy()
        for lag in range(1, n_lags+1):
            group[f'lag_{lag}'] = group['value'].shift(lag)
        group['rolling_mean_3'] = group['value'].rolling(3, min_periods=1).mean()
        group['future_value'] = group['value'].shift(-1)
        group['crisis_next_year'] = (group['future_value'] > crisis_threshold).astype(int)
        lag_cols = [f'lag_{lag}' for lag in range(1, n_lags+1)]
        clean = group.dropna(subset=lag_cols+['rolling_mean_3','future_value'])
        if len(clean) > 0:
            features.append(clean[lag_cols+['rolling_mean_3']].values)
            labels.append(clean['crisis_next_year'].values)
            processed.append(clean)
    if not features: raise ValueError("Not enough data after feature engineering")
    X = np.vstack(features); y = np.hstack(labels)
    return X, y, pd.concat(processed, ignore_index=True)