import os
from datetime import date
import duckdb

S3_BUCKET = os.environ.get("S3_BUCKET")
AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.environ.get("AWS_DEFAULT_REGION")

con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"SET s3_region = '{AWS_REGION}';")
con.execute(f"SET s3_access_key_id = '{AWS_ACCESS_KEY_ID}';")
con.execute(f"SET s3_secret_access_key = '{AWS_SECRET_ACCESS_KEY}';")

# S3 output path
output_path = f"s3://{S3_BUCKET}/raw/cost_report/{date.today()}/cost_report_raw.parquet"

# Execute within duckdb (parquet format)
con.execute(f"""
    COPY (SELECT * FROM read_csv_auto('https://data.cms.gov/sites/default/files/2026-01/3c39f483-c7e0-4025-8396-4df76942e10f/CostReport_2023_Final.csv'))
    TO '{output_path}' (FORMAT PARQUET) 
""")

print(f"Saved to {output_path}")