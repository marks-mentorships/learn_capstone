-- Exercise: dim_listings
--
-- Grain: one row per listing, 120 rows.
--
-- Your task: join stg_listings to stg_cities on city and return
--   listing_id, listing_name, city, region, commission_pct, nightly_price, listed_on
-- Use a left join from listings. A listing in a city the sheet does not know must stay in the
-- table with an empty region. An inner join would drop it, and its bookings would vanish.
--
-- Try it, from stack/transform:   uv run dbt build --select +dim_listings

select
    listing_id,
    listing_name,
    city,
    nightly_price,
    listed_on
from {{ ref('stg_listings') }}
