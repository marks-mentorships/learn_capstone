-- Checkpoint 3: the staging layer is built in your warehouse
--
-- 1. Build it, from stack/transform:   uv run dbt build --select staging
-- 2. Write one query below: for each city, the commission percentage and the number of listings.
--    Join analytics.stg_listings to analytics.stg_cities. Return three columns in this order:
--    city, commission_pct, listings.
--
-- Run your query, from the stack folder:   uv run python tools/query.py checkpoints/stage3_staging.sql
-- You should see:   a table with three columns and four rows, one per city.

