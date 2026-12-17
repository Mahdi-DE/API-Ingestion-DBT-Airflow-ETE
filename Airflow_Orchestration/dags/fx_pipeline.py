import pendulum
from datetime import timedelta
from airflow.sdk import DAG, Param
from airflow.timetables.interval import CronDataIntervalTimetable
from airflow.providers.standard.operators.bash import BashOperator

with DAG(
    dag_id="fx_pipeline",

    schedule=None,
    catchup=False,
    max_active_runs=1,

    params={
        "start_date": Param(
            "2026-11-02",
            type="string",
            format="date"
        ),
        "end_date": Param(
            "2026-11-09",
            type="string",
            format="date"
        ),
    },

) as dag:

    ingestion = BashOperator(
        task_id="python_ingestion",
        cwd="/opt/projects/ingestion",
        bash_command=(
            "/home/airflow/fx-venv/bin/python ingestion.py "
            '--start_date "$START_DATE" '
            '--end_date "$END_DATE"'
        ),
        env={
            "START_DATE": "{{ params.start_date }}",
            "END_DATE": "{{ params.end_date }}"
        },
        append_env=True
    )

    transformation = BashOperator(
        task_id="dbt_transformation",
        cwd="/opt/projects/dbt/dbt_silver_gold_in",
        bash_command=(
            "/home/airflow/fx-venv/bin/dbt build "
            "--profiles-dir /opt/projects/dbt/dbt_silver_gold_in "
            "--target prod"
        )
    )

    ingestion >> transformation











