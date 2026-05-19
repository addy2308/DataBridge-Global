import numpy as np
from config import Config

def predict_crisis(country_code, model, processed_df, n_lags=None):
    if n_lags is None: n_lags = Config.N_LAGS
    country_data = processed_df[processed_df['country'] == country_code].sort_values('year')
    if len(country_data) < n_lags+1:
        return None, None, "Insufficient data"
    last_vals = country_data['value'].values[-n_lags:]
    mean3 = np.mean(country_data['value'].values[-3:])
    features = np.array([list(last_vals) + [mean3]])
    prob = model.predict_proba(features)[0][1]
    pred = model.predict(features)[0]
    return int(pred), float(prob), None