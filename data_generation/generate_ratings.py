import pandas as pd
import os

def generate_ratings():
    ratings_data = [
        {'country_code': 'US', 'country_name': 'United States', 'rating': 'AAA', 'risk_weight': 0.0, 'risk_tier': 1, 'region': 'North America', 'is_sanctioned': False},
        {'country_code': 'CA', 'country_name': 'Canada', 'rating': 'AAA', 'risk_weight': 0.0, 'risk_tier': 1, 'region': 'North America', 'is_sanctioned': False},
        {'country_code': 'FR', 'country_name': 'France', 'rating': 'AA', 'risk_weight': 0.2, 'risk_tier': 2, 'region': 'Europe', 'is_sanctioned': False},
        {'country_code': 'LU', 'country_name': 'Luxembourg', 'rating': 'AAA', 'risk_weight': 0.0, 'risk_tier': 1, 'region': 'Europe', 'is_sanctioned': False},
        {'country_code': 'GB', 'country_name': 'United Kingdom', 'rating': 'AA', 'risk_weight': 0.2, 'risk_tier': 2, 'region': 'Europe', 'is_sanctioned': False},
        {'country_code': 'DE', 'country_name': 'Germany', 'rating': 'AAA', 'risk_weight': 0.0, 'risk_tier': 1, 'region': 'Europe', 'is_sanctioned': False},
        {'country_code': 'CH', 'country_name': 'Switzerland', 'rating': 'AAA', 'risk_weight': 0.0, 'risk_tier': 1, 'region': 'Europe', 'is_sanctioned': False},
        {'country_code': 'CN', 'country_name': 'China', 'rating': 'A', 'risk_weight': 0.5, 'risk_tier': 3, 'region': 'Asia', 'is_sanctioned': False},
        {'country_code': 'JP', 'country_name': 'Japan', 'rating': 'A', 'risk_weight': 0.5, 'risk_tier': 3, 'region': 'Asia', 'is_sanctioned': False},
        {'country_code': 'SG', 'country_name': 'Singapore', 'rating': 'AAA', 'risk_weight': 0.0, 'risk_tier': 1, 'region': 'Asia', 'is_sanctioned': False}
    ]

    df = pd.DataFrame(ratings_data)
    
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, 'country_ratings.csv')
    df.to_csv(output_path, index=False)
    print(f"Generated country ratings at {output_path}")

if __name__ == "__main__":
    generate_ratings()