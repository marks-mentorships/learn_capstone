import duckdb
import pytest
from conftest import DB, dbt, need, query, seed_raw


@pytest.fixture(autouse=True)
def warehouse(empty_warehouse):
    seed_raw()
    dbt("run")


def test_cities():
    from dashboard.data import list_cities
    need(list_cities() == ["Da Nang", "Hanoi", "Hoi An", "Saigon"], "list_cities() must return the four cities in alphabetical order")


def test_all_cities():
    from dashboard.data import daily_revenue
    frame = daily_revenue()
    need(list(frame.columns) == ["date_day", "revenue", "paid_bookings"], "The columns must be date_day, revenue, paid_bookings")
    need(len(frame) == 91, f"Expected one row per day, 91. You returned {len(frame)}")
    need(frame["date_day"].is_monotonic_increasing, "Order the rows by day")
    need(round(frame["revenue"].sum(), 2) == 1_200_000 and frame["paid_bookings"].sum() == 4779, "The totals must be 1200000 and 4779")


def test_one_city():
    from dashboard.data import daily_revenue
    want = float(query("select sum(revenue) from analytics.mart_daily_revenue where city = 'Hanoi'")[0][0])
    need(round(daily_revenue("Hanoi")["revenue"].sum(), 2) == want, "daily_revenue('Hanoi') must add up Hanoi only")
    need(daily_revenue("x' or '1'='1")["revenue"].sum() == 0, "The city went into the SQL text. Pass it as a ? parameter")


def test_read_only():
    from dashboard.data import daily_revenue, list_cities
    with duckdb.connect(str(DB), read_only=True):  # a read-write connection in this process would now fail
        try:
            list_cities(), daily_revenue()
        except duckdb.Error:
            pytest.fail("Open the warehouse with connect(read_only=True)")
