from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "hardy",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="geo_enrichment_dag",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule_interval="@daily",
    catchup=False,
    tags=["geo", "api", "restcountries"],
):
    enrich_geo = BashOperator(
        task_id="enrich_countries_from_api",
        bash_command="python /opt/airflow/scripts/enrich_countries.py",
    )
