with days as (
    select cast(unnest(range(date '2020-01-01', date '2020-04-01', interval 1 day)) as date) as date_day
)

select
    date_day,
    cast(date_trunc('month', date_day) as date) as month_start,
    dayname(date_day) as day_name,
    isodow(date_day) >= 6 as is_weekend
from days
