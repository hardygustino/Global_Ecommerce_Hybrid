DROP TABLE IF EXISTS dm_country_daily_metrics;

CREATE TABLE dm_country_daily_metrics AS
WITH geo_country AS (
    SELECT
        country,
        MAX(region) AS region,
        MAX(market) AS market
    FROM dim_geo
    GROUP BY country
),
country_enriched AS (
    SELECT
        country,
        MAX(population)    AS population,
        MAX(currency_code) AS currency_code
    FROM dim_country_enriched
    GROUP BY country
)
SELECT
    dd.date        AS order_date,
    dd.year        AS year,
    dd.month       AS month,
    dd.weeknum     AS weeknum,

    fs.country,
    gc.region,
    gc.market,
    ce.population,
    ce.currency_code,

    SUM(fs.sales)       AS total_sales_usd,
    SUM(fs.sales_idr)   AS total_sales_idr,
    SUM(fs.profit)      AS total_profit_usd,
    SUM(fs.profit_idr)  AS total_profit_idr,
    SUM(fs.quantity)    AS total_quantity,
    COUNT(*)            AS total_lines,
    AVG(fs.ship_days)   AS avg_ship_days,

    CASE 
        WHEN ce.population IS NOT NULL AND ce.population > 0
        THEN SUM(fs.sales) / ce.population::numeric
        ELSE NULL
    END                 AS sales_per_capita_usd

FROM fact_sales fs
JOIN dim_date dd
    ON fs.order_date_key = dd.date_key
LEFT JOIN geo_country gc
    ON fs.country = gc.country
LEFT JOIN country_enriched ce
    ON fs.country = ce.country
GROUP BY
    dd.date, dd.year, dd.month, dd.weeknum,
    fs.country, gc.region, gc.market,
    ce.population, ce.currency_code;
