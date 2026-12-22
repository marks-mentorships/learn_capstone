## Hint 1

If days are missing, the check names the first one. Run the backfill again: days that are already loaded do no harm.

## Hint 2

`month_start` is in `dim_dates`. Join on `date_day`, group by the month.

## Hint 3

`select d.month_start, sum(m.revenue) as revenue from analytics.mart_daily_revenue as m join analytics.dim_dates as d on d.date_day = m.date_day group by d.month_start`
