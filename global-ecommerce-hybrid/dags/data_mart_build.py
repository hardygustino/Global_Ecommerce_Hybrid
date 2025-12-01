from datetime import datetime

from airflow import DAG
from airflow.providers.postgres.operators.postgres import PostgresOperator

default_args = {
    "owner": "hardy",
}

with DAG(
    dag_id="data_mart_build",
    start_date=datetime(2025, 1, 1),
    schedule_interval="@daily",   # bisa diubah jadi None/manual kalau mau
    catchup=False,
    default_args=default_args,
    tags=["datamart", "ecommerce"],
    template_searchpath=["/opt/airflow/sql"],  # <<< INI PENTING
) as dag:

    build_dm_country_daily_metrics = PostgresOperator(
        task_id="build_dm_country_daily_metrics",
        postgres_conn_id="pg_airflow",  # ID koneksi Postgres (dibuat di UI Airflow)
        sql="build_dm_country_daily_metrics.sql",  # <<< TANPA 'sql/' DI DEPAN
    )
