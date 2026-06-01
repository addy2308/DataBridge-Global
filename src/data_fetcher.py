import requests
import pandas as pd
import time
import json
import os
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import Config

def ensure_cache_dir():
    os.makedirs(Config.CACHE_DIR, exist_ok=True)

def get_default_countries():
    """Return a comprehensive fallback list of countries (ISO codes, names, regions)."""
    return [
        {'code': 'AF', 'name': 'Afghanistan', 'region': 'Asia', 'income_level': 'Low income'},
        {'code': 'AL', 'name': 'Albania', 'region': 'Europe', 'income_level': 'Upper middle income'},
        {'code': 'DZ', 'name': 'Algeria', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'AO', 'name': 'Angola', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'AR', 'name': 'Argentina', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'AM', 'name': 'Armenia', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'AU', 'name': 'Australia', 'region': 'Oceania', 'income_level': 'High income'},
        {'code': 'AT', 'name': 'Austria', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'AZ', 'name': 'Azerbaijan', 'region': 'Asia', 'income_level': 'Upper middle income'},
        {'code': 'BS', 'name': 'Bahamas', 'region': 'Americas', 'income_level': 'High income'},
        {'code': 'BH', 'name': 'Bahrain', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'BD', 'name': 'Bangladesh', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'BB', 'name': 'Barbados', 'region': 'Americas', 'income_level': 'High income'},
        {'code': 'BY', 'name': 'Belarus', 'region': 'Europe', 'income_level': 'Upper middle income'},
        {'code': 'BE', 'name': 'Belgium', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'BZ', 'name': 'Belize', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'BJ', 'name': 'Benin', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'BT', 'name': 'Bhutan', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'BO', 'name': 'Bolivia', 'region': 'Americas', 'income_level': 'Lower middle income'},
        {'code': 'BA', 'name': 'Bosnia and Herzegovina', 'region': 'Europe', 'income_level': 'Upper middle income'},
        {'code': 'BW', 'name': 'Botswana', 'region': 'Africa', 'income_level': 'Upper middle income'},
        {'code': 'BR', 'name': 'Brazil', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'BN', 'name': 'Brunei Darussalam', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'BG', 'name': 'Bulgaria', 'region': 'Europe', 'income_level': 'Upper middle income'},
        {'code': 'BF', 'name': 'Burkina Faso', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'BI', 'name': 'Burundi', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'CV', 'name': 'Cabo Verde', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'KH', 'name': 'Cambodia', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'CM', 'name': 'Cameroon', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'CA', 'name': 'Canada', 'region': 'Americas', 'income_level': 'High income'},
        {'code': 'CF', 'name': 'Central African Republic', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'TD', 'name': 'Chad', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'CL', 'name': 'Chile', 'region': 'Americas', 'income_level': 'High income'},
        {'code': 'CN', 'name': 'China', 'region': 'Asia', 'income_level': 'Upper middle income'},
        {'code': 'CO', 'name': 'Colombia', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'KM', 'name': 'Comoros', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'CG', 'name': 'Congo', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'CD', 'name': 'Congo, Dem. Rep.', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'CR', 'name': 'Costa Rica', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'CI', 'name': "Cote d'Ivoire", 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'HR', 'name': 'Croatia', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'CU', 'name': 'Cuba', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'CY', 'name': 'Cyprus', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'CZ', 'name': 'Czech Republic', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'DK', 'name': 'Denmark', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'DJ', 'name': 'Djibouti', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'DM', 'name': 'Dominica', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'DO', 'name': 'Dominican Republic', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'EC', 'name': 'Ecuador', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'EG', 'name': 'Egypt', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'SV', 'name': 'El Salvador', 'region': 'Americas', 'income_level': 'Lower middle income'},
        {'code': 'GQ', 'name': 'Equatorial Guinea', 'region': 'Africa', 'income_level': 'Upper middle income'},
        {'code': 'ER', 'name': 'Eritrea', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'EE', 'name': 'Estonia', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'SZ', 'name': 'Eswatini', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'ET', 'name': 'Ethiopia', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'FJ', 'name': 'Fiji', 'region': 'Oceania', 'income_level': 'Upper middle income'},
        {'code': 'FI', 'name': 'Finland', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'FR', 'name': 'France', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'GA', 'name': 'Gabon', 'region': 'Africa', 'income_level': 'Upper middle income'},
        {'code': 'GM', 'name': 'Gambia', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'GE', 'name': 'Georgia', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'DE', 'name': 'Germany', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'GH', 'name': 'Ghana', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'GR', 'name': 'Greece', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'GD', 'name': 'Grenada', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'GT', 'name': 'Guatemala', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'GN', 'name': 'Guinea', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'GW', 'name': 'Guinea-Bissau', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'GY', 'name': 'Guyana', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'HT', 'name': 'Haiti', 'region': 'Americas', 'income_level': 'Low income'},
        {'code': 'HN', 'name': 'Honduras', 'region': 'Americas', 'income_level': 'Lower middle income'},
        {'code': 'HU', 'name': 'Hungary', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'IS', 'name': 'Iceland', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'IN', 'name': 'India', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'ID', 'name': 'Indonesia', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'IR', 'name': 'Iran', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'IQ', 'name': 'Iraq', 'region': 'Asia', 'income_level': 'Upper middle income'},
        {'code': 'IE', 'name': 'Ireland', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'IL', 'name': 'Israel', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'IT', 'name': 'Italy', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'JM', 'name': 'Jamaica', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'JP', 'name': 'Japan', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'JO', 'name': 'Jordan', 'region': 'Asia', 'income_level': 'Upper middle income'},
        {'code': 'KZ', 'name': 'Kazakhstan', 'region': 'Asia', 'income_level': 'Upper middle income'},
        {'code': 'KE', 'name': 'Kenya', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'KI', 'name': 'Kiribati', 'region': 'Oceania', 'income_level': 'Lower middle income'},
        {'code': 'KP', 'name': 'Korea, Dem. Rep.', 'region': 'Asia', 'income_level': 'Low income'},
        {'code': 'KR', 'name': 'Korea, Rep.', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'KW', 'name': 'Kuwait', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'KG', 'name': 'Kyrgyzstan', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'LA', 'name': 'Lao PDR', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'LV', 'name': 'Latvia', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'LB', 'name': 'Lebanon', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'LS', 'name': 'Lesotho', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'LR', 'name': 'Liberia', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'LY', 'name': 'Libya', 'region': 'Africa', 'income_level': 'Upper middle income'},
        {'code': 'LT', 'name': 'Lithuania', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'LU', 'name': 'Luxembourg', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'MG', 'name': 'Madagascar', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'MW', 'name': 'Malawi', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'MY', 'name': 'Malaysia', 'region': 'Asia', 'income_level': 'Upper middle income'},
        {'code': 'MV', 'name': 'Maldives', 'region': 'Asia', 'income_level': 'Upper middle income'},
        {'code': 'ML', 'name': 'Mali', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'MT', 'name': 'Malta', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'MH', 'name': 'Marshall Islands', 'region': 'Oceania', 'income_level': 'Upper middle income'},
        {'code': 'MR', 'name': 'Mauritania', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'MU', 'name': 'Mauritius', 'region': 'Africa', 'income_level': 'Upper middle income'},
        {'code': 'MX', 'name': 'Mexico', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'FM', 'name': 'Micronesia', 'region': 'Oceania', 'income_level': 'Lower middle income'},
        {'code': 'MD', 'name': 'Moldova', 'region': 'Europe', 'income_level': 'Lower middle income'},
        {'code': 'MN', 'name': 'Mongolia', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'ME', 'name': 'Montenegro', 'region': 'Europe', 'income_level': 'Upper middle income'},
        {'code': 'MA', 'name': 'Morocco', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'MZ', 'name': 'Mozambique', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'MM', 'name': 'Myanmar', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'NA', 'name': 'Namibia', 'region': 'Africa', 'income_level': 'Upper middle income'},
        {'code': 'NR', 'name': 'Nauru', 'region': 'Oceania', 'income_level': 'High income'},
        {'code': 'NP', 'name': 'Nepal', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'NL', 'name': 'Netherlands', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'NZ', 'name': 'New Zealand', 'region': 'Oceania', 'income_level': 'High income'},
        {'code': 'NI', 'name': 'Nicaragua', 'region': 'Americas', 'income_level': 'Lower middle income'},
        {'code': 'NE', 'name': 'Niger', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'NG', 'name': 'Nigeria', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'MK', 'name': 'North Macedonia', 'region': 'Europe', 'income_level': 'Upper middle income'},
        {'code': 'NO', 'name': 'Norway', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'OM', 'name': 'Oman', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'PK', 'name': 'Pakistan', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'PW', 'name': 'Palau', 'region': 'Oceania', 'income_level': 'High income'},
        {'code': 'PS', 'name': 'Palestine', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'PA', 'name': 'Panama', 'region': 'Americas', 'income_level': 'High income'},
        {'code': 'PG', 'name': 'Papua New Guinea', 'region': 'Oceania', 'income_level': 'Lower middle income'},
        {'code': 'PY', 'name': 'Paraguay', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'PE', 'name': 'Peru', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'PH', 'name': 'Philippines', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'PL', 'name': 'Poland', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'PT', 'name': 'Portugal', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'QA', 'name': 'Qatar', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'RO', 'name': 'Romania', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'RU', 'name': 'Russia', 'region': 'Europe', 'income_level': 'Upper middle income'},
        {'code': 'RW', 'name': 'Rwanda', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'WS', 'name': 'Samoa', 'region': 'Oceania', 'income_level': 'Lower middle income'},
        {'code': 'SM', 'name': 'San Marino', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'ST', 'name': 'Sao Tome and Principe', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'SA', 'name': 'Saudi Arabia', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'SN', 'name': 'Senegal', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'RS', 'name': 'Serbia', 'region': 'Europe', 'income_level': 'Upper middle income'},
        {'code': 'SC', 'name': 'Seychelles', 'region': 'Africa', 'income_level': 'High income'},
        {'code': 'SL', 'name': 'Sierra Leone', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'SG', 'name': 'Singapore', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'SK', 'name': 'Slovakia', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'SI', 'name': 'Slovenia', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'SB', 'name': 'Solomon Islands', 'region': 'Oceania', 'income_level': 'Lower middle income'},
        {'code': 'SO', 'name': 'Somalia', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'ZA', 'name': 'South Africa', 'region': 'Africa', 'income_level': 'Upper middle income'},
        {'code': 'SS', 'name': 'South Sudan', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'ES', 'name': 'Spain', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'LK', 'name': 'Sri Lanka', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'SD', 'name': 'Sudan', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'SR', 'name': 'Suriname', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'SE', 'name': 'Sweden', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'CH', 'name': 'Switzerland', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'SY', 'name': 'Syria', 'region': 'Asia', 'income_level': 'Low income'},
        {'code': 'TW', 'name': 'Taiwan', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'TJ', 'name': 'Tajikistan', 'region': 'Asia', 'income_level': 'Low income'},
        {'code': 'TZ', 'name': 'Tanzania', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'TH', 'name': 'Thailand', 'region': 'Asia', 'income_level': 'Upper middle income'},
        {'code': 'TL', 'name': 'Timor-Leste', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'TG', 'name': 'Togo', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'TO', 'name': 'Tonga', 'region': 'Oceania', 'income_level': 'Upper middle income'},
        {'code': 'TT', 'name': 'Trinidad and Tobago', 'region': 'Americas', 'income_level': 'High income'},
        {'code': 'TN', 'name': 'Tunisia', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'TR', 'name': 'Turkiye', 'region': 'Asia', 'income_level': 'Upper middle income'},
        {'code': 'TM', 'name': 'Turkmenistan', 'region': 'Asia', 'income_level': 'Upper middle income'},
        {'code': 'TV', 'name': 'Tuvalu', 'region': 'Oceania', 'income_level': 'Upper middle income'},
        {'code': 'UG', 'name': 'Uganda', 'region': 'Africa', 'income_level': 'Low income'},
        {'code': 'UA', 'name': 'Ukraine', 'region': 'Europe', 'income_level': 'Lower middle income'},
        {'code': 'AE', 'name': 'United Arab Emirates', 'region': 'Asia', 'income_level': 'High income'},
        {'code': 'GB', 'name': 'United Kingdom', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'US', 'name': 'United States', 'region': 'Americas', 'income_level': 'High income'},
        {'code': 'UY', 'name': 'Uruguay', 'region': 'Americas', 'income_level': 'High income'},
        {'code': 'UZ', 'name': 'Uzbekistan', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'VU', 'name': 'Vanuatu', 'region': 'Oceania', 'income_level': 'Lower middle income'},
        {'code': 'VA', 'name': 'Vatican City', 'region': 'Europe', 'income_level': 'High income'},
        {'code': 'VE', 'name': 'Venezuela', 'region': 'Americas', 'income_level': 'Upper middle income'},
        {'code': 'VN', 'name': 'Vietnam', 'region': 'Asia', 'income_level': 'Lower middle income'},
        {'code': 'YE', 'name': 'Yemen', 'region': 'Asia', 'income_level': 'Low income'},
        {'code': 'ZM', 'name': 'Zambia', 'region': 'Africa', 'income_level': 'Lower middle income'},
        {'code': 'ZW', 'name': 'Zimbabwe', 'region': 'Africa', 'income_level': 'Lower middle income'},
    ]

def fetch_all_countries(use_cache=True):
    cache_path = Config.COUNTRIES_CACHE
    if use_cache and os.path.exists(cache_path):
        with open(cache_path, 'r') as f:
            return json.load(f)
    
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
                if countries:
                    if use_cache:
                        ensure_cache_dir()
                        with open(cache_path, 'w') as f:
                            json.dump(countries, f, indent=2)
                    print(f"Fetched {len(countries)} countries from World Bank API")
                    return countries
    except Exception as e:
        print(f"Could not fetch country list: {e}")
    
    # Use fallback list
    fallback = get_default_countries()
    print(f"Using fallback country list with {len(fallback)} countries")
    return fallback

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
        # Generate synthetic data as last resort
        print(f"No real data for {indicator}. Generating synthetic data for demo.")
        return generate_synthetic_data(countries, indicator, start_year, end_year)
    
    df = pd.DataFrame(all_data)
    ensure_cache_dir()
    df.to_csv(cache_path, index=False)
    print(f"Saved {len(df)} records to {cache_path}")
    return df

def generate_synthetic_data(countries, indicator, start_year, end_year):
    np.random.seed(42)
    data = []
    for code in countries:
        # Different base values for malnutrition vs GDP
        if indicator == Config.MALNUTRITION_INDICATOR:
            base = 15 + (sum(ord(ch) for ch in code) % 25)
            for year in range(start_year, end_year+1):
                trend = (year - 2000) * 0.1
                noise = np.random.normal(0, 1.5)
                value = max(5, min(45, base + trend + noise))
                data.append({'country': code, 'year': year, 'value': round(value, 1)})
        else:
            base = 1500 + (sum(ord(ch) for ch in code) % 3000)
            for year in range(start_year, end_year+1):
                growth = (year - 2000) * 50
                noise = np.random.normal(0, 200)
                value = max(300, base + growth + noise)
                data.append({'country': code, 'year': year, 'value': round(value, 0)})
    return pd.DataFrame(data)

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