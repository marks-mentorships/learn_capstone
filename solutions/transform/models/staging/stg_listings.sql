select
    cast(listing_id as integer) as listing_id,
    listing_name,
    city,
    cast(nightly_price as decimal(12, 2)) as nightly_price,
    cast(listed_on as date) as listed_on
from {{ source('raw', 'listings') }}
