# Reruns and backfills

A run failed last night. Or Linh wants the whole quarter loaded today. Both mean: run days again, or run many days.

## Why a rerun is safe

Running the same day twice gives the same result here:

- **The window.** One day asks the API for the same bookings every time.
- **The upsert.** `raw.bookings` has one row per booking. A new version replaces an old one. An old version never replaces a newer one.
- **The snapshots.** Each load replaces the three file tables. It does not add to them.
- **The models.** dbt builds them again from the raw tables. Tables are replaced, views are read fresh.

Booking 44 shows the upsert. On 4 January it was `pending`. On 5 January it became `paid`. With the whole quarter loaded, we ran 4 January again:

```bash
uv run python -m pipeline.run_daily --day 2020-01-04
```

It printed `2020-01-04: 17 bookings changed` again. The count is the number of rows the API sent, not the number that differ. Booking 44 is still `paid`, and the revenue of the quarter is still 1200000.00.

## Rerun one day

Fix the cause, then run the same command again. Nothing to delete, nothing to clean.

## Backfill

A **backfill** loads many days. It goes oldest first. It ingests each day and writes a log row for it. It builds the models once, after the last day. 91 builds would give the same tables as one.

```bash
uv run python -m pipeline.backfill --from 2020-01-01 --to 2020-01-10
```

A day's `success` in a backfill means: the bookings of that day arrived. `load` and `transform` run after the days, with no log row. If the build at the end fails, every day still says `success`, but the models are old. Read the end of the output: dbt must say `ERROR=0`.

## A stopped backfill

We stopped the API while the backfill of 1 to 10 January was running. The output, cut to the lines that matter:

```text
2020-01-01: 14 bookings changed
2020-01-02: 16 bookings changed
2020-01-03: 18 bookings changed
2020-01-04: 17 bookings changed
2020-01-05: 23 bookings changed
Traceback (most recent call last):
...
requests.exceptions.ConnectionError: HTTPConnectionPool(host='127.0.0.1', port=8765): Max retries exceeded with url: /v1/bookings?updated_from=2020-01-06&updated_to=2020-01-07&page=1 (...)
```

Days 1 to 5 are in. Day 6 is logged as `failed`. Days 7 to 10 were not tried, and no models were built. Start the API, then start again from the day that failed:

```bash
uv run python -m pipeline.backfill --from 2020-01-06 --to 2020-01-10
```

![A calendar of 1 to 10 January. Days 1 to 5 succeeded, day 6 failed, days 7 to 10 were not tried. The next command starts again at 6 January.](../../images/stage6/reruns_and_backfills/01_start_again.png)

Starting again from 1 January also works. It only takes longer.

## Three queries for the morning

To run a query, save it in a file in `stack/`, for example `runs.sql`, and run:

```bash
uv run python tools/query.py runs.sql
```

Delete the file when you are done.

**The last runs.** Check `run_day` as well as `status`. If last night's run never started, the newest row is an older `success`. We ran 8 January with the API stopped, then again with it running:

```sql
select run_day, status, error
from ops.pipeline_runs
order by started_at desc
limit 5
```

```text
┌────────────┬─────────┬──────────────────────────────────────────────
│  run_day   │ status  │                    error
├────────────┼─────────┼──────────────────────────────────────────────
│ 2020-01-08 │ success │ NULL
│ 2020-01-08 │ failed  │ Command '[... 'pipeline.ingest_bookings', '--day', '2020-01-08']' returned non-zero exit status 1.
│ 2020-01-04 │ success │ NULL
│ 2020-03-31 │ success │ NULL
│ 2020-03-30 │ success │ NULL
└────────────┴─────────┴──────────────────────────────────────────────
```

The output is shortened. `run_daily` only knows that a step ended with exit code 1. The real reason is higher up in the terminal. A backfill ingests inside its own process, so its `error` column holds the real reason.

**Runs that did not succeed.** This also finds rows stuck in `running`:

```sql
select run_day, status, error
from ops.pipeline_runs
where status != 'success'
order by started_at desc
```

An old `failed` row stays after a good rerun. It is history.

**Days without a success.** A day that never ran has no row. So start from the calendar, `analytics.dim_dates`, and look for days with no good run. We ran this after loading only 1 to 5 January:

```sql
select d.date_day
from analytics.dim_dates as d
left join ops.pipeline_runs as r
  on r.run_day = d.date_day and r.status = 'success'
where r.run_id is null and d.date_day between '2020-01-01' and '2020-01-12'
order by d.date_day
```

```text
┌────────────┐
│  date_day  │
│    date    │
├────────────┤
│ 2020-01-06 │
│ 2020-01-07 │
│ 2020-01-08 │
│ 2020-01-09 │
│ 2020-01-10 │
│ 2020-01-11 │
│ 2020-01-12 │
└────────────┘
```

## Common mistakes

- Deleting rows or the warehouse before a rerun. It is not needed.
- Reading `success` for every day as "the numbers are fresh" after the build at the end failed.
- Asking "which days failed?" and missing the days that never ran.
- Starting a stopped backfill from the day after the failed one. The failed day is then missing.

Press `n` and do the exercise.
