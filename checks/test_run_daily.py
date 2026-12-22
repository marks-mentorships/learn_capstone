import subprocess
from datetime import date

import pipeline.run_daily as module
from conftest import DB, must_raise, need, query, run


def test_the_whole_day_runs():
    done = run("-m", "pipeline.run_daily", "--day", "2020-01-08")
    need(done.returncode == 0, "The run failed: " + " ".join((done.stderr.strip() or done.stdout.strip()).split())[-250:])
    need(query("select run_day, status from ops.pipeline_runs") == [(date(2020, 1, 8), "success")], "The run is not in ops.pipeline_runs as success")
    need(query("select count(*) from analytics.fct_bookings") == query("select count(*) from raw.bookings"), "The models were not built after the bookings arrived")


def test_stops_at_the_first_failure(monkeypatch):
    ran = []

    def fake(step, day):
        ran.append((step, day))
        if step == "load":
            raise subprocess.CalledProcessError(1, step)

    monkeypatch.setattr(module, "run_step", fake)
    with must_raise(subprocess.CalledProcessError, "A step failed, but run_daily() raised no error. Do not catch it there"):
        module.run_daily(date(2020, 1, 8))
    need(ran == [("ingest", "2020-01-08"), ("load", "2020-01-08")], f"load failed, so transform must not run. These steps ran: {ran}")
    need(query("select status from ops.pipeline_runs") == [("failed",)], "The failed run must be in ops.pipeline_runs as failed")


def test_a_failed_run_has_a_failing_exit_code():
    done = run("-m", "pipeline.run_daily", "--day", "2020-01-08", env={"HOMESTAY_API": "http://127.0.0.1:9"})
    need(done.returncode != 0, "The API was down, but the program ended with exit code 0. The scheduler would think it worked")
    need(DB.exists() and query("select status from ops.pipeline_runs") == [("failed",)], "The failed run must be in ops.pipeline_runs as failed")
