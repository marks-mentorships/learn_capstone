# Rows that change: the upsert

## Bookings change

User 5 books listing 2. That is booking 44. The API shows it twice, once on each day it changed:

| Window | booking_id | status | amount | paid_at | updated_at |
|---|---|---|---|---|---|
| 4 January | 44 | pending | 244.26 | | 2020-01-04T10:03:49Z |
| 5 January | 44 | paid | 244.26 | 2020-01-05T10:03:49Z | 2020-01-05T10:03:49Z |

`raw.bookings` must hold one row per booking: its latest version.

## Why not append, or replace everything

**Append** adds every row you receive. 4 January sends 17 rows and 5 January sends 23. That is 40 rows, but only 37 bookings: 44, 48 and 56 are in both days. **The trap:** no error appears, and a count of bookings is now 3 too high.

**Replace all** deletes the table and loads it again. Then you need the whole history every day, and it grows every day.

## Upsert: insert or update by key

An **upsert** inserts a row when its key is new, and updates the row when the key exists. The key here is `booking_id`.

![raw.bookings before and after loading 5 January. Booking 44 changes from pending to paid and new bookings appear. The old pending version arriving again is crossed out, because it is older.](../../images/stage2/upserts/01_upsert.png)

The picture starts from an empty table and loads only these two days. 4 January gives 17 rows. 5 January sends 23 bookings: 3 are already in the table and 20 are new to it.

## on conflict, line by line

```sql
insert into b values (?, ?, ?)
on conflict (booking_id) do update set
    status = excluded.status,
    updated_at = excluded.updated_at
where excluded.updated_at >= b.updated_at
```

- `insert into b values (?, ?, ?)`: a normal insert. Each `?` gets a value from Python.
- `on conflict (booking_id)`: what to do when this `booking_id` is already there. This needs a primary key or unique constraint on the column.
- `do update set`: change the existing row, one line per column.
- `excluded`: the new row, the one that could not be inserted. `b` is the row already in the table.
- `where ...`: update only when this is true.

`excluded` also has the columns that your insert does not name, with their default value. `raw.bookings` has a column `_loaded_at` with the default `current_timestamp`. So `_loaded_at = excluded._loaded_at` writes the time of this load.

`do nothing` in place of `do update set ...` keeps the first version for ever.

## The guard against old versions

Tuan may load 4 January again, for example after a fix. The API then sends booking 44 as `pending`. Without the `where` line, this old version overwrites the paid one.

The guard keeps the row unless the new one is as new or newer. The API writes every time as `YYYY-MM-DDTHH:MM:SSZ`, so comparing the text compares the times.

## Worked example

Save this as `upsert_demo.py` in any folder outside the course. It uses a database in memory, so your warehouse is not touched.

```python
import duckdb

con = duckdb.connect()  # no file name: the database lives in memory
con.execute("create table b (booking_id integer primary key, status varchar, updated_at varchar)")

UPSERT = """
insert into b values (?, ?, ?)
on conflict (booking_id) do update set
    status = excluded.status,
    updated_at = excluded.updated_at
where excluded.updated_at >= b.updated_at
"""


def show(label):
    print(label, con.execute("select * from b").fetchall())


con.execute(UPSERT, [44, "paid", "2020-01-05"])
show("start:      ")
con.execute(UPSERT, [44, "pending", "2020-01-04"])
show("older row:  ")
con.execute(UPSERT, [44, "refunded", "2020-01-06"])
show("newer row:  ")
```

Run it with the course's Python:

```bash
uv run --project ~/learn_capstone python upsert_demo.py
```

```text
start:       [(44, 'paid', '2020-01-05')]
older row:   [(44, 'paid', '2020-01-05')]
newer row:   [(44, 'refunded', '2020-01-06')]
```

The older row changed nothing. The newer row replaced the status.

## Safe to repeat

A load is **idempotent** when running it twice leaves the same data as running it once. With the upsert and the guard, you can run any day again. After the first week is loaded, loading 4 January again adds no rows and keeps booking 44 paid. Only `_loaded_at` can move, because it records when the row was last written.

The command still prints `17 bookings changed`. That number is how many bookings the API sent for that day, not how many rows got a new value.

The ingestion course shows dlt, a tool that does this work for you.

## Fetch first, then open the warehouse

A DuckDB file lets one program write at a time. A download can be slow. So fetch all the rows first, then open the file, save and close.

A **transaction** is a group of changes that are saved together or not at all. `begin` starts it and `commit` saves it. If the program stops before `commit`, nothing of the group is saved. Save this as `tx_demo.py` in the same folder outside the course. It makes a small file, `tx.duckdb`, next to it:

```python
import duckdb

with duckdb.connect("tx.duckdb") as con:
    con.execute("create or replace table t (n integer)")

with duckdb.connect("tx.duckdb") as con:
    con.execute("begin")
    con.execute("insert into t values (1)")
    # the program stops here, before "commit"

with duckdb.connect("tx.duckdb") as con:
    print(con.execute("select count(*) from t").fetchone())
```

```text
(0,)
```

Delete `tx_demo.py` and `tx.duckdb` when you are done.

So a day is never half loaded.

## Common mistakes

- `do nothing`: booking 44 stays pending.
- No `where` guard: loading an old day again undoes newer data.
- A column left out of `do update set`: it keeps its old value, with no error.
- `_loaded_at = current_timestamp` after `do update set`: DuckDB stops with `does not have a column named "current_timestamp"`. It reads the word as a column name here. Write `excluded._loaded_at`.
- No `commit`: the command prints a count, but nothing is saved.
- `... homestay.duckdb is open in another program`: close the other program that has the warehouse open.

Press `n` and do the exercise.
