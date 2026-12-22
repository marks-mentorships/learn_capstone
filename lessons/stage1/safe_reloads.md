# Loading again without breaking anything

## Runs fail halfway

A file is cut off, or a column is renamed, and the load stops in the middle. Tuan fixes the file and runs the load again. A load must be safe to run a second time.

## Snapshot files: replace the whole table

A **snapshot** file holds everything as it is now, not only what changed. All three files are snapshots. So each load **replaces** the table:

```sql
create or replace table raw.listings as
select ...
```

Run it once or ten times: `raw.listings` has 120 rows. If you appended instead, the second run would give you 240.

## Half-updated is worse than old

Suppose the new files are broken: `listings.csv` is cut to 10 rows, and `city_sheet.csv` has lost the column `commission_pct`. You load the three files one by one, checking each one just before its load. This is the result, from a test on a throwaway database in memory:

```
no transaction
  before: {'listings': 120, 'users': 1500, 'city_sheet': 6}
  error:  city_sheet.csv: missing columns ['commission_pct'], unexpected columns []
  after:  {'listings': 10, 'users': 1500, 'city_sheet': 6}
one transaction
  before: {'listings': 120, 'users': 1500, 'city_sheet': 6}
  error:  city_sheet.csv: missing columns ['commission_pct'], unexpected columns []
  after:  {'listings': 120, 'users': 1500, 'city_sheet': 6}
```

Look at the first `after` line. The error was about the sheet, but `listings` now has 10 rows instead of 120. Linh's report that counts listings runs without any error and shows the wrong number.

With the old data, the numbers are a day late but they agree with each other. With mixed data, they are wrong.

![Two timelines of the same broken load. Without a transaction, listings and users are new and the city sheet is old. With one transaction, all three stay old.](../../images/stage1/safe_reloads/01_half_updated.png)

## Transactions

A **transaction** is a group of statements that all take effect, or none do.

| Statement | What it does |
|---|---|
| `begin` | Start the transaction |
| `commit` | Keep every change since `begin` |
| `rollback` | Undo every change since `begin` |

Try it on a throwaway table. `duckdb.connect()` with no file name keeps the database in memory, so your warehouse is not touched. Save this as `try_rollback.py` in the `stack` folder:

```python
import duckdb

con = duckdb.connect()  # in memory
con.execute("create table t as select * from range(120)")


def rows():
    return con.execute("select count(*) from t").fetchone()[0]


print("start   ", rows())
con.execute("begin")
con.execute("delete from t")
print("deleted ", rows())
con.execute("rollback")
print("rollback", rows())
```

```bash
uv run python try_rollback.py
```

```
start    120
deleted  0
rollback 120
```

Inside the transaction the table was empty. After `rollback` all 120 rows are back. Delete `try_rollback.py` when you are done.

In DuckDB, `create or replace table` can be rolled back too. Not every database allows this.

In Python, the shape is:

```python
con.execute("begin")
try:
    ...  # the loads
except Exception:
    con.execute("rollback")
    raise
con.execute("commit")
```

## An empty file is a failure

A file with a header and no rows loads without any error. You get a table with 0 rows. The company did not delete all its listings, so something went wrong when the file was made.

Count the rows after each load. If the count is 0, raise an error. The transaction then brings the old table back.

## Raise errors, do not print them

`print("something is wrong")` lets the program go on. It ends as a success, and the next step uses bad data.

`raise` stops the program with an error. Whatever runs your load can see that it failed. The bare `raise` in `except` passes on the same error after the rollback.

## Load all three

After you finish `load_snapshots`, run it from the `stack` folder:

```bash
uv run python -m pipeline.load_snapshots
```

```
raw.listings: 120 rows
raw.users: 1500 rows
raw.city_sheet: 6 rows
```

## The checkpoint

The stage ends with a **checkpoint**: you run your own pipeline on your own warehouse. Then you write one query, and run it like this, from the `stack` folder:

```bash
uv run python tools/query.py checkpoints/stage1_files.sql
```

`tools/query.py` is given. It runs the SQL file on the warehouse, read-only, and prints the result.

## Common mistakes

- **`begin` without `rollback`.** The same connection still sees the half-done load, and a new `begin` fails with `cannot start a transaction within a transaction`. Closing the connection throws the changes away, but do not rely on that.
- **`except` without `raise`.** The error disappears and the run looks fine.
- **`commit` inside the loop.** The first `commit` ends the transaction. The other files are then saved one by one, so a broken file leaves mixed data. You also get `cannot rollback - no transaction is active`.
- **No delimiter.** The city sheet needs `;`, in the column check and in the load.

Press `n` and do the exercise.
