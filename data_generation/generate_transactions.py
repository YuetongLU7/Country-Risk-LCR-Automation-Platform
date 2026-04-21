import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

def generate_cr_data(num_records=5000):
    np.random.seed(42)
    random.seed(42)

    days_to_generate = 20
    records_per_day = num_records // days_to_generate
    
    all_records = []
    countries = ['LU', 'FR', 'HK', 'NZ', 'CN', 'US', 'GB', 'DE', 'INT'] 
    
    def generate_business_info():
        rand_val = random.random()
        if rand_val < 0.2:
            return f"2050{random.randint(10000000, 99999999)}", "Central Bank Reserve/Overseas FI", "Settlement Deposits", "Other Sovereign"
        elif rand_val < 0.4:
            return f"MM{random.randint(1000000000, 9999999999)}", "Interbank Lending", "Interbank Placement", "Non-Sovereign"
        elif rand_val < 0.7:
            prefix = random.choice(['LD', 'PDLD'])
            b_type = random.choice(['Fixed Asset Loan', 'Working Capital Loan', 'M&A Loan'])
            return f"{prefix}{random.randint(1000000000, 9999999999)}", "Corporate Loan", b_type, "Non-Sovereign"
        elif rand_val < 0.85:
            return f"MD{random.randint(1000000000, 9999999999)}", "Guarantee", "Outward Guarantee", "Non-Sovereign"
        else:
            return f"999999-4.{random.randint(100000, 999999)}-017", "FVTOCI/Treasury Bonds", "Proprietary Bond Investment", "Sovereign Bond"

    for i in range(days_to_generate):
        current_snapshot = datetime.now().date() - timedelta(days=i)
        
        for _ in range(records_per_day):
            biz_id, prin_subj, biz_type, sov_claim = generate_business_info()
            principal = round(random.uniform(500_000, 50_000_000), 2)
            has_mitigation = random.choice([True, False, False]) # 1/3 的概率有担保缓释
            direct_country = random.choice(countries)
            
            all_records.append({
                'snapshot_date': current_snapshot,
                'reporting_institution': 'LUX',
                'operating_country': 'LU',
                'local_currency': 'EUR',
                'cif_id': f"CIF{random.randint(10000, 99999)}",
                'corporate_name': f"CORPORATE ENTITY {random.randint(1000,9999)} LTD",
                'main_operating_country': direct_country,
                'g51_customer_class': random.choice(['CORPORATE', 'FINANCIAL_INSTITUTION', 'GOVERNMENT']),
                'is_sovereign': 'Yes' if sov_claim != 'Non-Sovereign' else 'No',
                'direct_risk_country': direct_country,
                'business_id': biz_id,
                'principal_subject': prin_subj,
                'business_type': biz_type,
                'sovereign_claim_class': sov_claim,
                'business_currency': random.choice(['EUR', 'USD']),
                'value_date': current_snapshot - timedelta(days=random.randint(10, 365)),
                'maturity_date': current_snapshot + timedelta(days=random.randint(30, 1800)),
                'principal_balance_eur': principal,
                'interest_receivable_eur': round(principal * 0.02, 2),
                'ecl_provision_eur': round(principal * random.uniform(0.001, 0.02), 2),
                'direct_overseas_claim_eur': principal,
                'mitigation_instrument': random.choice(['Head Office Guarantee', 'Cash Pledge']) if has_mitigation else 'None',
                'risk_transferred_country': random.choice(['CN', 'FR', 'US']) if has_mitigation else None,
                'risk_transferred_amount_eur': principal * 0.8 if has_mitigation else 0,
                'off_balance_ccf_eur': principal * 0.5 if 'MD' in biz_id else 0,
                'cross_border_category': 'Cross-border' if direct_country != 'LU' else 'Local',
                'is_local_ccy_claim': 'Yes' if random.choice(['EUR', 'USD']) == 'EUR' else 'No',
                'destination_country': direct_country,
                't24_customer_id': f"{random.randint(100000, 999999)}"
            })

    df = pd.DataFrame(all_records)
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'transactions.csv')
    df.to_csv(output_path, index=False)
    print(f"Generated {num_records} G51 records across {days_to_generate} snapshot days at {output_path}")

if __name__ == "__main__":
    generate_cr_data()