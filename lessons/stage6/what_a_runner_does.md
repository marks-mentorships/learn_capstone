# What a runner does

You have three commands: ingest the bookings, load the files, build the models. Somebody has to run them every day. Tuan will not do that by hand. A **runner** is a program that runs the steps for him.

The steps are in `pipeline/steps.py`, a given file. `run_step("load", day)` starts one step as its own process.

## Order

The models read the raw tables. So today's rows must arrive first: `ingest`, then `load`, then `transform`.

## Stop at the first failure

![A good day runs ingest, load and transform, and ops.pipeline_runs gets success. When load fails, transform does not run and the row says failed.](../../images/stage6/what_a_runner_does/01_stop_at_failure.png)

Here is the trap of this stage. The warehouse has 1 to 7 January. The API is down. Somebody runs the three steps for 8 January, one after the other, and does not look at the errors (in `~/learn_capstone/stack`):

```bash
uv run python -m pipeline.ingest_bookings --day 2020-01-08
uv run python -m pipeline.load_snapshots
cd transform && uv run dbt build
echo $?
cd ..
```

The first command fails with a long error. The other two work. dbt ends with:

```text
Done. PASS=18 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=18
0
```

All green. This is the revenue per day, added up from `analytics.mart_daily_revenue` (output shortened):

```text
┌────────────┬───────────────┬────────┐
│  date_day  │    revenue    │  paid  │
├────────────┼───────────────┼────────┤
│ 2020-01-06 │       3561.90 │     15 │
│ 2020-01-07 │       3809.38 │     15 │
│ 2020-01-08 │          0.00 │      0 │
└────────────┴───────────────┴────────┘
```

Hoa would read "8 January: nothing sold". With the bookings ingested, the same day is **2839.12** from 13 paid bookings. No error message points at the 0.00. So a runner stops at the first step that fails.

## Exit codes

Every program ends with a number, its **exit code**. 0 is success. Everything else is failure. `echo $?` prints the exit code of the last command. It works the same on Mac and WSL.

With the API running:

```bash
uv run python -m pipeline.ingest_bookings --day 2020-01-08; echo $?
```

```text
2020-01-08: 26 bookings changed
0
```

With the API stopped (only the last line of the error is shown here):

```text
requests.exceptions.ConnectionError: HTTPConnectionPool(host='127.0.0.1', port=8765): Max retries exceeded with url: /v1/bookings?updated_from=2020-01-08&updated_to=2020-01-09&page=1 (Caused by NewConnectionError("HTTPConnection(host='127.0.0.1', port=8765): Failed to establish a new connection: [Errno 61] Connection refused"))
1
```

The number after `Errno` differs between Mac and WSL.

A scheduler such as Airflow does not read your messages. It reads the exit code. A program that prints "failed" and ends with 0 has told the scheduler that it worked.

In Python, `sys.exit("some message")` prints the message and ends with 1. `run_step` raises `subprocess.CalledProcessError` when a step ends with a code that is not 0.

## A run log

Exit codes are gone when you close the terminal. So each run also writes a row to the table `ops.pipeline_runs`. Then "did it work?" is a query.

The row is written **before** the work, with status `running`. After the work it changes to `success` or `failed`. If the laptop dies or you press Ctrl-C, the row stays `running`. That is honest: the run never finished. A row written only at the end would not exist at all.

## A context manager in ten lines

`with something():` runs code before and after a block. You write your own with `@contextmanager`. Save this as `shop.py` anywhere:

```python
from contextlib import contextmanager


@contextmanager
def shop():
    print("open the door")             # before: runs when the block starts
    try:
        yield                          # the body of the with block runs here
    except ValueError as error:
        print(f"problem: {error}")     # runs only if the body failed
        raise                          # pass the error on
    print("count the money")           # after: runs only if the body worked


with shop():
    print("sell a coffee")

print("---")

with shop():
    raise ValueError("no milk")
```

The output, without the lines of code that Python shows inside the error:

```text
open the door
sell a coffee
count the money
---
open the door
problem: no milk
Traceback (most recent call last):
ValueError: no milk
```

An error in the block comes out at the `yield` line. `raise` sends it on, so the caller still learns about it.

## One writer at a time

A DuckDB file lets one program write at a time. Each step is its own program. If the runner keeps the warehouse open while a step runs, the step cannot open it, and you see `... is open in another program. Close it and try again.`

So open the warehouse, write the row, and leave the `with connect()` block before you start anything else. In a context manager, that means before `yield`.

## Common mistakes

- Running the steps one after the other without checking each one. The numbers are wrong and everything looks green.
- Catching an error, printing it and ending normally. The exit code is 0.
- Holding the warehouse open across `yield`.
- Writing the log row only after the work. A crashed run leaves no trace.

Press `n` and do the exercise.
