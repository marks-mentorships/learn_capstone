from datetime import timedelta

import pytest
from conftest import BOX, need
from dag_tools import commands, load_dag


@pytest.fixture(scope="module")
def dag():
    return load_dag(BOX / "dags")


def test_schedule(dag):
    table = dag.timetable
    need(type(table).__name__ == "CronDataIntervalTimetable", f"Use CronDataIntervalTimetable. With {dag.schedule!r}, ds is the day the run starts, not the day it should load")
    need(table.serialize() == {"expression": "0 1 * * *", "timezone": "UTC"}, "The schedule must be 0 1 * * * in UTC")
    need(str(dag.start_date)[:10] == "2020-01-01", "start_date must be 2020-01-01")
    need(dag.catchup is False, "Set catchup=False")
    need(dag.max_active_runs == 1, "Set max_active_runs=1")


def test_order(dag):
    ids = {t.task_id: t.downstream_task_ids for t in dag.tasks}
    need(set(ids) == {"ingest", "load", "transform"}, f"Expected the tasks ingest, load and transform. Found {', '.join(ids)}")
    need(ids == {"ingest": {"load"}, "load": {"transform"}, "transform": set()}, "The order must be ingest >> load >> transform")


def test_retries(dag):
    for task in dag.tasks:
        need(task.retries == 2 and task.retry_delay == timedelta(minutes=5), f"{task.task_id} must have 2 retries, 5 minutes apart. Use default_args")


def test_commands(dag):
    for task_id, command, cwd in commands(dag, "2020-01-09"):
        need(command.split() == f"python -m pipeline.steps {task_id} --day 2020-01-09".split(), f"For ds 2020-01-09 the command of {task_id} is: {command}")
        need(str(cwd) == str(BOX.resolve()), f"{task_id} needs cwd=STACK_DIR")
