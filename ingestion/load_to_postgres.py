import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import urllib.parse

load_dotenv()

DB_HOST = os.getenv('DB_HOST')
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')
DB_NAME = os.getenv('DB_NAME')

def load_data():
    encoded_user = urllib.parse.quote_plus(DB_USER)
    encoded_password = urllib.parse.quote_plus(DB_PASSWORD)
    connection_string = f"postgresql://{encoded_user}:{encoded_password}@{DB_HOST}:5432/{DB_NAME}"
    engine = create_engine(connection_string)

    try:
        df_transactions = pd.read_csv('data_generation/output/transactions.csv')
        df_ratings = pd.read_csv('data_generation/output/country_ratings.csv')

        print("Connecting to Azure PostgreSQL...")

        with engine.connect() as conn:
            conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw;"))
            conn.commit()
            print("Schema 'raw' verified.")

        print("Uploading transactions...")
        df_transactions.to_sql('transactions', engine, schema='raw', if_exists='replace', index=False)
        
        print("Uploading country ratings...")
        df_ratings.to_sql('country_ratings', engine, schema='raw', if_exists='replace', index=False)

        print("Success: Data loaded into Azure PostgreSQL.")

    except Exception as e:
        print(f"Ingestion Error: {e}")

if __name__ == "__main__":
    load_data()