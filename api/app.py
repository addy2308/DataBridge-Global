from flask import Flask, request, jsonify, render_template
from src.predictor import predict_crisis
from src.model_trainer import train_model, save_model, load_model, load_metrics
from src.data_fetcher import fetch_world_bank_data, fetch_gdp_data, fetch_all_countries
from src.data_imputer import impute_missing_values
from src.feature_engineering import prepare_features
import pandas as pd
import os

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

def ensure_model_ready():
    """Lazy load or train the model if not ready."""
    global model, processed_df, raw_df, countries_info
    if model is not None:
        return True
    
    print("Model not ready – training now...")
    try:
        # Fetch data (use cached if available, else real API)
        if countries_info is None:
            ci = fetch_all_countries()
        else:
            ci = countries_info
        country_codes = [c['code'] for c in ci]
        
        mal_df = fetch_world_bank_data()
        gdp_df = fetch_gdp_data()
        mal_df, gdp_df = impute_missing_values(mal_df, gdp_df, ci)
        X, y, proc_df = prepare_features(mal_df, gdp_df)
        new_model, metrics = train_model(X, y, save_model=True)
        
        # Update globals
        model = new_model
        processed_df = proc_df
        raw_df = mal_df  # for history
        countries_info = ci
        
        print("Model training completed successfully")
        return True
    except Exception as e:
        print(f"Model training failed: {e}")
        return False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/countries')
def get_countries():
    if countries_info and len(countries_info) > 0:
        result = [{'code': c['code'], 'name': c['name']} for c in countries_info]
    else:
        result = [
            {'code': 'KE', 'name': 'Kenya'}, {'code': 'UG', 'name': 'Uganda'},
            {'code': 'ET', 'name': 'Ethiopia'}, {'code': 'NG', 'name': 'Nigeria'},
            {'code': 'IN', 'name': 'India'}, {'code': 'BD', 'name': 'Bangladesh'},
            {'code': 'US', 'name': 'USA'}, {'code': 'GB', 'name': 'UK'},
            {'code': 'CN', 'name': 'China'}, {'code': 'BR', 'name': 'Brazil'},
            {'code': 'CA', 'name': 'Canada'}, {'code': 'AU', 'name': 'Australia'},
        ]
    return jsonify(result)

@app.route('/api/history/<country>')
def get_history(country):
    if raw_df is None:
        # Try to ensure model is ready (which loads data)
        ensure_model_ready()
    if raw_df is None:
        return jsonify({'error': 'No data'}), 404
    data = raw_df[raw_df['country'] == country.upper()].sort_values('year')
    return jsonify({'years': data['year'].tolist(), 'values': data['value'].tolist()})

@app.route('/api/feature_importance')
def feature_importance():
    if model is None:
        if not ensure_model_ready():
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
        if not ensure_model_ready():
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
    # Ensure model is ready (this will train if needed)
    if model is None or processed_df is None:
        if not ensure_model_ready():
            return jsonify({'error': 'Model failed to train. Check logs.'}), 503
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