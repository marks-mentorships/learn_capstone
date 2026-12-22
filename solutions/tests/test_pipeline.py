def test_rerun_changes_nothing(stack):
    counts = "select count(*), sum(revenue) from analytics.fct_bookings"
    stack.run_day("2020-01-04")
    first = stack.query(counts)
    stack.run_day("2020-01-04")
    assert stack.query(counts) == first


def test_only_paid_bookings_count(stack):
    stack.run_day("2020-01-04")
    paid = stack.query("select sum(cast(amount as decimal(12, 2))) from raw.bookings where status = 'paid'")
    assert stack.query("select sum(revenue) from analytics.mart_daily_revenue") == paid
