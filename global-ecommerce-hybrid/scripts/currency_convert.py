import requests
import psycopg2


def convert_currency():
    url = "https://api.exchangerate.host/latest?base=USD"

    rate_idr = None

    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        rates = data.get("rates")
        if rates and "IDR" in rates:
            rate_idr = rates["IDR"]
            print("Rate dari API USD -> IDR =", rate_idr)
        else:
            print("API tidak mengembalikan rates/IDR, response:")
            print(data)
    except Exception as e:
        print("Gagal call API FX:", e)

    # fallback kalau API error
    if rate_idr is None:
        rate_idr = 15000  # fallback manual, buat demo/portfolio
        print("PAKAI FALLBACK RATE USD->IDR =", rate_idr)

    conn = psycopg2.connect(
        host="postgres",
        database="airflow",
        user="airflow",
        password="airflow",
    )
    cur = conn.cursor()

    # tambah kolom kalau belum ada
    cur.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'fact_sales' AND column_name = 'sales_idr'
            ) THEN
                ALTER TABLE fact_sales ADD COLUMN sales_idr NUMERIC;
            END IF;

            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'fact_sales' AND column_name = 'profit_idr'
            ) THEN
                ALTER TABLE fact_sales ADD COLUMN profit_idr NUMERIC;
            END IF;
        END $$;
        """
    )

    # update faktanya
    cur.execute(
        """
        UPDATE fact_sales
        SET
            sales_idr = sales * %s,
            profit_idr = profit * %s;
        """,
        (rate_idr, rate_idr),
    )

    conn.commit()
    cur.close()
    conn.close()
    print("Update fact_sales ke IDR selesai dengan rate", rate_idr)


if __name__ == "__main__":
    convert_currency()
