select d.month_start, sum(m.revenue) as revenue
from analytics.mart_daily_revenue as m
join analytics.dim_dates as d on d.date_day = m.date_day
group by d.month_start
order by d.month_start
