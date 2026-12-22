-- Exercise: mart_daily_revenue
--
-- Grain: one row per day and city, zero days included: 91 days x 4 cities = 364 rows.
-- The dashboard takes every revenue number from this table.
--
-- Your task: return
--   date_day, city
--   revenue         the sum of fct_bookings.revenue for bookings paid on that day
--   paid_bookings   how many bookings with the status paid were paid on that day
-- Both are 0, not empty, on a day without payments. Count on paid_date, not created_date.
-- One way: cross join dim_dates to the list of cities, then left join the daily sums.
--
-- Try it, from stack/transform:   uv run dbt build --select +mart_daily_revenue
-- You should see, in the last line:   PASS=16 WARN=0 ERROR=0 SKIP=0 ... TOTAL=16

select
    f.created_date as date_day,
    l.city,
    sum(f.amount) as revenue,
    count(*) as paid_bookings
from {{ ref('fct_bookings') }} as f
join {{ ref('dim_listings') }} as l on l.listing_id = f.listing_id
group by 1, 2
