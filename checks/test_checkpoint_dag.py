import os
import shutil
import subprocess
import sys
from pathlib import Path

from conftest import IGNORE, STACK, TMP, need, query
from dag_tools import commands, load_dag

ANSWERS = {
    "data_interval_start": "2020-01-10T01:00", "ds": "2020-01-10",
}


def test_your_dag_runs_your_pipeline():
    own = TMP / "own"
    shutil.copytree(STACK, own, ignore=IGNORE)  # the learner's files, not the reference ones
    env = {**os.environ, "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}"}
    for task, command, cwd in commands(load_dag(own / "dags"), "2020-01-09"):
        done = subprocess.run(["bash", "-c", command], cwd=cwd, env=env, capture_output=True, text=True, check=False)
        need(done.returncode == 0, f"The task {task} failed: " + " ".join((done.stderr.strip() or done.stdout.strip()).split())[-250:])
    need(query("select count(*) from raw.bookings") == query("select count(*) from analytics.fct_bookings") == [(26,)], "After the three tasks for 2020-01-09, raw.bookings and fct_bookings must both have 26 bookings")
    need(query("select status from ops.pipeline_runs where run_day = '2020-01-09'") == [("success",)], "The run is not in ops.pipeline_runs as success. Look at your run_log.py")


def test_which_day_a_run_loads(answers):
    given = answers.get("run_starts_at_2020_01_11_0100") or {}
    for key, want in ANSWERS.items():
        value = given.get(key)
        need(value is not None, f"{key} is still empty")
        text = str(value).replace(" ", "T")[:16]  # with or without the T and the seconds
        need(text == want, f"{key} is not {text}. The run covers the 24 hours before it starts")


def test_what_happens_when_load_fails(answers):
    tasks = answers.get("tasks_that_run_if_load_fails_every_try")
    need(tasks is not None, "tasks_that_run_if_load_fails_every_try is still empty")
    need(isinstance(tasks, list) and sorted(map(str, tasks)) == ["ingest", "load"], "Follow the arrows: which tasks start, and which one waits for load to succeed?")
    need(answers.get("load_attempts") == 3, "load_attempts counts the first try and the retries")
