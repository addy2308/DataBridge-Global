import numpy as np
from config import Config

def predict_crisis(country_code, model, processed_df, n_lags=None):
    if n_lags is None:
        n_lags = Config.N_LAGS
    country_data = processed_df[processed_df['country'] == country_code].sort_values('year')
    if len(country_data) < n_lags+1:
        return None, None, "Insufficient data"
    
    # Extract latest features (same order as training: mal_lag_1, mal_lag_2, gdp_lag_1, gdp_lag_2, mal_rolling_3, gdp_rolling_3)
    last_mal_vals = country_data['value'].values[-n_lags:]
    last_gdp_vals = country_data['gdp'].values[-n_lags:]
    mal_rolling = np.mean(country_data['value'].values[-3:])
    gdp_rolling = np.mean(country_data['gdp'].values[-3:])
    features = np.array([list(last_mal_vals) + list(last_gdp_vals) + [mal_rolling, gdp_rolling]])
    prob = model.predict_proba(features)[0][1]
    pred = model.predict(features)[0]
    return int(pred), float(prob), None