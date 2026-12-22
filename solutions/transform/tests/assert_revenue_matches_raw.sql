with raw_total as (
    select coalesce(sum(cast(amount as decimal(12, 2))), 0) as total
    from {{ source('raw', 'bookings') }}
    where status = 'paid'
),

mart_total as (
    select coalesce(sum(revenue), 0) as total
    from {{ ref('mart_daily_revenue') }}
)

select raw_total.total as raw_revenue, mart_total.total as mart_revenue
from raw_total
cross join mart_total
where raw_total.total <> mart_total.total
