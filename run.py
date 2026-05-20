import sys
import os
from config import Config
from src.data_fetcher import fetch_world_bank_data, fetch_gdp_data, fetch_all_countries
from src.data_imputer import impute_missing_values
from src.feature_engineering import prepare_features
from src.model_trainer import train_model, load_model, load_metrics
from src.predictor import predict_crisis
from api.app import app, init_app

def main():
    print("="*60)
    print("DataBridge Global - Production Setup")
    print("="*60)

    print("\nLoading country list...")
    countries_info = fetch_all_countries()
    if not countries_info:
        print("ERROR: No countries loaded. Exiting.")
        sys.exit(1)

    print("\nLoading malnutrition data (cached or fresh)...")
    mal_df = fetch_world_bank_data()
    print(f"Malnutrition records: {len(mal_df)}")

    print("\nLoading GDP data...")
    gdp_df = fetch_gdp_data()
    print(f"GDP records: {len(gdp_df)}")

    print("\nImputing missing values...")
    mal_df, gdp_df = impute_missing_values(mal_df, gdp_df, countries_info)

    print("\nEngineering features...")
    X, y, processed_df = prepare_features(mal_df, gdp_df)
    print(f"Feature matrix shape: {X.shape}, crisis events: {sum(y)}")

    print("\nTraining model...")
    model = load_model()
    if model is None:
        model, metrics = train_model(X, y, save_model=True)
    else:
        print("Loading existing model")
        metrics = load_metrics()
        if metrics:
            print(f"Loaded metrics: {metrics}")

    # Quick test prediction for Kenya
    pred, prob, _ = predict_crisis("KE", model, processed_df)
    if pred is not None:
        print(f"\nSample prediction for Kenya: crisis={pred}, confidence={prob:.2f}")

    # Initialise the Flask app with the trained model and data
    init_app(model, processed_df, mal_df, countries_info)

    # Determine the port (Render sets PORT environment variable)
    port = int(os.environ.get("PORT", Config.FLASK_PORT))
    host = Config.FLASK_HOST

    print(f"\nStarting API at http://{host}:{port}")
    app.run(host=host, port=port, debug=False)

if __name__ == '__main__':
    main()