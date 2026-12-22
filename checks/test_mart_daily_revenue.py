from conftest import dbt, need, query, seed_raw


def build():
    seed_raw()
    dbt("run", "--select", "+mart_daily_revenue")


def test_a_row_for_every_day_and_city():
    build()
    need(query("select count(*), count(distinct (date_day, city)) from analytics.mart_daily_revenue") == [(364, 364)], "Expected 364 rows: 91 days x 4 cities, zero days included")
    need(query("select count(*) from analytics.mart_daily_revenue where revenue is null or paid_bookings is null") == [(0,)], "Use 0, not empty, on days without payments")


def test_the_numbers_are_right():
    build()
    wrong = query("""
        with want as (
            select cast(cast(b.paid_at as timestamp) as date) as date_day, l.city,
                   sum(cast(b.amount as decimal(12, 2))) as revenue, count(*) as paid_bookings
            from raw.bookings b join raw.listings l on cast(l.listing_id as integer) = b.listing_id
            where b.status = 'paid' group by all)
        select m.date_day, m.city, m.revenue, coalesce(w.revenue, 0), m.paid_bookings, coalesce(w.paid_bookings, 0)
        from analytics.mart_daily_revenue m left join want w on w.date_day = m.date_day and w.city = m.city
        where m.revenue <> coalesce(w.revenue, 0) or m.paid_bookings <> coalesce(w.paid_bookings, 0)
        order by 1, 2 limit 1""")
    if wrong:
        day, city, got, want, got_n, want_n = wrong[0]
        need(False, f"{day} {city}: revenue {got}, expected {want}. paid_bookings {got_n}, expected {want_n}. Count paid bookings, on the day they were paid")
    need(str(query("select sum(revenue) from analytics.mart_daily_revenue")[0][0]) == "1200000.00", "The quarter must add up to 1200000.00")
