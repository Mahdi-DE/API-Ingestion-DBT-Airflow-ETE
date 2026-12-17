FROM apache/airflow:3.1.6

USER airflow

RUN python -m venv /home/airflow/fx-venv

RUN /home/airflow/fx-venv/bin/pip install --no-cache-dir \
    requests \
    polars \
    "psycopg[binary]" \
    python-dotenv \
    dbt-postgres