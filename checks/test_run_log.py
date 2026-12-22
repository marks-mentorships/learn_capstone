from datetime import date

from conftest import must_raise, need, query
from pipeline.run_log import record_run

DAY = date(2020, 1, 8)
ROWS = "select run_day, status, error, finished_at is not null from ops.pipeline_runs"


def test_a_good_run_is_success():
    with record_run(DAY):
        pass
    need(query("select count(*) from information_schema.tables where table_name = 'pipeline_runs'") == [(1,)], "The table ops.pipeline_runs does not exist after a run")
    need(query(ROWS) == [(DAY, "success", None, True)], "After a good run there must be one row for the day, with status success and finished_at filled")


def test_a_failed_run_is_failed():
    with must_raise(RuntimeError, "The work failed, but record_run() hid the error. Raise it again"):
        with record_run(DAY):
            raise RuntimeError("the API is down")
    need(query(ROWS) == [(DAY, "failed", "the API is down", True)], "After an error there must be one row with status failed and the error text")


def test_the_row_exists_while_it_runs():
    with record_run(DAY):
        inside = query(ROWS)
    need(inside == [(DAY, "running", None, False)], "During the run there must be a row with status running")


def test_every_run_gets_its_own_row():
    for _ in range(2):
        with record_run(DAY):
            pass
    need(query("select count(*) from ops.pipeline_runs") == [(2,)], "Running a day twice must leave two rows")
