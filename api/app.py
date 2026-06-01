from flask import Flask, request, jsonify, render_template
from src.predictor import predict_crisis
from src.model_trainer import load_model, load_metrics
import pandas as pd

app = Flask(__name__, static_folder='../static', template_folder='../templates')
model = None
processed_df = None
raw_df = None
countries_info = None

def init_app(trained_model, data_frame, raw_data, info):
    global model, processed_df, raw_df, countries_info
    model = trained_model
    processed_df = data_frame
    raw_df = raw_data
    countries_info = info

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/countries')
def get_countries():
    # Always return a list – use real data if available, else fallback
    if countries_info and len(countries_info) > 0:
        result = [{'code': c['code'], 'name': c['name']} for c in countries_info]
    else:
        # Hardcoded fallback for deployment (covers all major regions)
        result = [
            {'code': 'KE', 'name': 'Kenya'}, {'code': 'UG', 'name': 'Uganda'},
            {'code': 'ET', 'name': 'Ethiopia'}, {'code': 'NG', 'name': 'Nigeria'},
            {'code': 'IN', 'name': 'India'}, {'code': 'BD', 'name': 'Bangladesh'},
            {'code': 'US', 'name': 'United States'}, {'code': 'GB', 'name': 'United Kingdom'},
            {'code': 'CN', 'name': 'China'}, {'code': 'BR', 'name': 'Brazil'},
            {'code': 'ZA', 'name': 'South Africa'}, {'code': 'EG', 'name': 'Egypt'},
            {'code': 'PK', 'name': 'Pakistan'}, {'code': 'ID', 'name': 'Indonesia'},
            {'code': 'MX', 'name': 'Mexico'}, {'code': 'JP', 'name': 'Japan'},
            {'code': 'DE', 'name': 'Germany'}, {'code': 'FR', 'name': 'France'},
            {'code': 'IT', 'name': 'Italy'}, {'code': 'ES', 'name': 'Spain'},
            {'code': 'CA', 'name': 'Canada'}, {'code': 'AU', 'name': 'Australia'},
            {'code': 'RU', 'name': 'Russia'}, {'code': 'KR', 'name': 'South Korea'},
            {'code': 'SA', 'name': 'Saudi Arabia'}, {'code': 'TR', 'name': 'Turkiye'},
        ]
    return jsonify(result)

@app.route('/api/history/<country>')
def get_history(country):
    if raw_df is None:
        return jsonify({'error': 'No data'}), 404
    data = raw_df[raw_df['country'] == country.upper()].sort_values('year')
    return jsonify({'years': data['year'].tolist(), 'values': data['value'].tolist()})

@app.route('/api/feature_importance')
def feature_importance():
    if model is None:
        return jsonify({'error': 'Model not ready'}), 503
    importances = model.feature_importances_.tolist()
    names = ['Malnutrition lag1', 'Malnutrition lag2', 'GDP lag1', 'GDP lag2', 'Malnutrition roll3', 'GDP roll3']
    return jsonify({'names': names[:len(importances)], 'values': importances})

@app.route('/api/metrics')
def model_metrics():
    metrics = load_metrics()
    if metrics is None:
        return jsonify({'error': 'Metrics not available'}), 404
    return jsonify(metrics)

@app.route('/api/explain/<country>')
def explain_prediction(country):
    if model is None or processed_df is None:
        return jsonify({'error': 'Model not ready'}), 503
    country_data = processed_df[processed_df['country'] == country.upper()]
    if len(country_data) == 0:
        return jsonify({'error': 'No data for country'}), 404
    last = country_data.iloc[-1]
    feature_names = ['mal_lag_1', 'mal_lag_2', 'gdp_lag_1', 'gdp_lag_2', 'mal_rolling_3', 'gdp_rolling_3']
    readable = ['Mal Lag 1', 'Mal Lag 2', 'GDP Lag 1', 'GDP Lag 2', 'Mal Rolling 3', 'GDP Rolling 3']
    features = []
    for i, name in enumerate(feature_names):
        if name in last:
            val = last[name]
            mean_val = processed_df[name].mean()
            deviation = val - mean_val
            features.append({
                'feature': readable[i],
                'value': round(val, 2),
                'deviation': round(deviation, 2),
                'impact': 'positive' if deviation > 0 else 'negative'
            })
    summary = 'Higher lagged malnutrition and lower GDP increase crisis risk.'
    return jsonify({'features': features, 'summary': summary})

@app.route('/predict', methods=['GET'])
def predict():
    country = request.args.get('country', '').upper()
    if not country:
        return jsonify({'error': 'Missing country code'}), 400
    if model is None or processed_df is None:
        return jsonify({'error': 'Model not ready'}), 503
    pred, prob, err = predict_crisis(country, model, processed_df)
    if err:
        return jsonify({'error': err}), 400
    risk = 'HIGH' if prob > 0.7 else 'MEDIUM' if prob > 0.3 else 'LOW'
    return jsonify({
        'country': country,
        'crisis_risk_next_year': pred,
        'confidence': prob,
        'risk_level': risk
    })

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})