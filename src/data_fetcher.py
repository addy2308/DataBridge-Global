import requests
import pandas as pd
import time
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import Config

def fetch_all_countries():
    """Fetch list of all countries from World Bank API – simplified version."""
    url = f"{Config.WORLD_BANK_API_BASE}/country?format=json&per_page=300"
    try:
        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            data = response.json()
            if len(data) >= 2:
                countries = []
                for country in data[1]:
                    code = country.get('id', '')
                    if len(code) == 2:
                        countries.append({
                            'code': code,
                            'name': country.get('name', code),
                            'region': country.get('region', {}).get('value', 'Unknown'),
                            'income_level': country.get('incomeLevel', {}).get('value', 'Unknown')
                        })
                print(f"✅ Fetched {len(countries)} countries from World Bank")
                return countries
    except Exception as e:
        print(f"⚠️ Could not fetch country list: {e}")
    
    # Fallback list
    fallback = [
        {'code': 'KE', 'name': 'Kenya', 'region': 'Sub-Saharan Africa', 'income_level': 'Lower middle income'},
        {'code': 'UG', 'name': 'Uganda', 'region': 'Sub-Saharan Africa', 'income_level': 'Low income'},
        {'code': 'ET', 'name': 'Ethiopia', 'region': 'Sub-Saharan Africa', 'income_level': 'Low income'},
        {'code': 'NG', 'name': 'Nigeria', 'region': 'Sub-Saharan Africa', 'income_level': 'Lower middle income'},
        {'code': 'IN', 'name': 'India', 'region': 'South Asia', 'income_level': 'Lower middle income'},
        {'code': 'BD', 'name': 'Bangladesh', 'region': 'South Asia', 'income_level': 'Lower middle income'},
        {'code': 'US', 'name': 'United States', 'region': 'North America', 'income_level': 'High income'},
        {'code': 'GB', 'name': 'United Kingdom', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'CN', 'name': 'China', 'region': 'East Asia', 'income_level': 'Upper middle income'},
        {'code': 'BR', 'name': 'Brazil', 'region': 'Latin America', 'income_level': 'Upper middle income'},
    ]
    print(f"⚠️ Using fallback list of {len(fallback)} demo countries")
    return fallback

def fetch_single_indicator(country_code, indicator, start_year, end_year):
    """Fetch one indicator for one country – used in parallel. Returns list of dicts with 'country', 'year', 'value'."""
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
                    print(f"✗ Failed {country_code} for {indicator}")
        except Exception as e:
            if attempt == Config.MAX_RETRIES-1:
                print(f"✗ Error {country_code}: {e}")
        time.sleep(0.5)
    return results

def fetch_world_bank_data(indicator_code=None, countries=None, start_year=None, end_year=None):
    """Fetch malnutrition indicator for all countries."""
    if indicator_code is None:
        indicator_code = Config.MALNUTRITION_INDICATOR
    if start_year is None:
        start_year = Config.START_YEAR
    if end_year is None:
        end_year = Config.END_YEAR
    
    if countries is None:
        all_countries = fetch_all_countries()
        countries = [c['code'] for c in all_countries]
    elif countries and isinstance(countries[0], dict):
        countries = [c['code'] for c in countries]
    
    if not countries:
        countries = Config.DEFAULT_COUNTRIES
    
    print(f"🌍 Fetching {indicator_code} for {len(countries)} countries...")
    all_data = []
    for i in range(0, len(countries), Config.BATCH_SIZE):
        batch = countries[i:i+Config.BATCH_SIZE]
        with ThreadPoolExecutor(max_workers=Config.MAX_WORKERS) as executor:
            futures = {executor.submit(fetch_single_indicator, code, indicator_code, start_year, end_year): code for code in batch}
            for future in as_completed(futures):
                all_data.extend(future.result())
        print(f"   Progress: {min(i+Config.BATCH_SIZE, len(countries))}/{len(countries)}")
        time.sleep(Config.REQUEST_DELAY)
    
    if not all_data:
        print("⚠️ No real malnutrition data – generating synthetic")
        return generate_synthetic_malnutrition(countries, start_year, end_year)
    
    df = pd.DataFrame(all_data)
    print(f"✅ Retrieved {len(df)} real records for {df['country'].nunique()} countries")
    return df

def generate_synthetic_malnutrition(countries, start_year, end_year):
    np.random.seed(42)
    data = []
    for code in countries:
        base = 15 + (sum(ord(ch) for ch in code) % 25)
        for year in range(start_year, end_year+1):
            trend = (year-2000)*0.1
            noise = np.random.normal(0, 1.5)
            value = max(5, min(45, base + trend + noise))
            data.append({'country': code, 'year': year, 'value': round(value,1)})
    print(f"✅ Generated synthetic malnutrition data for {len(countries)} countries")
    return pd.DataFrame(data)

def fetch_gdp_data(countries=None, start_year=None, end_year=None):
    """Fetch GDP per capita and rename column to 'gdp'."""
    if start_year is None:
        start_year = Config.START_YEAR
    if end_year is None:
        end_year = Config.END_YEAR
    if countries is None:
        all_countries = fetch_all_countries()
        countries = [c['code'] for c in all_countries]
    if not countries:
        countries = Config.DEFAULT_COUNTRIES
    
    indicator = "NY.GDP.PCAP.CD"
    print(f"💰 Fetching GDP for {len(countries)} countries...")
    all_data = []
    for i in range(0, len(countries), Config.BATCH_SIZE):
        batch = countries[i:i+Config.BATCH_SIZE]
        with ThreadPoolExecutor(max_workers=Config.MAX_WORKERS) as executor:
            futures = {executor.submit(fetch_single_indicator, code, indicator, start_year, end_year): code for code in batch}
            for future in as_completed(futures):
                all_data.extend(future.result())
        time.sleep(Config.REQUEST_DELAY)
    
    if not all_data:
        print("⚠️ No real GDP – generating synthetic GDP")
        return generate_synthetic_gdp(countries, start_year, end_year)
    
    df = pd.DataFrame(all_data)
    # Rename 'value' column to 'gdp' for clarity
    df = df.rename(columns={'value': 'gdp'})
    print(f"✅ Retrieved {len(df)} real GDP records")
    return df

def generate_synthetic_gdp(countries, start_year, end_year):
    np.random.seed(43)
    data = []
    for c in countries:
        base = 1500 + (sum(ord(ch) for ch in c) % 3000)
        for year in range(start_year, end_year+1):
            growth = (year-2000)*50
            noise = np.random.normal(0, 200)
            val = max(300, base + growth + noise)
            data.append({'country': c, 'year': year, 'gdp': round(val,0)})
    return pd.DataFrame(data)