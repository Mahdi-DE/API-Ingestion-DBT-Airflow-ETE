SELECT
    base_currency,
    des_currency,
    EXTRACT(YEAR FROM exchange_date)::int AS year,
    AVG(exchange_rate) AS avg_exchange_rate
FROM {{ ref('gold_fx_rates') }}
GROUP BY
    base_currency,
    des_currency,
    EXTRACT(YEAR FROM exchange_date)