from conftest import need, tidy


def test_the_staging_layer_is_built(mine):
    need(mine.query("select count(*) from analytics.stg_listings") == [(120,)], "analytics.stg_listings must have 120 rows")
    need(mine.query("select count(*) from analytics.stg_cities") == [(4,)], "analytics.stg_cities must have 4 rows")
    need(mine.query("select count(*) from analytics.stg_users") == [(1500,)], "analytics.stg_users must have 1500 rows")
    need(mine.query("select count(*) from analytics.stg_bookings") == mine.query("select count(*) from raw.bookings"), "analytics.stg_bookings and raw.bookings must have the same number of rows")


def test_your_query(mine):
    expected = mine.query("select l.city, c.commission_pct, count(*) from analytics.stg_listings l join analytics.stg_cities c using (city) group by all")
    need(len(expected) == 4 and mine.answer() == tidy(expected), "Your query must return four rows: city, commission_pct, number of listings")
