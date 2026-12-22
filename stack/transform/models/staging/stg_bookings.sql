-- Exercise: stg_bookings
--
-- One row per booking. booking_id, user_id, listing_id and nights are integers already. The rest is text.
--
-- Your task: select all ten columns from the raw bookings source, in the order below, and cast
--   check_in                          to date
--   amount                            to decimal(12, 2), never to double: money must add up exactly
--   created_at, paid_at, updated_at   to timestamp
-- The times end in Z, which means UTC. `timestamp` keeps the UTC time. `timestamptz` would show it
-- in your computer's own zone, and a booking made at 23:00 UTC would move to the next day in Hanoi.
-- Leave _loaded_at out.
--
-- This needs your finished _sources.yml and the bookings from Checkpoint 2 in your warehouse.
-- Try it, from stack/transform:   uv run dbt build --select stg_bookings
-- You should see, in the last line:   PASS=1 WARN=0 ERROR=0 SKIP=0 ... TOTAL=1

select
    booking_id,
    user_id,
    listing_id,
    check_in,
    nights,
    amount,
    status,
    created_at,
    paid_at,
    updated_at
from {{ source('raw', 'bookings') }}
