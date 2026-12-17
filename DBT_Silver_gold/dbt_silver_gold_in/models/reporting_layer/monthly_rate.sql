SELECT
    base_currency,
    des_currency,
    DATE_TRUNC('month', exchange_date)::date AS month,
    AVG(exchange_rate) AS avg_exchange_rate
FROM {{ ref('gold_fx_rates') }}
GROUP BY
    base_currency,
    des_currency,
    DATE_TRUNC('month', exchange_date)