from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "hardy",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="currency_enrichment_dag",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule_interval="@daily",
    catchup=False,
    tags=["currency", "api", "fx"],
):
    convert_fx = BashOperator(
        task_id="convert_usd_to_idr",
        bash_command="python /opt/airflow/scripts/currency_convert.py",
    )
