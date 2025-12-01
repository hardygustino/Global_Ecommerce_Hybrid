# Global E-Commerce Hybrid ELT Pipeline  
Pipeline otomatis berbasis **Apache Airflow**, **PostgreSQL**, dan **API eksternal** untuk memproses data e-commerce global, melakukan enrichment negara & mata uang, serta membangun data mart harian dalam bentuk CSV dan Parquet.

Dokumen ini merupakan kombinasi **README + Handover Document**, disusun untuk publikasi GitHub, dokumentasi internal tim, dan onboarding anggota baru.

---

# 1. Struktur Folder (Real Project)

GLOBAL-ECOMMERCE-HYBRID/
│
├── airflow/
├── config/
│
├── dags/
│ ├── currency_enrichment_dag.py
│ ├── data_mart_build.py
│ ├── geo_enrichment_dag.py
│ └── load_superstore_raw.py
│
├── data/
│ └── superstore.csv
│
├── export_parquet/
│ ├── dim_country_enriched.parquet
│ ├── dim_customer.parquet
│ ├── dim_date.parquet
│ ├── dim_geo.parquet
│ ├── dim_product.parquet
│ ├── dm_country_daily_metrics.parquet
│ └── fact_sales.parquet
│
├── logs/
│ ├── dag_id=currency_enrichment_dag/
│ ├── dag_id=data_mart_build/
│ ├── dag_id=geo_enrichment_dag/
│ └── dag_id=load_superstore_raw/
│
├── scripts/
│ ├── currency_convert.py
│ ├── enrich_countries.py
│ └── pg_to_parquet.py
│
├── sql/
│ └── build_dm_country_daily_metrics.sql
│
├── docker-compose.yaml
└── README.md

markdown
Copy code

---

# 2. Ringkasan Proyek

Pipeline ini mengimplementasikan:

- **Extract**: membaca file `superstore.csv`
- **Load**: memasukkan data ke PostgreSQL (staging → dimensi → fakta)
- **Transform**: membuat dimensi tanggal, geo, customer, produk
- **API Enrichment**:
  - REST Countries → region, market, currency, population
  - ExchangeRate API → conversion rate USD ke IDR
- **Build Data Mart**: `dm_country_daily_metrics`
- **Export**: convert seluruh tabel utama ke **Parquet** (via script Python)
- **Automasi**: seluruh proses dijalankan via Airflow DAG

---

# 3. Arsitektur

CSV → Airflow → PostgreSQL (staging) → Dimensi & Fakta
→ REST Countries API
→ Exchange Rate API
→ Data Mart (dm_country_daily_metrics)
→ Export Parquet (export_parquet/)

yaml
Copy code

---

# 4. Tabel yang Digunakan

## 4.1 Staging Tables
| Tabel | Keterangan |
|------|------------|
| stg_orders | data raw transaksi |
| stg_customers | data raw customer |
| stg_products | data raw produk |

## 4.2 Dimensional Tables
| Tabel | Keterangan |
|-------|-----------|
| dim_date | kalender lengkap |
| dim_geo | negara → region, market |
| dim_country_enriched | hasil enrichment API |
| dim_customer | customer dimension |
| dim_product | product dimension |

## 4.3 Fact Table
| Tabel | Keterangan |
|-------|------------|
| fact_sales | fakta penjualan lengkap inkl. ship_days, profit_idr, sales_idr |

## 4.4 Data Mart (Final)
| Tabel | Keterangan |
|-------|------------|
| dm_country_daily_metrics | metrik harian per negara |

---

# 5. DAG Pipeline

| DAG | Fungsi |
|------|--------|
| load_superstore_raw.py | Load CSV → staging tables |
| geo_enrichment_dag.py | Enrichment API negara |
| currency_enrichment_dag.py | Convert USD → IDR |
| data_mart_build.py | Bangun data mart final |

---

# 6. Menjalankan Pipeline

## 6.1 Start Airflow
```bash
docker compose down
docker compose up -d
6.2 Masuk ke container Webserver
bash
Copy code
docker exec -it global-ecommerce-hybrid-airflow-webserver-1 bash
6.3 Cek daftar DAG
bash
Copy code
airflow dags list
6.4 Trigger DAG manual
bash
Copy code
airflow dags trigger load_superstore_raw
airflow dags trigger geo_enrichment_dag
airflow dags trigger currency_enrichment_dag
airflow dags trigger data_mart_build

 7. Validasi Data Mart
Pastikan row count:

sql
Copy code
SELECT COUNT(*) FROM fact_sales;               -- 51,290
SELECT COUNT(*) FROM dim_date;                 -- 1,468
SELECT COUNT(*) FROM dim_country_enriched;     -- 145
SELECT COUNT(*) FROM dim_geo;                  -- 3,819
SELECT COUNT(*) FROM dm_country_daily_metrics; -- ±17,315
Contoh preview data mart:

sql
Copy code
SELECT country, order_date, total_sales_usd, total_sales_idr, avg_ship_days
FROM dm_country_daily_metrics
ORDER BY order_date, country
LIMIT 10;

 8. Export Parquet (Untuk Tim Analyst)
Lokasi parquet final:
bash
Copy code
/export_parquet/
Script export:
pg_to_parquet.py

Menjalankan:

bash
Copy code
python scripts/pg_to_parquet.py
Tabel yang diexport:
dim_date
dim_geo
dim_country_enriched
dim_customer
dim_product
fact_sales
dm_country_daily_metrics

📑 9. Handover Notes
Semua DAG telah berjalan stabil tanpa dependency conflict.
Data mart menghasilkan 17k+ baris sesuai total kombinasi negara × tanggal.
API eksternal sudah diberi fallback handling.
Struktur folder sudah disesuaikan untuk penggunaan di Google Colab / Looker Studio via file Parquet.
Tabel Parquet dapat dibagikan langsung ke tim kedua / ketiga.

👤 10. Developer
Hardy Gustino
Global E-Commerce Hybrid ELT Pipeline
Apache Airflow • PostgreSQL • Python • API Integration • Data Engineering Project