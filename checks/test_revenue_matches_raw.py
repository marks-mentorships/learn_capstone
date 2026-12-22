import duckdb
import pytest
from conftest import DB, dbt, need, seed_raw

NAME = "assert_revenue_matches_raw"


def outcome(change=""):
    seed_raw()
    dbt("run")
    if change:
        with duckdb.connect(str(DB)) as con:
            con.execute(change)
    return dbt("test", "--select", NAME, ok=False)


def test_passes_when_the_totals_match():
    done = outcome()
    need("Database Error" not in done.stdout and "Compilation Error" not in done.stdout, "The query does not run. Run dbt test in stack/transform and read the error")
    need(done.returncode == 0, "The totals are equal, but your test fails. It must return no rows when they match")


@pytest.mark.parametrize("problem, change", {
    "one booking counted twice in the mart": "update analytics.mart_daily_revenue set revenue = revenue + 190 where date_day = '2020-01-05' and city = 'Hanoi'",
    "an empty mart": "delete from analytics.mart_daily_revenue",
    "a paid booking missing from raw": "delete from raw.bookings where booking_id = 44",
}.items())
def test_fails_when_they_do_not(problem, change):
    done = outcome(change)
    need("FAIL 1" in done.stdout, f"Your test did not fail for {problem}")
