from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

with DAG(
    dag_id="hospital_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
) as dag:

        # Ingestion tasks
        ingest = BashOperator(
                task_id="ingest",
                bash_command="python /opt/airflow/src/ingestion/ingest.py"
        )

        ingest_cost = BashOperator(
                task_id="ingest_cost",
                bash_command="python /opt/airflow/src/ingestion/ingest_cost.py"
        )

        # Staging tasks
        stg_complications = BashOperator(
                task_id="stg_complications",
                bash_command="python /opt/airflow/src/transformation/staging/stg_complications.py"
        )

        stg_costs = BashOperator(
                task_id="stg_costs",
                bash_command="python /opt/airflow/src/transformation/staging/stg_costs.py"
        )

        stg_hrrp = BashOperator(
                task_id="stg_hrrp",
                bash_command="python /opt/airflow/src/transformation/staging/stg_hrrp.py"
        )

        stg_info = BashOperator(
                task_id="stg_info",
                bash_command="python /opt/airflow/src/transformation/staging/stg_info.py"
        )

        # Mart tasks
        hospital_performance_mart = BashOperator(
                task_id="hospital_performance_mart",
                bash_command="python /opt/airflow/src/transformation/marts/hospital_performance_mart.py"
        )

# Dependencies
[ingest, ingest_cost] >> stg_complications
[ingest, ingest_cost] >> stg_costs
[ingest, ingest_cost] >> stg_hrrp
[ingest, ingest_cost] >> stg_info
[stg_complications, stg_costs, stg_hrrp, stg_info] >> hospital_performance_mart
        