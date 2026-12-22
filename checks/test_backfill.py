from datetime import date

import pipeline.backfill as module
import pytest
from conftest import must_raise, need, query


@pytest.fixture
def steps(monkeypatch):
    ran = []
    monkeypatch.setattr(module, "run_step", lambda step, day: ran.append((step, day)))
    return ran


def test_every_day_in_order(steps, monkeypatch):
    days, real = [], module.ingest_day
    monkeypatch.setattr(module, "ingest_day", lambda day, *a: days.append(day) or real(day, *a))
    count = module.backfill(date(2020, 1, 30), date(2020, 2, 2))
    need(days == [date(2020, 1, 30), date(2020, 1, 31), date(2020, 2, 1), date(2020, 2, 2)], f"30 January to 2 February is four days, oldest first. You ingested {[str(d) for d in days]}")
    need(count == 4, f"backfill must return the number of days, 4. It returned {count}")
    need(query("select count(distinct run_day) from ops.pipeline_runs where status = 'success'") == [(4,)], "Each day needs its own successful row in ops.pipeline_runs")


def test_models_are_built_once(steps):
    module.backfill(date(2020, 1, 1), date(2020, 1, 3))
    need(steps == [("load", "2020-01-03"), ("transform", "2020-01-03")], f"After the last day, run load and transform once. You ran {steps}")


def test_a_bad_day_stops_it(steps, monkeypatch):
    def fake(day, *a):
        if day.day == 2:
            raise RuntimeError("the API is down")
        return 1

    monkeypatch.setattr(module, "ingest_day", fake)
    with must_raise(RuntimeError, "2 January failed, but backfill() raised no error. Do not catch it"):
        module.backfill(date(2020, 1, 1), date(2020, 1, 3))
    need(query("select run_day, status from ops.pipeline_runs order by 1") == [(date(2020, 1, 1), "success"), (date(2020, 1, 2), "failed")], "2 January failed, so 3 January must not run")
    need(steps == [], "Do not build the models after a failed day")


def test_dates_the_wrong_way_round(steps):
    with must_raise(ValueError, "backfill() from 3 January to 1 January must raise ValueError"):
        module.backfill(date(2020, 1, 3), date(2020, 1, 1))
