import argparse
import logging
import os
from io import BytesIO
import polars as pl
import psycopg
import requests
from dotenv import load_dotenv

load_dotenv()

log = logging.getLogger(__name__)

URL = (
    "https://data-api.ecb.europa.eu/service/data/"
    "EXR/D.NOK+SEK+PLN+RON+DKK+CZK.EUR.SP00.A")

DATABASES = [
    os.environ["DB_NAME_DEV"],
    os.environ["DB_NAME_PROD"],
]


def fetch(start_date, end_date):
    response = requests.get(
        URL,
        params={
            "startPeriod": start_date,
            "endPeriod": end_date,
            "format": "csvdata",
        },
        timeout=(10, 60),
    )

    response.raise_for_status()
    return response.content


def store_structured(df, dbname):
    with psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5433"),
        dbname=dbname,
        user=os.getenv("DB_USER", "postgres"),
        password=os.environ["DB_PASSWORD"],
        connect_timeout=10,
    ) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE SCHEMA IF NOT EXISTS bronze
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS
                    bronze.ecb_fx_structured (
                    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    currency TEXT NOT NULL,
                    currency_denom TEXT NOT NULL,
                    time_period DATE NOT NULL,
                    obs_value NUMERIC,
                    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
)
            """)
            cur.executemany("""
                INSERT INTO bronze.ecb_fx_structured (
                    currency,
                    currency_denom,
                    time_period,
                    obs_value)
                VALUES (%s, %s, %s::date, %s::numeric) """, df.iter_rows())

            inserted = cur.rowcount

    log.info("Database=%s | Bronze committed | rows=%s",dbname,inserted)


if __name__ == "__main__":
    
    logging.basicConfig(level=logging.INFO)

    parser = argparse.ArgumentParser()
    parser.add_argument("--start_date", required=True)
    parser.add_argument("--end_date", required=True)
    args = parser.parse_args()

    payload = fetch(args.start_date, args.end_date)

    df = pl.read_csv(BytesIO(payload),infer_schema=False
    ).select([
        "CURRENCY",
        "CURRENCY_DENOM",
        "TIME_PERIOD",
        "OBS_VALUE",
    ])

    for dbname in DATABASES:
        store_structured(df, dbname)
