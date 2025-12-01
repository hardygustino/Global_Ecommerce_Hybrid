import pandas as pd
from sqlalchemy import create_engine
import pathlib

# ====== KONFIGURASI KONEKSI POSTGRES ======
PG_USER = "airflow"
PG_PASS = "airflow"
PG_HOST = "localhost"
PG_PORT = 5450          # <- inget, ini port mapping docker lu
PG_DB   = "airflow"

engine = create_engine(
    f"postgresql://{PG_USER}:{PG_PASS}@{PG_HOST}:{PG_PORT}/{PG_DB}"
)

# ====== TABEL YANG MAU DIEKSPOR ======
TABLES = [
    "dm_country_daily_metrics",
    "fact_sales",
    "dim_country_enriched",
    "dim_product",
    "dim_customer",
    "dim_date",
    "dim_geo",
]

OUTPUT_DIR = pathlib.Path("parquet")
OUTPUT_DIR.mkdir(exist_ok=True)

for table in TABLES:
    print(f"[INFO] Exporting {table} ...")
    df = pd.read_sql(f"SELECT * FROM {table}", engine)
    out_path = OUTPUT_DIR / f"{table}.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[OK]  {table} -> {out_path}")

print("\n=== SELESAI NJENG, SEMUA PARQUET JADI ===")
