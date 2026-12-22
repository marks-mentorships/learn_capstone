"""Exercise: The daily DAG

The DAG adds no logic of its own. It runs the same three commands as run_daily.py, one per task,
and Airflow adds the schedule, the retries and the history.

Your task: finish the DAG homestay_daily.
1. schedule: every day at 01:00 UTC, as CronDataIntervalTimetable("0 1 * * *", timezone="UTC").
   Each run then covers the day before it starts, and {{ ds }} is that day.
2. start_date: pendulum.datetime(2020, 1, 1, tz="UTC"). catchup=False. max_active_runs=1, because
   DuckDB lets one program write at a time.
3. default_args: 2 retries, 5 minutes apart ("retries" and "retry_delay").
4. three BashOperator tasks, ingest, load and transform, in that order. Each has cwd=STACK_DIR and
   the command   python -m pipeline.steps <task name> --day {{ ds }}

Try it, from the stack folder:   uv run python dags/homestay_daily.py
A traceback means the file has a mistake. A warning about the locale does no harm.
You should see:   no output, or only that warning.
"""

from datetime import timedelta
from pathlib import Path

import pendulum
from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG
from airflow.timetables.interval import CronDataIntervalTimetable

STACK_DIR = str(Path(__file__).resolve().parent.parent)

with DAG(
    dag_id="homestay_daily",
    schedule="@daily",  # TODO
    start_date=pendulum.datetime(2020, 1, 1, tz="UTC"),
    end_date=pendulum.datetime(2020, 4, 1, tz="UTC"),  # given: the data ends on 2020-03-31
    # TODO: catchup, max_active_runs, default_args
) as dag:
    ingest = BashOperator(
        task_id="ingest",
        bash_command="python -m pipeline.steps ingest --day 2020-01-01",  # TODO: the run's own day
        cwd=STACK_DIR,
    )
    # TODO: load and transform, and the order
