-- Checkpoint 6: the whole quarter is in your warehouse
--
-- 1. With the API running in another tab, load it all, from the stack folder (about a minute):
--     uv run python -m pipeline.backfill --from 2020-01-01 --to 2020-03-31
-- 2. Write one query below: the revenue of each month. Join analytics.mart_daily_revenue to
--    analytics.dim_dates. Return two columns, month_start and revenue, three rows.
--
-- The three months add up to 1,200,000.00, the number marketing had all along.
-- Run your query:   uv run python tools/query.py checkpoints/stage6_quarter.sql

