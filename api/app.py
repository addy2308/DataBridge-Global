from flask import Flask, request, jsonify, render_template, send_from_directory
from src.predictor import predict_crisis
from src.model_trainer import load_model
import pandas as pd
import os

app = Flask(__name__, static_folder='../static', template_folder='../templates')
model = None
processed_df = None
raw_df = None

def init_app(trained_model, data_frame, raw_data):
    global model, processed_df, raw_df
    model = trained_model
    processed_df = data_frame
    raw_df = raw_data

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/countries')
def get_countries():
    if raw_df is None:
        return jsonify([])
    countries = sorted(raw_df['country'].unique())
    # map country codes to full names
    names = {'KE':'Kenya','UG':'Uganda','ET':'Ethiopia','NG':'Nigeria','IN':'India','BD':'Bangladesh'}
    result = [{'code':c, 'name':names.get(c,c)} for c in countries]
    return jsonify(result)

@app.route('/api/history/<country>')
def get_history(country):
    if raw_df is None:
        return jsonify({'error':'No data'}), 404
    data = raw_df[raw_df['country'] == country.upper()].sort_values('year')
    return jsonify({'years': data['year'].tolist(), 'values': data['value'].tolist()})

@app.route('/predict', methods=['GET'])
def predict():
    country = request.args.get('country', '').upper()
    if not country:
        return jsonify({'error':'Missing country code'}), 400
    if model is None or processed_df is None:
        return jsonify({'error':'Model not ready'}), 503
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
    return jsonify({'status': 'DataBridge Global API is running'})