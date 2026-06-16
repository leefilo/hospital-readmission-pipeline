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

hrrp_raw_path = get_latest_file(f"s3://{S3_BUCKET}/raw/hrrp", "hrrp_raw.parquet")
output_path = f"s3://{S3_BUCKET}/staged/hrrp_staged/{date.today()}/hrrp_staged.parquet"

con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"SET s3_region = '{AWS_REGION}';")
con.execute(f"SET s3_access_key_id = '{AWS_ACCESS_KEY_ID}';")
con.execute(f"SET s3_secret_access_key = '{AWS_SECRET_ACCESS_KEY}';")

con.execute(f"""
    COPY(SELECT 
            "Facility Name" AS facility_name,
            "Facility ID" AS facility_id,
            "State" AS state,
            "Measure Name" AS measure_name,
            TRY_CAST(NULLIF("Number of Discharges", 'N/A') AS INTEGER) AS number_of_discharges,
            "Footnote" AS footnote,
            TRY_CAST(NULLIF("Excess Readmission Ratio", 'N/A') AS FLOAT) AS excess_readmission_ratio,
            TRY_CAST(NULLIF("Predicted Readmission Rate",'N/A') AS FLOAT) AS predicted_readmission_ratio,
            TRY_CAST(NULLIF("Expected Readmission Rate", 'N/A') AS FLOAT) AS expected_readmission_ratio,
            TRY_CAST(NULLIF(NULLIF("Number of Readmissions", 'N/A'), 'Too Few to Report') AS INTEGER) AS number_of_readmissions,
            CAST("Start Date" AS DATE) as start_date,
            STRPTIME("End Date", '%m/%d/%Y') AS end_date
            FROM '{hrrp_raw_path}')
            TO '{output_path}' (FORMAT PARQUET)
""")

print(f"Saved to {output_path}")