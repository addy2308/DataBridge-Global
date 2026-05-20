import requests
import pandas as pd
import time
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import Config

def ensure_cache_dir():
    os.makedirs(Config.CACHE_DIR, exist_ok=True)

def fetch_all_countries():
    """Return a fixed list of countries (fallback)."""
    return [
        {'code': 'KE', 'name': 'Kenya', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'UG', 'name': 'Uganda', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'ET', 'name': 'Ethiopia', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'NG', 'name': 'Nigeria', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'IN', 'name': 'India', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'BD', 'name': 'Bangladesh', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'US', 'name': 'United States', 'region': 'Americas', 'income_level': 'High income'},
        {'code': 'GB', 'name': 'United Kingdom', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'CN', 'name': 'China', 'region': 'Asia', 'income_level': 'Upper middle income'},
        {'code': 'BR', 'name': 'Brazil', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'FR', 'name': 'France', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'DE', 'name': 'Germany', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'JP', 'name': 'Japan', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'ZA', 'name': 'South Africa', 'region': 'Africa', 'income_level': 'Upper middle income'},
        {'code': 'EG', 'name': 'Egypt', 'region': 'Africa', 'income_level': 'Lower middle income'},
    ]

def fetch_single_indicator(country_code, indicator, start_year, end_year):
    url = f"{Config.WORLD_BANK_API_BASE}/country/{country_code}/indicator/{indicator}?format=json&per_page=100"
    results = []
    for attempt in range(Config.MAX_RETRIES):
        try:
            resp = requests.get(url, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                if len(data) >= 2:
                    for rec in data[1]:
                        if rec['value'] not in [None, '']:
                            year = int(rec['date'])
                            if start_year <= year <= end_year:
                                results.append({
                                    'country': country_code,
                                    'year': year,
                                    'value': float(rec['value'])
                                })
                    break
            else:
                if attempt == Config.MAX_RETRIES-1:
                    print(f"Failed {country_code} for {indicator}")
        except Exception as e:
            if attempt == Config.MAX_RETRIES-1:
                print(f"Error {country_code}: {e}")
        time.sleep(0.5)
    return results

def fetch_indicator_cached(indicator, cache_path, countries, start_year, end_year):
    if os.path.exists(cache_path):
        print(f"Loading cached data for {indicator} from {cache_path}")
        return pd.read_csv(cache_path)
    
    print(f"Fetching {indicator} for {len(countries)} countries...")
    all_data = []
    for i in range(0, len(countries), Config.BATCH_SIZE):
        batch = countries[i:i+Config.BATCH_SIZE]
        with ThreadPoolExecutor(max_workers=Config.MAX_WORKERS) as executor:
            futures = {executor.submit(fetch_single_indicator, code, indicator, start_year, end_year): code for code in batch}
            for future in as_completed(futures):
                all_data.extend(future.result())
        print(f"Progress: {min(i+Config.BATCH_SIZE, len(countries))}/{len(countries)}")
        time.sleep(Config.REQUEST_DELAY)
    
    if not all_data:
        raise ValueError(f"No real data fetched for {indicator}. Check API or network.")
    
    df = pd.DataFrame(all_data)
    ensure_cache_dir()
    df.to_csv(cache_path, index=False)
    print(f"Saved {len(df)} records to {cache_path}")
    return df

def fetch_world_bank_data():
    countries_info = fetch_all_countries()
    country_codes = [c['code'] for c in countries_info]
    return fetch_indicator_cached(Config.MALNUTRITION_INDICATOR, Config.MALNUTRITION_CACHE, country_codes, Config.START_YEAR, Config.END_YEAR)

def fetch_gdp_data():
    countries_info = fetch_all_countries()
    country_codes = [c['code'] for c in countries_info]
    df = fetch_indicator_cached(Config.GDP_INDICATOR, Config.GDP_CACHE, country_codes, Config.START_YEAR, Config.END_YEAR)
    df = df.rename(columns={'value': 'gdp'})
    return df