-- Exercise: Prove the revenue number
--
-- The last test compares the number people see with the rows the API sent. If a join doubles a
-- booking or a filter drops one, the two totals differ.
--
-- Your task: write a query that returns a row only when these two totals differ:
--   1. the sum of amount in the raw bookings source, for the status paid. amount is text: cast it
--      to decimal(12, 2),
--   2. the sum of revenue in mart_daily_revenue.
-- Return no rows when they are equal. Use coalesce(sum(...), 0), so an empty side counts as 0:
-- comparing with NULL is never true, and the test would pass by accident.
--
-- Try it, from stack/transform:   uv run dbt test --select assert_revenue_matches_raw
-- You should see, in the last line:   PASS=1 WARN=0 ERROR=0 SKIP=0 ... TOTAL=1

select 1 as todo
from {{ source('raw', 'bookings') }}
cross join {{ ref('mart_daily_revenue') }}
where false
