import sys
from config import Config
from src.data_fetcher import fetch_world_bank_data, fetch_gdp_data, fetch_all_countries
from src.data_imputer import impute_missing_values
from src.feature_engineering import prepare_features
from src.model_trainer import train_model, load_model
from src.predictor import predict_crisis
from api.app import app, init_app

def main():
    print("="*60)
    print("DataBridge Global - Global Malnutrition Crisis Predictor")
    print("="*60)
    
    # Fetch country list with metadata
    countries_info = fetch_all_countries()
    if not countries_info:
        print("⚠️ No countries fetched – using fallback list")
        countries_info = [
            {'code': 'KE', 'name': 'Kenya', 'region': 'Africa', 'income_level': 'Lower middle'},
            {'code': 'UG', 'name': 'Uganda', 'region': 'Africa', 'income_level': 'Low'},
            {'code': 'ET', 'name': 'Ethiopia', 'region': 'Africa', 'income_level': 'Low'},
            {'code': 'NG', 'name': 'Nigeria', 'region': 'Africa', 'income_level': 'Lower middle'},
            {'code': 'IN', 'name': 'India', 'region': 'Asia', 'income_level': 'Lower middle'},
            {'code': 'BD', 'name': 'Bangladesh', 'region': 'Asia', 'income_level': 'Lower middle'},
        ]
    country_codes = [c['code'] for c in countries_info]
    
    print("\n[1] Fetching malnutrition data...")
    mal_df = fetch_world_bank_data(countries=country_codes)
    print(f"   Initial records: {len(mal_df)}")
    
    print("\n[2] Fetching GDP data...")
    gdp_df = fetch_gdp_data(countries=country_codes)
    print(f"   Initial GDP records: {len(gdp_df)}")
    
    print("\n[3] Imputing missing values...")
    mal_df, gdp_df = impute_missing_values(mal_df, gdp_df, countries_info)
    print(f"   After imputation: malnutrition {len(mal_df)}, GDP {len(gdp_df)}")
    
    print("\n[4] Engineering features...")
    X, y, processed_df = prepare_features(mal_df, gdp_df)
    print(f"   Features shape: {X.shape}, crisis events: {sum(y)}")
    
    print("\n[5] Training model...")
    model = load_model()
    if model is None:
        model = train_model(X, y, save_model=True)
    else:
        print("   Loaded existing model")
    
    # Quick sample
    pred, prob, _ = predict_crisis("KE", model, processed_df)
    if pred is not None:
        print(f"\n[6] Sample: Kenya next year crisis = {pred} (prob={prob:.2f})")
    
    init_app(model, processed_df, mal_df, countries_info)
    print(f"\n[7] Starting global dashboard at http://{Config.FLASK_HOST}:{Config.FLASK_PORT}")
    app.run(host=Config.FLASK_HOST, port=Config.FLASK_PORT, debug=False)

if __name__ == '__main__':
    main()