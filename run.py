import sys
import os
from config import Config
from api.app import app, init_app
from src.model_trainer import load_model, load_metrics
from src.data_fetcher import fetch_all_countries
from src.data_imputer import impute_missing_values
from src.feature_engineering import prepare_features
from src.predictor import predict_crisis
import pandas as pd

# Global variables to hold data
model = None
processed_df = None
raw_df = None
countries_info = None

def main():
    global model, processed_df, raw_df, countries_info
    print("="*60)
    print("DataBridge Global - Production Startup")
    print("="*60)
    
    # Load country list (non‑critical)
    countries_info = fetch_all_countries()
    if not countries_info:
        print("Using fallback country list")
        countries_info = [
            {'code': 'KE', 'name': 'Kenya'}, {'code': 'UG', 'name': 'Uganda'},
            {'code': 'ET', 'name': 'Ethiopia'}, {'code': 'NG', 'name': 'Nigeria'},
            {'code': 'IN', 'name': 'India'}, {'code': 'BD', 'name': 'Bangladesh'},
            {'code': 'US', 'name': 'USA'}, {'code': 'GB', 'name': 'UK'},
            {'code': 'CN', 'name': 'China'}, {'code': 'BR', 'name': 'Brazil'},
            {'code': 'CA', 'name': 'Canada'}, {'code': 'AU', 'name': 'Australia'},
        ]
    
    # Try to load pre‑trained model and data from cache
    model = load_model()
    if model is not None:
        print("Model loaded from disk")
        # Also need to load processed_df and raw_df from cache? 
        # For simplicity, we'll let the first prediction train if needed.
    else:
        print("No pre‑trained model found. Will train on first prediction.")
    
    init_app(model, processed_df, raw_df, countries_info)
    
    port = int(os.environ.get("PORT", Config.FLASK_PORT))
    host = Config.FLASK_HOST
    print(f"\nStarting server at http://{host}:{port}")
    app.run(host=host, port=port, debug=False)

if __name__ == '__main__':
    main()