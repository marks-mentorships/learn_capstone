from datetime import datetime

from conftest import dbt, need, query, seed_raw

WANT = {"booking_id": "INTEGER", "user_id": "INTEGER", "listing_id": "INTEGER", "check_in": "DATE", "nights": "INTEGER",
        "amount": "DECIMAL(12,2)", "status": "VARCHAR", "created_at": "TIMESTAMP", "paid_at": "TIMESTAMP", "updated_at": "TIMESTAMP"}


def test_columns_and_types():
    seed_raw()
    dbt("build", "--select", "stg_bookings")
    found = dict(query("select column_name, data_type from information_schema.columns where table_name = 'stg_bookings'"))
    wrong = [f"{c} is {found.get(c, 'missing')}, not {t}" for c, t in WANT.items() if found.get(c) != t]
    need(not wrong, "; ".join(wrong))
    need(set(found) == set(WANT), f"Extra columns: {', '.join(set(found) - set(WANT))}")


def test_rows_and_values():
    seed_raw()
    dbt("build", "--select", "stg_bookings")
    need(query("select count(*), count(paid_at) from analytics.stg_bookings") == [(6059, 5056)], "stg_bookings must keep every booking, and an empty paid_at must stay empty")
    need(query("select created_at from analytics.stg_bookings where booking_id = 44") == [(datetime(2020, 1, 4, 10, 3, 49),)], "Booking 44 was created at 2020-01-04 10:03:49 UTC")
