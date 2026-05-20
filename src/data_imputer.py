import pandas as pd

def impute_missing_values(mal_df, gdp_df, countries_info):
    # Simple imputation: forward/backward fill per country
    mal_df = mal_df.sort_values(['country', 'year'])
    mal_df['value'] = mal_df.groupby('country')['value'].transform(lambda x: x.ffill().bfill())
    # If still missing, use global mean
    mal_df['value'] = mal_df['value'].fillna(mal_df['value'].mean())
    
    gdp_df = gdp_df.sort_values(['country', 'year'])
    gdp_df['gdp'] = gdp_df.groupby('country')['gdp'].transform(lambda x: x.ffill().bfill())
    gdp_df['gdp'] = gdp_df['gdp'].fillna(gdp_df['gdp'].mean())
    
    return mal_df[['country', 'year', 'value']], gdp_df[['country', 'year', 'gdp']]