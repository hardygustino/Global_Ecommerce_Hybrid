import requests
import psycopg2


def enrich_countries():
    url = "https://restcountries.com/v3.1/all"

    data = None
    try:
        resp = requests.get(url, timeout=20)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        print("Gagal fetch API RestCountries:", e)
        return

    if not isinstance(data, list):
        print("Response API bukan list, ini response:", data)
        return

    conn = psycopg2.connect(
        host="postgres",
        database="airflow",
        user="airflow",
        password="airflow",
    )
    cur = conn.cursor()

    # buat table kalau belum ada
    cur.execute("""
        CREATE TABLE IF NOT EXISTS dim_country_enriched (
            country TEXT,
            population BIGINT,
            region TEXT,
            currency_code TEXT
        );
    """)

    # clear dulu
    cur.execute("DELETE FROM dim_country_enriched;")

    for c in data:
        country = c.get("name", {}).get("common")
        population = c.get("population")
        region = c.get("region")

        currencies = c.get("currencies", {})
        currency_code = None
        if isinstance(currencies, dict) and len(currencies) > 0:
            currency_code = list(currencies.keys())[0]  # ambil kunci pertama

        if country and region:
            cur.execute("""
                INSERT INTO dim_country_enriched (country, population, region, currency_code)
                VALUES (%s, %s, %s, %s)
            """, (country, population, region, currency_code))

    conn.commit()
    cur.close()
    conn.close()
    print("Enrichment dim_country_enriched selesai.")
    

if __name__ == "__main__":
    enrich_countries()
