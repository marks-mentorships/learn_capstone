-- Exercise: stg_cities
--
-- The sales team keeps this sheet by hand. Look at source/city_sheet.csv: a typo (Hanio), a space
-- before Saigon, decimal commas (12,5), and three rows for Hanoi once the typo is fixed.
--
-- Your task: return one clean row per city, four rows in total:
--   city             no spaces around it, and Hanio fixed to Hanoi
--   region           as it is
--   commission_pct   decimal(4, 1), with 12,5 read as 12.5
-- Hanoi must appear once. If it stays twice, every Hanoi listing is counted twice in Stage 4.
--
-- Try it, from stack/transform:   uv run dbt build --select stg_cities
-- You should see, in the last line:   PASS=1 WARN=0 ERROR=0 SKIP=0 ... TOTAL=1

select
    city,
    region,
    commission_pct
from {{ source('raw', 'city_sheet') }}
