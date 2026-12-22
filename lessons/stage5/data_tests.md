# Data tests

`dbt build` can finish without an error and still publish a wrong number. A data test is how you catch that.

![Data flows from raw to staging to the star, then meets a gate of data tests. Booking 44 with the status 'payed' fails at the gate, and mart_daily_revenue is not rebuilt, so it keeps yesterday's numbers](../../images/stage5/data_tests/01_gate.png)

## A data test is a query that returns bad rows

A **data test** is a query that looks for rows that break a rule. No rows means the test passes. One row or more means it fails.

You do not write the query for common rules. You name the test in a `.yml` file, and dbt writes the SQL.

## The four built-in tests

| Test | The mistake it catches here |
|---|---|
| `unique` | a join doubled a row: booking 44 is in `fct_bookings` twice |
| `not_null` | a value is missing: a listing has no `region`, because its city is not in the sheet |
| `relationships` | a booking points at a listing that `dim_listings` does not have |
| `accepted_values` | a value nobody planned for: the status `payed` |

## Keys need unique and not_null

This is the SQL dbt writes for `unique` on `fct_bookings.booking_id`:

```sql
select
    booking_id as unique_field,
    count(*) as n_records

from "homestay"."analytics"."fct_bookings"
where booking_id is not null
group by booking_id
having count(*) > 1
```

Look at `where booking_id is not null`. `unique` skips empty values, so a booking with no id passes it. A **key** is the column that names one row. Give every key both `unique` and `not_null`.

`relationships` and `accepted_values` also let an empty value pass. That is why `fct_bookings.listing_id` gets `not_null` too.

## dbt build tests a model before it builds on it

`dbt build` runs a model's tests before it builds anything that depends on that model. Models that do not depend on it may be built first. If a test fails, dbt **skips** every model that depends on the tested one.

`dbt run` builds the models and runs **no tests at all**.

## Data tests and code tests

A data test asks: are the rows that arrived today good? It runs on every load.

A test on code asks: does my function still do its job after I changed it? It runs on every push. You write those in Stage 9. You need both.

## data_tests and arguments in YAML

Tests go in a list called `data_tests:`, under a column. A test with no settings is one word. A test with settings gets its own lines, and the settings go under `arguments:`.

```yaml
version: 2

models:
  - name: fct_bookings
    columns:
      - name: booking_id
        data_tests: [unique, not_null]
      - name: status
        data_tests:
          - accepted_values:
              arguments:
                values: [pending, paid, cancelled, refunded]
```

Each level is two spaces further in than the one above.

## Worked example: the status payed

Say the app sends booking 44 with the status `payed`. The bad value is in `raw.bookings`, and it travels through staging into `fct_bookings`. `accepted_values` on `status` compiles to this:

```sql
with all_values as (

    select
        status as value_field,
        count(*) as n_records

    from "homestay"."analytics"."fct_bookings"
    group by status

)

select *
from all_values
where value_field not in (
    'pending','paid','cancelled','refunded'
)
```

The query returns one row, for the value `payed`. So dbt says `FAIL 1`. The 1 counts rows the test query returned: one bad value, however many bookings have it.

These are lines from `uv run dbt build`, run in `stack/transform` with the first week loaded. The time stamps are cut off.

```
9 of 18 FAIL 1 accepted_values_fct_bookings_status__pending__paid__cancelled__refunded  [FAIL 1 in 0.06s]
...
17 of 18 SKIP relation analytics.mart_daily_revenue ............................ [SKIP]
18 of 18 SKIP test assert_revenue_matches_raw .................................. [SKIP]
...
Done. PASS=15 WARN=0 ERROR=1 SKIP=2 NO-OP=0 REUSED=0 TOTAL=18
```

`mart_daily_revenue` was not rebuilt. It still adds up to 18756.02, the number from the last good build. You build that table in the next exercises.

`fct_bookings` was rebuilt and does hold the bad row. The gate protects what comes after the failed test, not what comes before it.

### The trap: dbt run

With the same bad data, `uv run dbt run` ends with `Completed successfully`. The total in `mart_daily_revenue` goes from 18756.02 to **18511.76**. Booking 44 paid 244.26, and it is gone from revenue with no error.

Use `dbt build` when people will read the result.

## Common mistakes

- Giving a key only `unique`. A row with an empty key passes.
- Running `dbt run` and thinking the data was tested.
- Writing `values:` straight under `accepted_values:`. It goes under `arguments:`.
- Reading `FAIL 1` as "one bad booking". It is one row from the test query.

This project needs only these four tests.

Press `n` and do the exercise.
