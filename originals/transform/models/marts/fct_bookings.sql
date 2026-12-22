-- Exercise: fct_bookings
--
-- Grain: one row per booking. Do not join anything here: the dimensions join to it later.
--
-- Your task: from stg_bookings, return
--   booking_id, user_id, listing_id
--   created_date   the day of created_at, as a date
--   paid_date      the day of paid_at, as a date (empty when never paid)
--   status, nights, amount
--   revenue        the amount when the status is paid, otherwise 0
-- `revenue` is the team's one definition. Every later model adds up this column and never
-- writes the rule again.
--
-- Try it, from stack/transform:   uv run dbt build --select +fct_bookings
-- You should see, in the last line:   PASS=2 WARN=0 ERROR=0 SKIP=0 ... TOTAL=2

select
    booking_id,
    user_id,
    listing_id,
    status,
    nights,
    amount,
    amount as revenue
from {{ ref('stg_bookings') }}
