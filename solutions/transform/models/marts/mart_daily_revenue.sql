with cities as (
    select distinct city from {{ ref('dim_listings') }}
),

paid as (
    select
        f.paid_date,
        l.city,
        sum(f.revenue) as revenue,
        count(*) as paid_bookings
    from {{ ref('fct_bookings') }} as f
    join {{ ref('dim_listings') }} as l on l.listing_id = f.listing_id
    where f.status = 'paid'
    group by f.paid_date, l.city
)

select
    d.date_day,
    c.city,
    coalesce(p.revenue, 0) as revenue,
    coalesce(p.paid_bookings, 0) as paid_bookings
from {{ ref('dim_dates') }} as d
cross join cities as c
left join paid as p on p.paid_date = d.date_day and p.city = c.city
