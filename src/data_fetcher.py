import requests, pandas as pd, time, numpy as np
from config import Config

def fetch_world_bank_data(indicator_code=None, countries=None, start_year=None, end_year=None, max_retries=2):
    if indicator_code is None: indicator_code = Config.MALNUTRITION_INDICATOR
    if countries is None: countries = Config.DEFAULT_COUNTRIES
    if start_year is None: start_year = Config.START_YEAR
    if end_year is None: end_year = Config.END_YEAR

    all_data = []
    for country_code in countries:
        url = f"{Config.WORLD_BANK_API_BASE}/country/{country_code}/indicator/{indicator_code}?format=json&per_page=100"
        for attempt in range(max_retries):
            try:
                response = requests.get(url, timeout=15)
                if response.status_code == 200:
                    data = response.json()
                    if len(data) >= 2:
                        records = data[1]
                        for rec in records:
                            if rec['value'] not in [None, '']:
                                year = int(rec['date'])
                                if start_year <= year <= end_year:
                                    all_data.append({'country': country_code, 'year': year, 'value': float(rec['value'])})
                        break
            except:
                if attempt == max_retries-1: print(f"Could not fetch {country_code}")
                time.sleep(1)
    
    if not all_data:
        print("No real data. Generating synthetic demo data...")
        return generate_synthetic_data(countries, start_year, end_year)
    return pd.DataFrame(all_data)

def generate_synthetic_data(countries, start_year, end_year):
    data = []
    base_vals = {'KE':18, 'UG':22, 'ET':25, 'NG':15, 'IN':14, 'BD':19}
    for country in countries:
        base = base_vals.get(country, 17)
        for year in range(start_year, end_year+1):
            trend = (year-2000)*0.1
            noise = np.random.normal(0, 1.5)
            value = max(5, min(40, base + trend + noise))
            data.append({'country':country, 'year':year, 'value':round(value,1)})
    print(f"Generated {len(data)} synthetic records")
    return pd.DataFrame(data)