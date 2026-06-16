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

complications_staged = get_latest_file(f"s3://{S3_BUCKET}/staged/complications_staged", "complications_staged.parquet")
cost_reports_staged = get_latest_file(f"s3://{S3_BUCKET}/staged/cost_reports_staged", "cost_report_staged.parquet")
hospital_information_staged = get_latest_file(f"s3://{S3_BUCKET}/staged/hospital_info_staged", "hospital_info_staged.parquet")
hrrp_staged = get_latest_file(f"s3://{S3_BUCKET}/staged/hrrp_staged", "hrrp_staged.parquet")

output_path = f"s3://{S3_BUCKET}/mart/{date.today()}/hospital_performance_mart.parquet"

con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"SET s3_region = '{AWS_REGION}';")
con.execute(f"SET s3_access_key_id = '{AWS_ACCESS_KEY_ID}';")
con.execute(f"SET s3_secret_access_key = '{AWS_SECRET_ACCESS_KEY}';")

con.execute(f"""
    COPY (
        WITH hrrp_pivoted AS (
            PIVOT '{hrrp_staged}'
            ON measure_name
            USING FIRST(excess_readmission_ratio)
            GROUP BY facility_id, facility_name, state
        ),
        complications_pivoted AS (
            PIVOT '{complications_staged}'
            ON measure_id
            USING FIRST(score)
            GROUP BY facility_id
        )
        SELECT 
            hrrp.*,
            comp.* EXCLUDE (facility_id),
            hosp.* EXCLUDE (facility_id),
            cost.* EXCLUDE (facility_id)
        FROM hrrp_pivoted AS hrrp
        LEFT JOIN complications_pivoted AS comp ON hrrp.facility_id = comp.facility_id
        LEFT JOIN '{hospital_information_staged}' AS hosp ON hrrp.facility_id = hosp.facility_id
        LEFT JOIN '{cost_reports_staged}' AS cost ON hrrp.facility_id = cost.facility_id
    ) TO '{output_path}' (FORMAT PARQUET)
""")

print(f"Mart created at {output_path}")