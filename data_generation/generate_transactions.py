import pandas as pd
import numpy as np
import uuid
from datetime import datetime, timedelta
import random
import os

def generate_transactions(num_records=5000):
    np.random.seed(42)
    random.seed(42)

    business_types = ['LOAN', 'BOND', 'GUARANTEE', 'LC', 'FORFAITING', 'EXPORT_FACTORING', 'EQUITY', 'DERIVATIVE']
    entity_types = ['CORPORATE', 'SPV', 'FUND', 'BRANCH', 'INDIVIDUAL', 'GOVT', 'INTL_ORG']
    countries = ['FR', 'LU', 'US', 'CA', 'CN', 'GB', 'DE', 'CH', 'JP', 'SG']
    currencies = ['EUR', 'USD', 'GBP', 'CNY', 'CAD']
    hqla_levels = ['1', '2A', '2B', 'NON']

    data = {
        'transaction_id': [str(uuid.uuid4()) for _ in range(num_records)],
        'booking_date': [datetime.now() - timedelta(days=random.randint(0, 365)) for _ in range(num_records)],
        'business_type': np.random.choice(business_types, num_records),
        'direct_borrower_id': [f"CUST_{random.randint(1000, 9999)}" for _ in range(num_records)],
        'direct_borrower_country': np.random.choice(countries, num_records),
        'ultimate_debtor_country': np.random.choice(countries, num_records),
        'entity_type': np.random.choice(entity_types, num_records),
        'exposure_amount': np.round(np.random.uniform(10000, 5000000, num_records), 2),
        'currency': np.random.choice(currencies, num_records),
        'has_mitigation': np.random.choice([True, False], num_records, p=[0.3, 0.7]),
        'is_on_balance': np.random.choice([True, False], num_records, p=[0.8, 0.2]),
        'asset_type': np.random.choice(['CASH', 'SECURITIES', 'OTHER'], num_records),
        'hqla_level': np.random.choice(hqla_levels, num_records, p=[0.1, 0.1, 0.1, 0.7]),
        'maturity_date': [datetime.now() + timedelta(days=random.randint(30, 1825)) for _ in range(num_records)]
    }

    df = pd.DataFrame(data)

    df['guarantor_country'] = np.where(df['has_mitigation'], np.random.choice(countries, num_records), None)
    
    df['mitigation_amount'] = np.where(
        df['has_mitigation'], 
        np.round(df['exposure_amount'] * np.random.uniform(0.5, 1.0, num_records), 2), 
        0
    )

    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, 'transactions.csv')
    df.to_csv(output_path, index=False)
    print(f"Generated {num_records} transactions at {output_path}")

if __name__ == "__main__":
    generate_transactions()