-- Exercise: stg_listings
--
-- Every raw column is text. A staging model gives each column its real type, once, so no later
-- model has to. One row per listing, 120 rows.
--
-- Your task: select these columns from the raw listings source, with these types:
--   listing_id integer, listing_name (text), city (text), nightly_price decimal(12, 2), listed_on date
-- Leave _loaded_at out. stg_users.sql, next to this file, is a finished example.
--
-- Try it, from stack/transform:   uv run dbt build --select stg_listings
-- You should see, in the last line:   PASS=1 WARN=0 ERROR=0 SKIP=0 ... TOTAL=1

select *
from {{ source('raw', 'listings') }}
