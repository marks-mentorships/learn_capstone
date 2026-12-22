from conftest import need, tidy


def test_the_star_is_built(mine):
    for table, rows in (("dim_listings", 120), ("dim_users", 1500), ("dim_dates", 91)):
        need(mine.query(f"select count(*) from analytics.{table}") == [(rows,)], f"analytics.{table} must have {rows} rows")
    need(mine.query("select count(*), sum(nights) from analytics.fct_bookings") == mine.query("select count(*), sum(nights) from raw.bookings"),
         "analytics.fct_bookings does not match raw.bookings. Build it again")


def test_your_query(mine):
    expected = mine.query("""select l.city, count(*), sum(b.nights) from raw.bookings b
                             join raw.listings l on cast(l.listing_id as integer) = b.listing_id group by l.city""")
    need(mine.answer() == tidy(expected), "Your query must return four rows: city, number of bookings, number of nights")
