from datetime import date
from decimal import Decimal

from conftest import dbt, need, query, seed_raw


def test_one_row_per_booking():
    seed_raw()
    dbt("run", "--select", "+fct_bookings")
    need(query("select count(*), count(distinct booking_id) from analytics.fct_bookings") == [(6059, 6059)], "fct_bookings must have one row per booking, 6059 rows")


def test_dates():
    seed_raw()
    dbt("run", "--select", "+fct_bookings")
    columns = dict(query("select column_name, data_type from information_schema.columns where table_name = 'fct_bookings'"))
    missing = {"booking_id", "user_id", "listing_id", "created_date", "paid_date", "status", "nights", "amount", "revenue"} - set(columns)
    need(not missing, f"Missing columns: {', '.join(sorted(missing))}")
    need(columns.get("created_date") == columns.get("paid_date") == "DATE", "created_date and paid_date must be dates")
    need(query("select created_date, paid_date from analytics.fct_bookings where booking_id = 44") == [(date(2020, 1, 4), date(2020, 1, 5))], "Booking 44 was created on 4 January and paid on 5 January")


def test_revenue_counts_paid_only():
    seed_raw()
    dbt("run", "--select", "+fct_bookings")
    need(query("select count(*) from analytics.fct_bookings where revenue is null") == [(0,)], "revenue must be 0, not empty, when a booking is not paid")
    found = dict(query("select status, sum(revenue) from analytics.fct_bookings group by status"))
    need(found == {"paid": Decimal("1200000.00"), "pending": 0, "cancelled": 0, "refunded": 0}, f"Revenue per status: {({k: str(v) for k, v in found.items()})}. Only paid bookings may count")
