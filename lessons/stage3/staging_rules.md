# What a staging model does

A **staging model** is a view over one raw table. It gives every column a good name, a real type and clean values. Later models read staging, never raw.

## Name, type, clean, nothing else

There is one staging model per raw table: `stg_listings`, `stg_users`, `stg_cities`, `stg_bookings`.

A staging model does three things:

- names the columns,
- casts them to real types,
- cleans values that are wrong in the source, such as a typo.

It selects the columns one by one. It leaves out `_loaded_at`, which only your pipeline needs.

## No joins and no business rules

Do not join tables here. Do not filter to paid bookings. Do not work out revenue.

Those are decisions about the business, and Stage 4 makes them. If staging keeps every booking, any later model can still use it.

## Money is decimal

A `double` stores a number in binary. Most cents have no exact binary form, so sums drift.

Here are the paid amounts of the whole quarter, added up both ways. You have this many rows only after you load every day, in Stage 6.

| Sum of paid amounts, whole quarter | Result |
|---|---|
| `cast(amount as double)` | 1200000.0000000324 |
| `cast(amount as decimal(12, 2))` | 1200000.00 |

This is the trap of this stage. No error appears. A test that asks for exactly 1,200,000 fails, and nobody knows why. Use `decimal(12, 2)`.

## Time is UTC

The times in `raw.bookings` look like `2020-01-04T23:03:49Z`. The `Z` means **UTC**, the reference time zone.

DuckDB has two types:

- `timestamp` keeps the UTC time as written.
- `timestamptz` stores the same moment, but shows it in the time zone of the session. Hanoi is 7 hours ahead.

Save this as `/tmp/tz.py`:

```python
import duckdb

con = duckdb.connect()
con.sql("set timezone = 'Asia/Ho_Chi_Minh'")
con.sql("""
select
    cast(cast('2020-01-04T23:03:49Z' as timestamp) as date) as as_timestamp,
    cast(cast('2020-01-04T23:03:49Z' as timestamptz) as date) as as_timestamptz
""").show()
```

Run it from `stack/`:

```bash
uv run python /tmp/tz.py
```

```
┌──────────────┬────────────────┐
│ as_timestamp │ as_timestamptz │
│     date     │      date      │
├──────────────┼────────────────┤
│ 2020-01-04   │ 2020-01-05     │
└──────────────┴────────────────┘
```

One booking, two days. Midnight in Hanoi is 17:00 UTC. With `timestamptz`, every booking made from 17:00 UTC on counts on the next day on a computer in Hanoi. In the whole quarter that is 2,204 of 6,059 bookings. An's daily numbers would depend on whose laptop ran the build. Use `timestamp`.

## Sheets kept by hand

Bao's sales team types the city sheet. `raw.city_sheet` has six rows:

```
┌─────────┬─────────┬────────────────┐
│  city   │ region  │ commission_pct │
│ varchar │ varchar │    varchar     │
├─────────┼─────────┼────────────────┤
│ Hanoi   │ North   │ 12.5           │
│ Hanio   │ North   │ 12,5           │
│ Hanoi   │ North   │ 12.5           │
│ Da Nang │ Central │ 10             │
│ Hoi An  │ Central │ 9,5            │
│  Saigon │ South   │ 11             │
└─────────┴─────────┴────────────────┘
```

Four tools fix it:

| Problem | Fix |
|---|---|
| Space before `Saigon` | `trim(city)` |
| Typo `Hanio` | `case ... when 'Hanio' then 'Hanoi' ...` |
| Decimal comma `12,5` | `replace(commission_pct, ',', '.')` |
| The same city twice | `select distinct` |

## Clean first, then distinct

`distinct` removes rows that are equal in every selected column. `Hanio` with `12,5` is not equal to `Hanoi` with `12.5`. They become equal only after the fix.

So the `select distinct` must compare the **fixed** values. If Hanoi stays twice, every Hanoi listing matches two rows in a join, and Hanoi revenue counts twice. There is no error message.

![Six rows of raw.city_sheet on the left and four rows of stg_cities on the right. The three highlighted rows, Hanoi, Hanio and Hanoi, merge into one Hanoi row.](../../images/stage3/staging_rules/01_six_to_four.png)

## Common mistakes

- **`select *`.** It keeps the text types and `_loaded_at`.
- **`double` for money.** Sums drift.
- **`timestamptz` for UTC times.** Late bookings move to the next day.
- **`distinct` on the raw values.** The typo row survives.
- **Filtering to paid bookings.** That belongs in a later model.

Press `n` and do the exercise.
