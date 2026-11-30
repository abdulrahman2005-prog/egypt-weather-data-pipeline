
import pendulum

from airflow import DAG
from airflow.operators.bash import BashOperator


egypt_timezone = pendulum.timezone("Africa/Cairo")


with DAG(
    dag_id="egypt_weather_pipeline",
    start_date=pendulum.datetime(
        2025, 1, 1, tz=egypt_timezone
    ),
    schedule="0 6 * * *",
    catchup=False,
    tags=["weather", "data-engineering"],
) as dag:

    extract_weather = BashOperator(
        task_id="extract_weather",
        bash_command="python /usr/local/airflow/include/extraction/extract_weather.py",
    )

    load_to_snowflake = BashOperator(
        task_id="load_to_snowflake",
        bash_command="python /usr/local/airflow/include/load_to_snowflake.py",
    )

    run_dbt = BashOperator(
        task_id="run_dbt",
        bash_command="cd /usr/local/airflow/include/weather_analytics && dbt build --profiles-dir .",
    )

    extract_weather >> load_to_snowflake >> run_dbt
