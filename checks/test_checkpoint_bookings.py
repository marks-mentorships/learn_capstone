from conftest import need, seed_raw, query, tidy

WEEK = "select booking_id from raw.bookings where created_at < '2020-01-08'"


def test_the_first_week_is_loaded(mine):
    seed_raw()
    missing = len(set(query(WEEK)) - set(mine.query(WEEK)))
    need(missing == 0, f"{missing} bookings created from 1 to 7 January are missing from raw.bookings. Load all seven days")


def test_one_row_per_booking(mine):
    need(mine.query("select count(*) - count(distinct booking_id) from raw.bookings") == [(0,)], "Some bookings are in raw.bookings twice")
    need(mine.query("select status from raw.bookings where booking_id = 44") != [("pending",)], "Booking 44 was paid on 5 January. Load the days in order")


def test_your_query(mine):
    expected = mine.query("select substr(created_at, 1, 10), count(*) from raw.bookings where created_at < '2020-01-08' group by 1")
    need(mine.answer() == tidy(expected), "Your query must return seven rows: the day as YYYY-MM-DD, then the number of bookings created on it")
