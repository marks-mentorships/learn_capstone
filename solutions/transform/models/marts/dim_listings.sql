select
    l.listing_id,
    l.listing_name,
    l.city,
    c.region,
    c.commission_pct,
    l.nightly_price,
    l.listed_on
from {{ ref('stg_listings') }} as l
left join {{ ref('stg_cities') }} as c on c.city = l.city
