{{ config(
    materialized='incremental',
    incremental_strategy='delete+insert',
    unique_key=['base_currency', 'des_currency', 'exchange_date']
) }}

WITH silver_data AS (

    SELECT
        currency,
        exchange_date,
        exchange_rate,
        ingested_at
    FROM {{ ref('silver_fx_rates') }}
    WHERE currency_denom = 'EUR'

    {% if is_incremental() %}

    AND exchange_date IN (
        SELECT exchange_date
        FROM {{ ref('silver_fx_rates') }}
        WHERE ingested_at >= (
            SELECT COALESCE(MAX(ingested_at), '1900-01-01')
            FROM {{ this }}
        )
    )

    {% endif %}

),
rates AS (

    SELECT *
    FROM silver_data

    UNION ALL

    SELECT
        'EUR',
        exchange_date,
        1::NUMERIC,
        MAX(ingested_at)
    FROM silver_data
    GROUP BY exchange_date

)

SELECT
    a.currency AS base_currency,
    b.currency AS des_currency,
    a.exchange_date,
    b.exchange_rate / a.exchange_rate AS exchange_rate,
    GREATEST(a.ingested_at, b.ingested_at) AS ingested_at

FROM rates a
JOIN rates b
    ON a.exchange_date = b.exchange_date
    AND a.currency <> b.currency


















