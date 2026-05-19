import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    WORLD_BANK_API_BASE = os.getenv("WORLD_BANK_API_BASE", "http://api.worldbank.org/v2")
    CRISIS_THRESHOLD = float(os.getenv("CRISIS_THRESHOLD", 20.0))
    N_LAGS = int(os.getenv("N_LAGS", 2))
    FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")
    FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))
    
    MALNUTRITION_INDICATOR = "SN.ITK.DEFC.ZS"
    DEFAULT_COUNTRIES = ["KE", "UG", "ET", "NG", "IN", "BD"]
    START_YEAR = 2000
    END_YEAR = 2022