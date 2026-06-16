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

cost_report_raw_path = get_latest_file(f"s3://{S3_BUCKET}/raw/cost_report", "cost_report_raw.parquet")
output_path = f"s3://{S3_BUCKET}/staged/cost_reports_staged/{date.today()}/cost_report_staged.parquet"

con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"SET s3_region = '{AWS_REGION}';")
con.execute(f"SET s3_access_key_id = '{AWS_ACCESS_KEY_ID}';")
con.execute(f"SET s3_secret_access_key = '{AWS_SECRET_ACCESS_KEY}';")

con.execute(f"""
    COPY(SELECT
            "Provider CCN" AS facility_id,
            TRY_CAST("Number of Beds" AS INTEGER) AS num_of_beds,
            TRY_CAST("FTE - Employees on Payroll" AS FLOAT) AS emp_on_payroll,
            TRY_CAST("Total Costs" AS FLOAT) AS total_costs,
            TRY_CAST("Net Patient Revenue" AS FLOAT) AS net_patient_revenue,
            TRY_CAST("Net Income" AS FLOAT) AS net_income,
            "Rural Versus Urban" AS rural_or_urban,
            "Type of Control" AS type_of_control
            FROM '{cost_report_raw_path}')
            TO '{output_path}' (FORMAT PARQUET)
""")

print(f"Saved to {output_path}")