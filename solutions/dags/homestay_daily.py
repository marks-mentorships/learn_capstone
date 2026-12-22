from datetime import timedelta
from pathlib import Path

import pendulum
from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG
from airflow.timetables.interval import CronDataIntervalTimetable

STACK_DIR = str(Path(__file__).resolve().parent.parent)

with DAG(
    dag_id="homestay_daily",
    schedule=CronDataIntervalTimetable("0 1 * * *", timezone="UTC"),
    start_date=pendulum.datetime(2020, 1, 1, tz="UTC"),
    end_date=pendulum.datetime(2020, 4, 1, tz="UTC"),  # given: the data ends on 2020-03-31
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
) as dag:
    ingest, load, transform = [
        BashOperator(
            task_id=step,
            bash_command=f"python -m pipeline.steps {step} --day {{{{ ds }}}}",
            cwd=STACK_DIR,
        )
        for step in ("ingest", "load", "transform")
    ]
    ingest >> load >> transform
