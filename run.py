import sys
from config import Config
from src.data_fetcher import fetch_world_bank_data
from src.feature_engineering import prepare_features
from src.model_trainer import train_model, load_model
from src.predictor import predict_crisis
from api.app import app, init_app

def main():
    print("="*60)
    print("DataBridge Global Demo - Malnutrition Crisis Detection")
    print("="*60)
    
    print("\n[1] Fetching data...")
    raw_df = fetch_world_bank_data()
    print(f"Got {len(raw_df)} records")
    
    print("\n[2] Feature engineering...")
    X, y, processed_df = prepare_features(raw_df)
    print(f"Features shape: {X.shape}, crisis events: {sum(y)}")
    
    print("\n[3] Training model...")
    model = load_model()
    if model is None:
        model = train_model(X, y, save_model=True)
    else:
        print("Loaded existing model")
    
    # Test prediction
    pred, prob, _ = predict_crisis("KE", model, processed_df)
    if pred is not None:
        print(f"\n[4] Sample: Kenya next year crisis = {pred} (prob={prob:.2f})")
    
    init_app(model, processed_df, raw_df)
    print(f"\n[5] Starting sleek dashboard at http://{Config.FLASK_HOST}:{Config.FLASK_PORT}")
    app.run(host=Config.FLASK_HOST, port=Config.FLASK_PORT, debug=False)

if __name__ == '__main__':
    main()