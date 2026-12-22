from datetime import date

from conftest import need, tidy


def test_every_day_ran(mine):
    found = {r[0] for r in mine.query("select distinct run_day from ops.pipeline_runs where status = 'success'")}
    missing = [d for d in (date.fromordinal(date(2020, 1, 1).toordinal() + i) for i in range(91)) if d not in found]
    need(not missing, f"{len(missing)} of 91 days have no successful run. The first one is {missing[0] if missing else ''}")


def test_the_quarter_adds_up(mine):
    total = mine.query("select sum(revenue) from analytics.mart_daily_revenue")[0][0]
    need(str(total) == "1200000.00", f"The quarter must add up to 1200000.00. Yours is {total}")


def test_your_query(mine):
    expected = mine.query("select cast(date_trunc('month', date_day) as date), sum(revenue) from analytics.mart_daily_revenue group by 1")
    need(mine.answer() == tidy(expected), "Your query must return three rows: month_start, revenue")
