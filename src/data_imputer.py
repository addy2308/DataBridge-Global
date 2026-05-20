import pandas as pd
import numpy as np

def impute_missing_values(mal_df, gdp_df, countries_info):
    """Impute missing values using forward/backward fill, regional averages."""
    if not countries_info or len(countries_info) == 0:
        print("   No country metadata – using simple imputation")
        mal_df = mal_df.sort_values(['country', 'year'])
        mal_df['value'] = mal_df.groupby('country')['value'].transform(lambda x: x.ffill().bfill())
        mal_df['value'] = mal_df['value'].fillna(mal_df['value'].mean())
        
        gdp_df = gdp_df.sort_values(['country', 'year'])
        # Ensure column name is 'gdp'
        if 'gdp' not in gdp_df.columns:
            gdp_df = gdp_df.rename(columns={'value': 'gdp'})
        gdp_df['gdp'] = gdp_df.groupby('country')['gdp'].transform(lambda x: x.ffill().bfill())
        gdp_df['gdp'] = gdp_df['gdp'].fillna(gdp_df['gdp'].mean())
        return mal_df[['country', 'year', 'value']], gdp_df[['country', 'year', 'gdp']]
    
    # Merge with country info
    info_df = pd.DataFrame(countries_info)
    mal_df = mal_df.merge(info_df, left_on='country', right_on='code', how='left')
    # Ensure GDP has 'gdp' column
    if 'gdp' not in gdp_df.columns and 'value' in gdp_df.columns:
        gdp_df = gdp_df.rename(columns={'value': 'gdp'})
    gdp_df = gdp_df.merge(info_df, left_on='country', right_on='code', how='left')
    
    # Impute malnutrition
    mal_df = mal_df.sort_values(['country', 'year'])
    mal_df['value'] = mal_df.groupby('country')['value'].transform(lambda x: x.ffill().bfill())
    if mal_df['value'].isna().any() and 'region' in mal_df.columns:
        region_year_means = mal_df.groupby(['region', 'year'])['value'].mean()
        for idx, row in mal_df[mal_df['value'].isna()].iterrows():
            reg = row['region']
            yr = row['year']
            if pd.notna(reg) and (reg, yr) in region_year_means:
                mal_df.at[idx, 'value'] = region_year_means[(reg, yr)]
    mal_df['value'] = mal_df['value'].fillna(mal_df['value'].mean())
    
    # Impute GDP
    gdp_df = gdp_df.sort_values(['country', 'year'])
    gdp_df['gdp'] = gdp_df.groupby('country')['gdp'].transform(lambda x: x.ffill().bfill())
    if gdp_df['gdp'].isna().any() and 'region' in gdp_df.columns:
        region_year_gdp = gdp_df.groupby(['region', 'year'])['gdp'].mean()
        for idx, row in gdp_df[gdp_df['gdp'].isna()].iterrows():
            reg = row['region']
            yr = row['year']
            if pd.notna(reg) and (reg, yr) in region_year_gdp:
                gdp_df.at[idx, 'gdp'] = region_year_gdp[(reg, yr)]
    gdp_df['gdp'] = gdp_df['gdp'].fillna(gdp_df['gdp'].mean())
    
    return mal_df[['country', 'year', 'value']], gdp_df[['country', 'year', 'gdp']]