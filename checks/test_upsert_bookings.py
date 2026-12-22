import duckdb
import pytest
from conftest import need, query
from pipeline.upsert_bookings import upsert_bookings
from pipeline.warehouse import connect

PENDING = {"booking_id": 44, "user_id": 5, "listing_id": 2, "check_in": "2020-01-20", "nights": 2, "amount": "190.00",
           "status": "pending", "created_at": "2020-01-04T10:03:49Z", "paid_at": None, "updated_at": "2020-01-04T10:03:49Z"}
PAID = {**PENDING, "check_in": "2020-01-21", "nights": 3, "amount": "285.00", "status": "paid",
        "paid_at": "2020-01-05T10:03:49Z", "updated_at": "2020-01-05T10:03:49Z"}


def after(*batches):
    with connect() as con:
        for batch in batches:
            try:
                upsert_bookings(con, batch)
            except duckdb.BinderException as error:
                if "current_timestamp" in str(error).lower():
                    pytest.fail("After `do update set`, DuckDB reads current_timestamp as a column name. Write _loaded_at = excluded._loaded_at")
                raise
    return query(f"select {', '.join(PENDING)} from raw.bookings order by booking_id")


def test_new_bookings_are_inserted():
    need(after([PENDING, {**PENDING, "booking_id": 45}]) == [tuple(PENDING.values()), (45, *list(PENDING.values())[1:])], "New bookings must be inserted as they are")


def test_a_newer_version_updates_every_column():
    rows = after([PENDING], [PAID])
    need(len(rows) == 1, "raw.bookings must keep one row per booking")
    old = [c for c, got, want in zip(PAID, rows[0], PAID.values()) if got != want]
    need(not old, f"These columns still have the old value: {', '.join(old)}")


def test_loaded_at_moves_too():
    after([PENDING])
    first = query("select _loaded_at from raw.bookings")
    after([PAID])
    need(query("select _loaded_at from raw.bookings") > first, "_loaded_at must change when the row changes. Set it to excluded._loaded_at")


def test_an_older_version_changes_nothing():
    need(after([PAID], [PENDING]) == [tuple(PAID.values())], "Loading 4 January again set booking 44 back to pending. Update only where the new updated_at is not older")
