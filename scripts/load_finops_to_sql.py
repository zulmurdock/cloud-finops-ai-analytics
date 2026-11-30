import os
from urllib.parse import quote_plus
import pandas as pd
from sqlalchemy import create_engine, text

USER = "your_username"
PASSWORD = quote_plus("your_password")
HOST = "localhost"
PORT = 3306
DATABASE = "finops_db"
CLEAN_DIR = "data/cleaned"

engine = create_engine(f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}")

tables = [
    ("Dim_Date.csv", "dim_date"),
    ("Dim_Customer.csv", "dim_customer"),
    ("Dim_Cloud_Service.csv", "dim_cloud_service"),
    ("Dim_AI_Model.csv", "dim_ai_model"),
    ("Fact_Cloud_Billing.csv", "fact_cloud_billing"),
    ("Fact_AI_API_Usage.csv", "fact_ai_api_usage"),
]

with engine.begin() as conn:
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
    for csv_name, table_name in tables:
        conn.execute(text(f"TRUNCATE TABLE {table_name};"))
        path = os.path.join(CLEAN_DIR, csv_name)
        df = pd.read_csv(path)
        if "Price_Verified_Date" in df.columns:
            df["Price_Verified_Date"] = pd.to_datetime(df["Price_Verified_Date"], errors="coerce").dt.date
        df.to_sql(table_name, con=engine, if_exists="append", index=False, chunksize=5000)
        print(f"Loaded {len(df):,} rows into {table_name}")
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
