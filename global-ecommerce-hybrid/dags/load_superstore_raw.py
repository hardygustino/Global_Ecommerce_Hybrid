from datetime import datetime
from airflow import DAG
from airflow.operators.python import PythonOperator
import psycopg2

CSV_PATH = "/opt/airflow/data/superstore.csv"


def load_superstore_raw():
    conn = psycopg2.connect(
        host="postgres",
        database="airflow",
        user="airflow",
        password="airflow",
    )
    cur = conn.cursor()

    # Buat tabel RAW kalau belum ada
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS raw_superstore (
            category TEXT,
            city TEXT,
            country TEXT,
            customer_id TEXT,
            customer_name TEXT,
            discount NUMERIC,
            market TEXT,
            record_number TEXT,
            order_date TIMESTAMP,
            order_id TEXT,
            order_priority TEXT,
            product_id TEXT,
            product_name TEXT,
            profit NUMERIC,
            quantity INT,
            region TEXT,
            row_id INT,
            sales NUMERIC,
            segment TEXT,
            ship_date TIMESTAMP,
            ship_mode TEXT,
            shipping_cost NUMERIC,
            state TEXT,
            sub_category TEXT,
            year INT,
            market2 TEXT,
            weeknum INT
        );
        """
    )

    # Kosongkan dulu biar nggak double
    cur.execute("TRUNCATE TABLE raw_superstore;")

    with open(CSV_PATH, "r", encoding="utf-8") as f:
        cur.copy_expert(
            """
            COPY raw_superstore
            FROM STDIN WITH CSV HEADER DELIMITER ',' NULL ''
            """,
            f,
        )

    conn.commit()
    cur.close()
    conn.close()


default_args = {"owner": "hardy"}

with DAG(
    dag_id="load_superstore_raw",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule_interval="@once",
    catchup=False,
    tags=["raw", "superstore"],
):
    load_task = PythonOperator(
        task_id="load_superstore_to_raw",
        python_callable=load_superstore_raw,
    )
