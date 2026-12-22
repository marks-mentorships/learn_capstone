# The raw layer

Tuan gave you three files. In this stage you copy them into the warehouse.

The first copy is called the **raw layer**: the data exactly as it arrived, typos included. You clean it later.

![city_sheet.csv on the left and raw.city_sheet on the right hold the same six rows, including Hanio and 12,5. The table has one extra column, _loaded_at.](../../images/stage1/raw_layer/01_as_it_arrived.png)

## DuckDB is one file

The warehouse is one DuckDB file, `stack/warehouse/homestay.duckdb`. There is no server to start. Python opens the file:

```python
from pipeline.warehouse import connect

with connect() as con:
    print(con.execute("select 42").fetchone())
```

`connect()` is given to you in `pipeline/warehouse.py`. It creates the folder and the file if they are missing. The `with` block closes the file at the end.

`con.execute()` runs one SQL statement. `fetchone()` returns the first row as a tuple, so this prints `(42,)`.

## Schemas

A **schema** is a named group of tables inside the database. You write `raw.city_sheet` for the table `city_sheet` in the schema `raw`.

| Schema | What it holds |
|---|---|
| `raw` | Data as it arrived |
| `analytics` | Cleaned tables, built from Stage 3 on |
| `ops` | Notes about your runs |

`connect()` creates `raw` and `ops`. `analytics` appears in Stage 3.

## Load first, clean later

This order is called **ELT**: extract, load, transform. You load the data into the warehouse, then transform it there with SQL.

If a cleaning rule turns out to be wrong, the original value is still in `raw`. You fix the rule and run it again. You do not have to ask Tuan for the file again.

## Why every raw column is text

DuckDB can read a CSV file with `read_csv()`. By default it **guesses** a type for each column. This is what it guesses for two columns of `listings.csv`:

```
┌───────────────┬────────────┐
│ nightly_price │ listed_on  │
│    double     │    date    │
├───────────────┼────────────┤
│         104.0 │ 2019-11-03 │
│         112.0 │ 2019-11-03 │
└───────────────┴────────────┘
```

The file says `104.00`. The table says `104.0`, because the value is now a number. With `all_varchar = true`, every column is text (`VARCHAR` is DuckDB's text type), and nothing is rewritten:

```
┌───────────────┬────────────┐
│ nightly_price │ listed_on  │
│    varchar    │  varchar   │
├───────────────┼────────────┤
│ 104.00        │ 2019-11-03 │
│ 112.00        │ 2019-11-03 │
└───────────────┴────────────┘
```

A guess also depends on what is in the file today. Tomorrow's file can lead to a different type.

Now look at the city sheet. One commission in the sheet is typed as `12,5`, with a comma. DuckDB guesses text for this column, so the value survives. But suppose you decide the type yourself and ask for a number. Run this from the `stack` folder:

```bash
uv run python -c "import duckdb; duckdb.sql(\"select try_cast('12,5' as decimal(4, 1)) as commission\").show()"
```

```
┌──────────────┐
│  commission  │
│ decimal(4,1) │
├──────────────┤
│         NULL │
└──────────────┘
```

A **cast** converts a value to another type. `try_cast` returns `NULL` when it cannot, so the commission is gone and no error tells you. Plain `cast` stops instead:

```
Conversion Error: Could not convert string "12,5" to DECIMAL(4,1)
```

As text, `12,5` is stored safely. In Stage 3 you replace the comma with a dot, then cast.

## _loaded_at

You add one column that is not in the file: `_loaded_at`, the time of the load. It answers "how old is this data?". The underscore shows that the pipeline added it.

```sql
select *, current_timestamp as _loaded_at
from ...
```

## Files change shape

Bao renames `commission_pct` in the sheet. A load still succeeds, and the column you expect is gone. So read the header, the first line of the file, **before** you load. Stop if a name is missing or new.

The exercise `check_columns` does this. When it finds a problem, it raises an error like this one:

```
ValueError: users.csv: missing columns ['email'], unexpected columns ['username', 'country', 'signed_up_on']
```

## ? parameters

A `?` in a query is a **parameter**. You pass the value separately, in a list, and DuckDB puts it in safely:

```python
con.execute("select * from read_csv(?, delim = ?, header = true)", ["source/city_sheet.csv", ";"])
```

A quote inside a value cannot break the query.

A table name cannot be a parameter. `select * from ?` fails:

```
Parser Error: syntax error at or near "?"
```

DuckDB has to know which table you mean when it reads the query. So the table name goes into the string with an f-string: `f"select count(*) from raw.{table}"`. Do this only with names that come from your own code, never with text a user typed.

## Common mistakes

- **Leaving out `all_varchar = true`.** The load works, but the types are guesses.
- **Wrong delimiter.** `city_sheet.csv` separates values with `;`, not `,`.
- **Cleaning during the load.** Fix `Hanio` later, in SQL. Raw stays as it arrived.
- **Using the row from `fetchone()` as a number.** It is a tuple. Take `[0]`.

Press `n` and do the exercise.
