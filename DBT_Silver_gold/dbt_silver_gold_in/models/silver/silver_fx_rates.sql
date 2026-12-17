{{ config(
    materialized='incremental',
    incremental_strategy='delete+insert',
    unique_key=['currency', 'currency_denom', 'exchange_date']
) }}

WITH source_data AS (
    SELECT
        id,
        UPPER(TRIM(currency)) AS currency,
        UPPER(TRIM(currency_denom)) AS currency_denom,
        CAST(time_period AS DATE) AS exchange_date,
        CAST(obs_value AS NUMERIC) AS exchange_rate,
        ingested_at
    FROM {{ source('bronze', 'ecb_fx_structured') }}
    {% if is_incremental() %}
    WHERE ingested_at >= (
        SELECT COALESCE(MAX(ingested_at), '1900-01-01')
        FROM {{ this }}
    )
    {% endif %}
)

SELECT id, currency, currency_denom, exchange_date, exchange_rate, ingested_at
FROM source_data
