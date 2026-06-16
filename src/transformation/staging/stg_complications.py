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

complications_raw_path = get_latest_file(f"s3://{S3_BUCKET}/raw/complications", "complications_raw.parquet")
output_path = f"s3://{S3_BUCKET}/staged/complications_staged/{date.today()}/complications_staged.parquet"

con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"SET s3_region = '{AWS_REGION}';")
con.execute(f"SET s3_access_key_id = '{AWS_ACCESS_KEY_ID}';")
con.execute(f"SET s3_secret_access_key = '{AWS_SECRET_ACCESS_KEY}';")

con.execute(f"""
    COPY(SELECT 
            "Facility ID" AS facility_id,
            "Measure ID" AS measure_id,
            "Measure Name" AS measure_name,
            "Compared to National" AS compared_to_national,
            TRY_CAST(NULLIF("Denominator", 'Not Available') AS INTEGER) AS denominator,
            TRY_CAST(NULLIF("Score", 'Not Available') AS float) AS score,
            TRY_CAST(NULLIF("Lower Estimate", 'Not Available') AS float) AS lower_estimate,
            TRY_CAST(NULLIF("Higher Estimate", 'Not Available') AS float) AS higher_estimate
            FROM '{complications_raw_path}')
            TO '{output_path}' (FORMAT PARQUET)
""")

print(f"Saved to {output_path}")