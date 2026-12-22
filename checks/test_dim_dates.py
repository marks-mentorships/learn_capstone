from datetime import date

from conftest import dbt, need, query


def test_91_days():
    dbt("run", "--select", "dim_dates")
    need(query("select count(*), min(date_day), max(date_day) from analytics.dim_dates") == [(91, date(2020, 1, 1), date(2020, 3, 31))], "dim_dates must run from 2020-01-01 to 2020-03-31, 91 rows")


def test_the_columns_are_right():
    dbt("run", "--select", "dim_dates")
    columns = [r[0] for r in query("select column_name from information_schema.columns where table_name = 'dim_dates'")]
    need(set(columns) == {"date_day", "month_start", "day_name", "is_weekend"}, f"Expected date_day, month_start, day_name and is_weekend. Found {', '.join(columns)}")
    wrong = query("select date_day from analytics.dim_dates where is_weekend is distinct from (isodow(date_day) in (6, 7)) order by 1 limit 1")
    need(not wrong, f"is_weekend must be true on Saturday and Sunday only. It is wrong on {wrong[0][0]:%A %d %B}" if wrong else "")
    rows = query("select date_day, month_start, day_name, is_weekend from analytics.dim_dates where date_day in ('2020-02-29', '2020-03-02') order by 1")
    need(rows == [(date(2020, 2, 29), date(2020, 2, 1), "Saturday", True), (date(2020, 3, 2), date(2020, 3, 1), "Monday", False)], f"29 February and 2 March came out as {rows}")
