# DataBridge Global Demo – Malnutrition Crisis Detection

## Setup
1. Create virtual environment: `python -m venv venv`
2. Activate: `source venv/bin/activate` (or `venv\Scripts\activate` on Windows)
3. Install: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` (no changes needed)

## Run
`python run.py`

The Flask API will start on http://localhost:5000

## Test
`curl "http://localhost:5000/predict?country=KE"`

## API Endpoints
- GET `/predict?country=XX` → returns crisis risk for next year
- GET `/health` → status check