import requests
import os
from datetime import date
import duckdb

S3_BUCKET = os.environ.get("S3_BUCKET")
AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.environ.get("AWS_DEFAULT_REGION")

datasets = {
    "hrrp": "9n3s-kdb3",
    "hospital_info": "xubh-q36u",
    "complications": "ynj2-r877"
}

for key, value in datasets.items():
    currSet = key
    datasetID = value

    # Declare url and grab data using get()
    url = f"https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/{datasetID}?show-reference-ids=false"
    response = requests.get(url)

    if response.status_code == 200:
        print("Success!")
    else:
        print(f"Request failed with status code: {response.status_code}")

    # Store data response in json format
    data = response.json()

    # Store duckdb connection and configure S3 access
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    con.execute(f"SET s3_region = '{AWS_REGION}';")
    con.execute(f"SET s3_access_key_id = '{AWS_ACCESS_KEY_ID}';")
    con.execute(f"SET s3_secret_access_key = '{AWS_SECRET_ACCESS_KEY}';")

    # Parse returned json for downloadURL
    downloadURL = data["distribution"][0]["data"]["downloadURL"]

    # Designate data with S3 path
    output_path = f"s3://{S3_BUCKET}/raw/{currSet}/{date.today()}/{currSet}_raw.parquet"

    # Use duckdb to output current raw data into files in parquet format
    con.execute(f"""
        COPY (SELECT * FROM read_csv_auto('{downloadURL}'))
        TO '{output_path}' (FORMAT PARQUET)
    """)

    print(f"Saved to {output_path}")