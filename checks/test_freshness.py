from datetime import date

import duckdb
import pytest
from conftest import DB, need
from dashboard.freshness import freshness
from pipeline.run_log import CREATE_TABLE

CASES = {
    "no run yet": ([], ("error", "No successful run yet")),
    "only a failed run": ([(1, "failed")], ("error", "No successful run yet")),
    "the last run succeeded": ([(1, "failed"), (1, "success"), (2, "success")], ("ok", "Data through 2020-01-02")),
    "the last run failed": ([(1, "success"), (2, "failed")], ("warning", "Data through 2020-01-01. The last run, for 2020-01-02, did not finish")),
    "still running": ([(1, "success"), (2, "running")], ("warning", "Data through 2020-01-01. The last run, for 2020-01-02, did not finish")),
    "an old day loaded again, and it failed": ([(3, "success"), (1, "failed")], ("warning", "Data through 2020-01-03. The last run, for 2020-01-01, did not finish")),
    "an old day loaded again": ([(3, "success"), (1, "success")], ("ok", "Data through 2020-01-03")),
}


@pytest.mark.parametrize("case", CASES)
def test_freshness(case):
    runs, want = CASES[case]
    with duckdb.connect(str(DB)) as con:
        con.execute("create schema ops")
        con.execute(CREATE_TABLE)
        for i, (day, status) in enumerate(runs):
            con.execute("insert into ops.pipeline_runs (run_id, run_day, status, started_at) values (?, ?, ?, ?)",
                        [str(i), date(2020, 1, day), status, f"2020-01-10 0{i}:00:00+00"])
    got = freshness()
    need(got == want, f"{case}: expected {want}, got {got}")
