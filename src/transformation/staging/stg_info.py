import os
import duckdb
import sys
from datetime import date

BASE_DIR = os.environ.get("BASE_DIR", "")
S3_BUCKET = os.environ.get("S3_BUCKET")
AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.environ.get("AWS_DEFAULT_REGION")

sys.path.append(f"{BASE_DIR}src")
from utils import get_latest_file

hospital_info_raw_path = get_latest_file(f"s3://{S3_BUCKET}/raw/hospital_info", "hospital_info_raw.parquet")
output_path = f"s3://{S3_BUCKET}/staged/hospital_info_staged/{date.today()}/hospital_info_staged.parquet"

con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"SET s3_region = '{AWS_REGION}';")
con.execute(f"SET s3_access_key_id = '{AWS_ACCESS_KEY_ID}';")
con.execute(f"SET s3_secret_access_key = '{AWS_SECRET_ACCESS_KEY}';")

con.execute(f"""
    COPY(SELECT
            "Facility ID" AS facility_id,
            "Hospital Type" AS hospital_type,
            "Hospital Ownership" AS hospital_ownership,
            "Emergency Services" AS emergency_services,
            TRY_CAST(NULLIF("Hospital overall rating", 'Not Available') AS INTEGER) AS hospital_overall_rating
            FROM '{hospital_info_raw_path}')
            TO '{output_path}' (FORMAT PARQUET)
""")

print(f"Saved to {output_path}")