import pandas as pd
import os

def generate_ratings():
    ratings_data = [
        {'country_code': 'HK', 'country_name': 'Hong Kong', 'region': 'Asia', 'sovereign_rating': 'AA+', 'country_limit_eur': 10_000_000_000},
        {'country_code': 'FR', 'country_name': 'France', 'region': 'Europe', 'sovereign_rating': 'AA', 'country_limit_eur': 6_000_000_000},
        {'country_code': 'NZ', 'country_name': 'New Zealand', 'region': 'Oceania', 'sovereign_rating': 'AAA', 'country_limit_eur': 200_000_000},
        {'country_code': 'LU', 'country_name': 'Luxembourg', 'region': 'Europe', 'sovereign_rating': 'AAA', 'country_limit_eur': 15_000_000_000},
        {'country_code': 'INT', 'country_name': 'International Organizations', 'region': 'Global', 'sovereign_rating': 'AAA', 'country_limit_eur': 1_000_000_000},
        {'country_code': 'CN', 'country_name': 'China', 'region': 'Asia', 'sovereign_rating': 'A+', 'country_limit_eur': 20_000_000_000},
        {'country_code': 'US', 'country_name': 'United States', 'region': 'North America', 'sovereign_rating': 'AA+', 'country_limit_eur': 12_000_000_000},
        {'country_code': 'GB', 'country_name': 'United Kingdom', 'region': 'Europe', 'sovereign_rating': 'AA', 'country_limit_eur': 5_000_000_000},
        {'country_code': 'DE', 'country_name': 'Germany', 'region': 'Europe', 'sovereign_rating': 'AAA', 'country_limit_eur': 8_000_000_000}
    ]

    df = pd.DataFrame(ratings_data)
    
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, 'country_ratings.csv')
    df.to_csv(output_path, index=False)
    print(f"Generated country limits mapping at {output_path}")

if __name__ == "__main__":
    generate_ratings()