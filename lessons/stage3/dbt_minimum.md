# The dbt you need for this project

Most columns in your raw tables are still text. An wants numbers and dates. Tuan uses **dbt**, a tool that builds tables and views in your warehouse from `select` statements.

This page teaches only what this project needs.

## A model is a select in a file

A **model** is one `.sql` file that holds one `select`. You never write `create table`. dbt wraps your `select` in `create view` or `create table` and runs it.

The file name is the model name. `stg_users.sql` builds `analytics.stg_users`.

## The files

The dbt project is in `stack/transform`:

| Path | What it holds |
|---|---|
| `dbt_project.yml` | The project name, the profile to use, and view or table per folder |
| `profiles.yml` | Which database dbt connects to |
| `models/` | The models, and `.yml` files that describe them |
| `tests/` | Queries that look for bad rows |

A `.yml` file can read an environment variable with `{{ env_var('NAME', 'default') }}`. dbt uses the value of `NAME`. If `NAME` is not set, it uses `default`.

## Run dbt from stack/transform

dbt looks for `dbt_project.yml` in the folder you are in. So move there first:

```bash
cd ~/learn_capstone/stack/transform
```

Every `dbt` command in this course runs from that folder.

## source() and ref()

A model never writes a table name by hand. It uses one of two functions:

- `{{ source('raw', 'users') }}` reads a **source**: a table that dbt did not build. Your pipeline built the raw tables.
- `{{ ref('stg_users') }}` reads another model.

dbt reads these calls and knows what must be built first. You never list the order yourself.

![The dbt graph of this project: four raw sources feed four staging views, followed by four star tables and then mart_daily_revenue. No arrow goes into dim_dates. The path from bookings to stg_bookings to fct_bookings to the mart is highlighted.](../../images/stage3/dbt_minimum/01_project_graph.png)

`dim_dates` has no arrow into it. It reads no table: its query makes the dates itself.

## Views and tables

`dbt_project.yml` sets this once per folder:

- Models in `staging/` become **views**. A view stores only the query. It reads the raw table every time you read it.
- Models in `marts/` become **tables**. A table stores the result rows.

## The commands

| Command | What it does |
|---|---|
| `uv run dbt debug` | Checks the profile and the connection |
| `uv run dbt ls` | Lists what is in the project. Builds nothing |
| `uv run dbt run` | Builds models |
| `uv run dbt test` | Runs the data tests |
| `uv run dbt build` | Builds and tests, in graph order |

## Select what you build

`--select stg_users` means this one model. `--select +stg_bookings` means the model **and everything before it** in the graph:

```bash
uv run dbt ls --select +stg_bookings
```

The last lines of the output:

```
homestay.staging.stg_bookings
source:homestay.raw.bookings
```

Until you finish the last model, **always use `--select`**. Without it, dbt also builds the models you have not written yet.

## Worked example: stg_users

`models/staging/stg_users.sql` is given:

```sql
-- Given: the worked example from the staging lesson. One row per user.
select
    cast(user_id as integer) as user_id,
    username,
    country,
    cast(signed_up_on as date) as signed_up_on
from {{ source('raw', 'users') }}
```

This does not run yet. The next two exercises set up the profile and the sources. After them, this command works:

```bash
uv run dbt build --select stg_users
```

The end of the output (your times differ):

```
13:13:22  1 of 1 START sql view model analytics.stg_users ................................ [RUN]
13:13:22  1 of 1 OK created sql view model analytics.stg_users ........................... [OK in 0.08s]
13:13:22  
13:13:22  Finished running 1 view model in 0 hours 0 minutes and 0.26 seconds (0.26s).
13:13:22  
13:13:22  Completed successfully
13:13:22  
13:13:22  Done. PASS=1 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=1
```

dbt saves the SQL it really ran. Look at it:

```bash
cat target/run/homestay/models/staging/stg_users.sql
```

```sql
  create view "homestay"."analytics"."stg_users__dbt_tmp" as (
    -- Given: the worked example from the staging lesson. One row per user.
select
    cast(user_id as integer) as user_id,
    username,
    country,
    cast(signed_up_on as date) as signed_up_on
from "homestay"."raw"."users"
  );
```

- dbt added the `create view`. You wrote only the `select`.
- `source('raw', 'users')` became `"homestay"."raw"."users"`.
- The name ends in `__dbt_tmp` because dbt creates the view under a temporary name first. Then it renames it to `stg_users`.

## Common mistakes

- **Running dbt from `stack/`.** dbt cannot find `dbt_project.yml`. Run `cd transform` first.
- **Trusting `All checks passed!` alone.** `dbt debug` also passes with a database in memory, which is empty. Read the `path:` line too.
- **Writing `raw.users` in a model.** It may run, but dbt no longer knows the order. Use `source()`.
- **Keeping another program open on the warehouse.** A DuckDB file has one writer or many readers. Close it before you build.

Press `n` and do the exercise.
