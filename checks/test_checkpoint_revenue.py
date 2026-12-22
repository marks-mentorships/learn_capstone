from conftest import need, tidy


def test_the_mart_matches_your_raw_data(mine):
    paid = "coalesce(sum(cast(amount as decimal(12, 2))) filter (where status = 'paid'), 0)"
    need(mine.query("select sum(revenue) from analytics.mart_daily_revenue") == mine.query(f"select {paid} from raw.bookings"),
         "The revenue in analytics.mart_daily_revenue is not the paid total in raw.bookings. Run dbt build again")


def test_your_query(mine):
    expected = mine.query("""with b as (select status, cast(amount as decimal(12, 2)) as amount from raw.bookings)
        select sum(amount) filter (where status = 'paid'), sum(amount) filter (where status in ('paid', 'pending')),
               sum(amount) filter (where status = 'paid') from b""")
    need(mine.answer() == tidy(expected), "Your query must return one row: marketing, sales, agreed. Marketing and agreed are the same number")
