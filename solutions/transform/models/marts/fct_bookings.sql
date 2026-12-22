select
    booking_id,
    user_id,
    listing_id,
    cast(created_at as date) as created_date,
    cast(paid_at as date) as paid_date,
    status,
    nights,
    amount,
    case when status = 'paid' then amount else 0 end as revenue
from {{ ref('stg_bookings') }}
