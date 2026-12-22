select
    booking_id,
    user_id,
    listing_id,
    cast(check_in as date) as check_in,
    nights,
    cast(amount as decimal(12, 2)) as amount,
    status,
    cast(created_at as timestamp) as created_at,
    cast(paid_at as timestamp) as paid_at,
    cast(updated_at as timestamp) as updated_at
from {{ source('raw', 'bookings') }}
