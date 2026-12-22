-- Checkpoint 4: the star schema is built in your warehouse
--
-- 1. Build it, from stack/transform:   uv run dbt build --select +dim_listings +dim_users dim_dates +fct_bookings
-- 2. Write one query below: for each city, the number of bookings and the number of nights,
--    whatever the status. Join analytics.fct_bookings to analytics.dim_listings.
--    Return three columns in this order: city, bookings, nights.
--
-- Run your query, from the stack folder:   uv run python tools/query.py checkpoints/stage4_star.sql
-- You should see:   a table with three columns and four rows, one per city.

