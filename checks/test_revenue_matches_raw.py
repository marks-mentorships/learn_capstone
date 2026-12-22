import re
import shutil

import duckdb
import pytest
from conftest import DB, dbt, need, seed_raw

NAME = "assert_revenue_matches_raw"


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    seed_raw()
    dbt("run")
    return shutil.copy2(DB, tmp_path_factory.mktemp("built") / "good.duckdb")


def outcome(built, change=""):
    shutil.copy2(built, DB)
    if change:
        with duckdb.connect(str(DB)) as con:
            con.execute(change)
    return dbt("test", "--select", NAME, ok=False)


def test_passes_when_the_totals_match(built):
    done = outcome(built)
    need("Database Error" not in done.stdout and "Compilation Error" not in done.stdout, "The query does not run. Run dbt test in stack/transform and read the error")
    need(done.returncode == 0, "The totals are equal, but your test fails. It must return no rows when they match")


PROBLEMS = {
    "one booking counted twice in the mart": "update analytics.mart_daily_revenue set revenue = revenue + 190 where date_day = '2020-01-05' and city = 'Hanoi'",
    "an empty mart": "delete from analytics.mart_daily_revenue",
    "a paid booking missing from raw": "delete from raw.bookings where booking_id = 44",
    "an empty raw.bookings": "delete from raw.bookings",
}


@pytest.mark.parametrize("problem", PROBLEMS)
def test_fails_when_they_do_not(built, problem):
    done = outcome(built, PROBLEMS[problem])
    need(re.search(r"FAIL \d", done.stdout), f"Your test did not fail for {problem}")
