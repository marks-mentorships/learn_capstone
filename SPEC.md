# SPEC: Capstone, one stack end to end (`capstone-learn`)

The design record of this course. Builders write the lessons, hints and quizzes from it.

**What exists already.** The reference project was built and run before this file was written. These parts are done and tested:

| Path | What it is |
|---|---|
| `curriculum.yaml` | All stages and items |
| `originals/` | The scaffolds. The header of each one is the task, word for word as the learner reads it |
| `solutions/` | The finished file for every exercise, at the same path |
| `stack/` | The learner's project: the given files plus an untouched copy of `originals/` |
| `checks/` | One check file per exercise, and the sandbox they run in |
| `verifier/stack.py`, `cli/main.py` | The verifier and the command |
| `tools/generate_source.py` | The seeded generator behind `stack/source/` |
| `tests/test_course_walk.py` | Walks all exercises: scaffold fails, solution passes |

**What is left to build:** `lessons/stageN/<id>.md` (and the built `.html`), the drawings, `hints/stageN/<id>.md` (copy the three hints below) and `quiz/stageN.yaml`. CLAUDE.md has the commands.

In the item sections, **Task in short** is a summary for builders. The learner's text is the header of the scaffold. If you change one, change `originals/` and `stack/` together.

## Design decisions

- **One project, one folder.** Everything the learner makes is in `stack/`. It has no path to the course repo, so `ship_repo` can copy it out and it still works.
- **One file per exercise.** The engine finds an exercise by its path and resets by copying one file. Two exercises on one file would check and reset the wrong work.
- **Plain Python for ingestion, not dlt.** The learner sees pages, retries and the upsert, which dlt hides. The ingestion course teaches dlt; the lesson `upserts` links to it.
- **Natural keys, no surrogate keys, no snapshots.** The app's ids never change. The modeling course covers the rest.
- **No clock.** All dates are in the first quarter of 2020, and the DAG gets its day from `{{ ds }}`. Nothing calls `today()`. `_loaded_at` and the run log use the real time, and no check compares their values.
- **The DAG runs the same three steps as `run_daily.py`,** through `python -m pipeline.steps`. The only orchestration logic in Airflow is schedule, order and retries. Run from the command line, the `transform` step writes the row in `ops.pipeline_runs`, so the dashboard also counts days loaded by Airflow. A day whose `ingest` or `load` failed has no row there; Airflow shows that failure.
- **The DAG has an `end_date`** (given). The API has no data after 2020-03-31, and without it a real scheduler would load empty days.
- **`indirect_selection: cautious`** in `dbt_project.yml`. Without it, `dbt build --select +fct_bookings` in Stage 4 also runs the Stage 5 test, which reads a table that does not exist yet, and fails.
- **Revenue** is `amount` of bookings with status `paid`, counted on the day of `paid_at`. A refund removes the booking from the total, so an old day can go down.

## Story and dataset

The company and the people are those of the analytics-stack comic: a homestay app in Hanoi; Linh (founder), Tuan (engineer), An (analyst), Hoa (marketing), Bao (sales). User 5 books listing 2 in row 44 on 2020-01-04, the sheet has `Hanio` and `12,5`, and revenue is 1.20M (paid) against 1.35M (paid and pending). Amounts are in US dollars.

`uv run python tools/generate_source.py` writes `stack/source/`. It uses `random.Random(44)` and no clock, so it writes the same bytes every time. The files are committed; learners never run it.

| File | Rows | Columns |
|---|---|---|
| `listings.csv` | 120 | listing_id, listing_name, city, nightly_price, listed_on |
| `users.csv` | 1,500 | user_id, username, country, signed_up_on |
| `city_sheet.csv` (`;`) | 6 | city, region, commission_pct. Hanoi twice, `Hanio` once, ` Saigon` with a space, decimal commas |
| `booking_events.csv` | 11,787 | booking_id, user_id, listing_id, check_in, nights, amount, status, created_at, paid_at, updated_at. One row per change. Only the API reads it |

Final state of the quarter (2020-01-01 to 2020-03-31, 91 days):

| Status | Bookings | Amount |
|---|---|---|
| paid | 4,779 | 1,200,000.00 |
| pending | 608 | 150,000.00 |
| cancelled | 395 | 87,168.00 |
| refunded | 277 | 62,460.00 |
| all | 6,059 | 1,499,628.00 |

| City | Listings | Paid revenue | | Month | Paid revenue |
|---|---|---|---|---|---|
| Hanoi | 46 | 461,677.32 (1,861 bookings) | | January | 170,307.84 |
| Saigon | 34 | 350,254.60 | | February | 387,342.24 |
| Da Nang | 25 | 230,356.22 | | March | 642,349.92 |
| Hoi An | 15 | 157,711.86 | | | |

Bookings created on 1 to 7 January: 14, 14, 14, 14, 15, 16, 18 (105). Booking 44 is pending on 4 January and paid on 5 January at 10:03:49 UTC.

**The API** (`stack/source_api/server.py`, standard library only) listens on 127.0.0.1:8765. `GET /v1/bookings?updated_from=&updated_to=&page=` returns the bookings that changed in the window, each once, as they looked at the end of it, 10 per page, with `page`, `total_pages`, `total`, `next_page` and `data`. 2020-01-04 has 17 on 2 pages, 2020-01-09 has 26, 2020-03-31 has 183 on 19. `--fail-first N` answers 503 to the first N requests for each address. Bad parameters give 400.

**Tables in DuckDB** (`stack/warehouse/homestay.duckdb`): `raw.listings`, `raw.users`, `raw.city_sheet`, `raw.bookings` (primary key `booking_id`), `ops.pipeline_runs`, and in `analytics` the views `stg_listings`, `stg_users`, `stg_cities`, `stg_bookings` and the tables `dim_listings` (120), `dim_users` (1,500), `dim_dates` (91), `fct_bookings` (one per booking), `mart_daily_revenue` (364).

## Versions

Checked on PyPI on 2026-12-22, installed together and run on macOS (arm64) with Python 3.12.14. The pins are in `pyproject.toml` and `stack/requirements.txt`; keep them equal. `uv.lock` is committed and learners install with `uv sync`.

| Package | Version | Note |
|---|---|---|
| Python | 3.12 | `.python-version` and `requires-python`. Airflow 3.4.1 excludes 3.15 |
| duckdb | 2.0.1 | |
| dbt-core / dbt-duckdb | 1.12.8 / 1.12.0 | Generic tests take their settings under `arguments:` |
| apache-airflow | 3.4.1 | `from airflow.sdk import DAG`; `BashOperator` is in `airflow.providers.standard.operators.bash` |
| streamlit | 1.69.0 | Tested with `streamlit.testing.v1.AppTest` |
| requests / pytest / ruff | 2.34.2 / 9.2.0 / 0.17.8 | `stack/ruff.toml` selects E4, E7, E9 and F; ruff's own defaults are stricter |
| actions/checkout | v7 | |
| astral-sh/setup-uv | v10.4.2 | Newer than v7 there is no moving major tag, so the full version is needed |

The environment is about 825 MB, most of it Airflow and its dependencies.

Facts that differ from older versions, all seen in a run:

- `DagBag` is in `airflow.dag_processing.dagbag`, has no `include_examples` argument, and needs no database.
- `schedule="@daily"` becomes a `CronTriggerTimetable` with a zero-length interval, so `ds` is the day the run starts. `CronDataIntervalTimetable` gives the 24 hours before the run.
- `cast('...Z' as timestamp)` keeps the UTC time. `timestamptz` shows it in the session's zone, which moves late bookings to the next day in Hanoi.
- A DuckDB file has one writer or many readers, never both, across processes. An open `connect(read_only=True)` blocks the pipeline. The dashboard opens and closes the file for every query for this reason.
- `uv run python dags/homestay_daily.py` prints a locale warning on a computer without `LANG`, and that is harmless. Importing Airflow creates an empty folder `~/airflow/logs`; say so in `airflow_minimum`.
- On its first start, Streamlit asks for an email address in the terminal and waits. `stack/.streamlit/config.toml` (given) turns that off, together with usage statistics.
- `airflow dags test homestay_daily 2020-01-08` ran all three tasks with success, after `airflow db migrate` and with `AIRFLOW__CORE__DAGS_FOLDER` set to `stack/dags`. It logs a `MissingGreenlet` traceback when it closes its SQLite connection, after the run has succeeded. Mention it in the optional part of `airflow_minimum`.

## Prerequisites

The `requires:` block in `curriculum.yaml`: Python 3.12, uv, git, curl, and the ports 8765 (API) and 8501 (Streamlit). No Docker and no account. `ship_repo` needs `user.name` and `user.email` in git, which the terminal course sets up. The network is needed only for `uv sync` and for the optional push to GitHub.

## Verifier

One class, `StackVerifier` (`verifier/stack.py`), registered as `stack`. All 40 exercises use it.

1. It parses the file: Python with `ast`, YAML with PyYAML. SQL is parsed by DuckDB when the check runs it.
2. It runs the item's `test:` file with pytest, with a limit of 300 seconds, and stops the whole process group when that is over (a `fetch_day` that never ends, for example).
3. Each pytest test is one line for the learner: the function name in plain words, and the message of the failed `need(...)`.

`checks/conftest.py` builds the sandbox: a temporary copy of `stack/`, with all of `solutions/` laid over it, and then the learner's one file. It has its own warehouse, API (free port) and `AIRFLOW_HOME`. So a check judges one file, and a skipped or broken earlier exercise does not fail it. `seed_raw()` fills the raw tables straight from the source files, without the learner's pipeline.

Checkpoints use the learner's own files and warehouse (the `mine` fixture), opened read-only. A missing or locked file gives a message that says what to do. The expected answers are worked out from the learner's own raw tables, so loading more days later never breaks an earlier checkpoint. Only Checkpoints 6 and 8 need exact totals, and they need the whole quarter.

Four checks test the learner's tests: `star_tests` and `revenue_matches_raw` break the data, `dag_test` and `pipeline_tests` break the code, and the learner's test has to notice.

`tests/test_course_walk.py` proves for all 40 exercises, in order, that the untouched scaffold fails and the solution passes, and that the commands in the checkpoint instructions work while later exercises are still unfinished. `tests/test_wrong_answers.py` keeps the wrong answers that once passed a check. Together they take about 10 minutes. Run them after every change to `originals/`, `solutions/`, `checks/` or `stack/`.

## Engine

The course runs on `learn_engine`, pinned to the tag `v0.1.2` in `pyproject.toml`. To use a newer tag, change it there, run `uv lock` and run the walk.

- Do not copy the engine template's `tests/test_engine_smoke.py`: it expects exercises under `exercises/`. `tests/test_course_walk.py` replaces it.
- `reset` and `x` copy `originals/` back. They do not delete `stack/warehouse/`. The learner can delete that folder by hand; every command creates it again.
- The engine's `skip_note` tells the learner to copy a skipped file from `solutions/`. Without it, the next checkpoint cannot pass.
- `stack/` is tracked by the course repo, so learners see their work in `git status` there. Lesson `stack_tour` says not to commit in the course folder; the project gets its own repo in Stage 9.

## Public links

Lessons may link only to `https://github.com/marks-mentorships/` plus a public repo. On 2026-12-22 those are `learn_terminal`, `learn_git_github`, `learn_snowflake`, `learn_ai_agents` and `learn_engine`. Name other courses (SQL, Python, Docker, ingestion, data modeling, dashboards) without a link until their repos are public.

## Stages

| Stage | Lessons | Exercises | Items |
|---|---|---|---|
| 0 Setup and orientation | 2 | 2 | 4 |
| 1 Load the files | 2 | 4 | 6 |
| 2 Ingest bookings from the API | 2 | 6 | 8 |
| 3 Staging models with dbt | 2 | 6 | 8 |
| 4 The star schema | 2 | 4 | 6 |
| 5 Tests and one revenue number | 2 | 4 | 6 |
| 6 The daily run | 2 | 4 | 6 |
| 7 Schedule it with Airflow | 2 | 3 | 5 |
| 8 The dashboard | 2 | 4 | 6 |
| 9 CI and ship | 2 | 3 | 5 |
| Total | 20 | 40 | 60 |

## Stage 0: Setup and orientation

### `welcome` (lesson): What you will build

`lessons/stage0/welcome.md`

**Goal:** The learner can say what the finished project does and which question it answers.

**Sections:** The company (a homestay app in Hanoi: guests book listings, every booking is a row) · The question (Linh asks "what was our revenue this quarter?" and gets 1.20M from marketing and 1.35M from sales) · What you will build (the seven parts, one line each) · What you need to know first (terminal, git, basic SQL, basic Python; links to the public courses) · How long it takes and what you keep (your own repo at the end).

**Diagram:** The whole stack from left to right: booking API and three files, `raw`, staging, star schema, `mart_daily_revenue`, dashboard, with Airflow drawn above as the clock. Highlight the mart.

**Worked example:** Booking 44: user 5 books listing 2 on 2020-01-04 and pays on 2020-01-05. Follow it through every box.

### `stack_tour` (lesson): A tour of the stack folder

`lessons/stage0/stack_tour.md`

**Goal:** The learner can find a file in `stack/`, run a command in the right folder and read a failed check.

**Sections:** Three tabs (the course, your work in `~/learn_capstone/stack`, the API) · The folders of `stack/` (table: folder, what is in it, which stage) · Given files and your files ("Given: you do not edit this file" in the header; the task is in the header of every other file) · `uv run` finds the course environment from inside `stack/` · The two kinds of check (an exercise check uses a temporary copy with finished versions of your other files; a checkpoint uses your real files and your real warehouse) · Skipping (copy the finished file from `solutions/` to the same path in `stack/`, or the next checkpoint cannot pass) · Environment variables with a default, for `configure_stack` · What JSON looks like and how to call an API with `curl`, for `meet_the_api`.

**Diagram:** The folder tree of `stack/` next to the stage numbers. Highlight `warehouse/homestay.duckdb` as the file everything reads and writes.

**Worked example:** `os.environ.get("NAME", "default")` run twice in the terminal, once with `NAME=x` in front of the command.

### `configure_stack` (exercise): Configure the stack

Task and scaffold: [`originals/pipeline/config.py`](originals/pipeline/config.py) · Solution: [`solutions/pipeline/config.py`](solutions/pipeline/config.py) · Check: [`checks/test_configure_stack.py`](checks/test_configure_stack.py) · Read first: `stack_tour`

**Goal:** Read settings from environment variables with a default, so code and tests can use different warehouses.

**Task in short:** Make `DB_PATH` and `API_URL` follow `HOMESTAY_DB` and `HOMESTAY_API`, with the given defaults.

**Solution outline:** `Path(os.environ.get("HOMESTAY_DB", STACK_DIR / "warehouse" / "homestay.duckdb"))` and `os.environ.get("HOMESTAY_API", "http://127.0.0.1:8765")`.

**Check:** Runs the module in a new process without the variables (exact defaults) and with both set (they win, and `DB_PATH` is still a `Path`).

**Why the scaffold fails:** Its path is a bare `homestay.duckdb`, its port is 8000, and it ignores the variables.

**Hints:**
1. `os.environ` works like a dict of the variables your terminal passed in. A dict has a method that returns a default when the key is missing.
2. `os.environ.get("HOMESTAY_API", "...")` gives the variable or the default. The variable is always text, so the path needs `Path(...)` around the whole thing.
3. `DB_PATH = Path(os.environ.get("HOMESTAY_DB", STACK_DIR / "warehouse" / "homestay.duckdb"))`. Write `API_URL` the same way, without `Path`.

### `meet_the_api` (exercise): Meet the booking API

Task and scaffold: [`originals/checkpoints/stage0_api.yml`](originals/checkpoints/stage0_api.yml) · Solution: [`solutions/checkpoints/stage0_api.yml`](solutions/checkpoints/stage0_api.yml) · Check: [`checks/test_meet_the_api.py`](checks/test_meet_the_api.py) · Read first: `stack_tour`

**Goal:** Call the API by hand and read its answer before writing code against it.

**Task in short:** Start the API, call `/health` and `/v1/bookings` for 2020-01-04 with `curl`, and write six values into the YAML file.

**Solution outline:** `ok`, 17, 2, user 5, listing 2, `pending`.

**Check:** Compares each value; one result per value. Numbers must be numbers, not text.

**Why the scaffold fails:** Every value is `null`.

**Hints:**
1. The API tab must stay open. If `curl` says `Connection refused`, the API is not running.
2. `total` and `total_pages` are at the top of the answer, above `data`. The list is in `data`, ordered by `booking_id`: look for booking 44 there.
3. Search the answer for `"booking_id": 44`. It is on page 1. Copy `user_id`, `listing_id` and `status` from that block. The status is the one at the end of 4 January, before the guest paid.

### Quiz topics for Stage 0

- What the stack folder holds and what the course folder holds
- Which of two values `os.environ.get(name, default)` returns, with and without the variable
- Why tests need a different warehouse from yours
- What an exercise check copies, and what a checkpoint reads
- What to do after skipping an exercise
- Reading `total`, `total_pages` and `data` in an API answer
- `Connection refused` from `curl`: what it means

## Stage 1: Load the files

### `raw_layer` (lesson): The raw layer

`lessons/stage1/raw_layer.md`

**Goal:** The learner can explain why data is first stored exactly as it arrived.

**Sections:** DuckDB is one file, opened from Python · Schemas in our file (`raw`, `analytics`, `ops`) · Load first, clean later (ELT) · Why every raw column is text (`12,5` survives; a guessed type can fail or change a value) · `_loaded_at` · Files change shape: check the header first · `?` parameters, and why a table name cannot be one.

**Diagram:** `city_sheet.csv` on the left, `raw.city_sheet` on the right with the same six rows, `Hanio` and `12,5` included, plus `_loaded_at`. Highlight `12,5` on both sides.

**Worked example:** `select try_cast('12,5' as decimal(4, 1))` returns `NULL`: a typed load would have lost the value or stopped.

### `load_files` (exercise): Load a CSV file into the raw layer

Task and scaffold: [`originals/pipeline/load_files.py`](originals/pipeline/load_files.py) · Solution: [`solutions/pipeline/load_files.py`](solutions/pipeline/load_files.py) · Check: [`checks/test_load_files.py`](checks/test_load_files.py) · Read first: `raw_layer`

**Goal:** Load any CSV file into a raw table, as text, with a load time.

**Task in short:** Finish `load_csv(con, path, table, delimiter)`.

**Solution outline:** `create or replace table raw.{table} as select *, current_timestamp as _loaded_at from read_csv(?, delim = ?, header = true, all_varchar = true)`, then `select count(*)`.

**Check:** Loads files into a temporary warehouse: returns 120 for the listings, every column except `_loaded_at` is `VARCHAR`, `_loaded_at` is filled, and a second load with another file and delimiter replaces the table.

**Why the scaffold fails:** It returns 0, lets DuckDB guess the types, and has no `_loaded_at`.

**Hints:**
1. Three things are missing: an option of `read_csv`, one more column in the `select`, and the real row count.
2. The option is `all_varchar = true`. The column is `current_timestamp as _loaded_at`. The count needs a second query on the table you just made.
3. End with `return con.execute(f"select count(*) from raw.{table}").fetchone()[0]`. `fetchone()` returns a tuple, and `[0]` takes the number out of it.

### `check_columns` (exercise): Stop when a file has changed shape

Task and scaffold: [`originals/pipeline/check_columns.py`](originals/pipeline/check_columns.py) · Solution: [`solutions/pipeline/check_columns.py`](solutions/pipeline/check_columns.py) · Check: [`checks/test_check_columns.py`](checks/test_check_columns.py) · Read first: `raw_layer`

**Goal:** Stop a load when a file's columns are not the expected ones.

**Task in short:** Finish `check_columns(path, expected, delimiter)`: raise `ValueError` that names every missing and unexpected column.

**Solution outline:** Two list comprehensions, `missing` and `extra`, then one `raise` when either is not empty.

**Check:** The right columns pass in any order. A missing column and a renamed column each raise `ValueError` with the column's name in the message.

**Why the scaffold fails:** It reads the header and never compares it.

**Hints:**
1. You need two lists: the names in `expected` that are not in `found`, and the names in `found` that are not in `expected`.
2. `missing = [c for c in expected if c not in found]`. Write `extra` the other way round. Raise only when one of them has something in it.
3. `if missing or extra: raise ValueError(f"{path.name}: missing columns {missing}, unexpected columns {extra}")`

### `safe_reloads` (lesson): Loading again without breaking anything

`lessons/stage1/safe_reloads.md`

**Goal:** The learner can explain what makes a load safe to repeat and what a transaction adds.

**Sections:** Runs fail halfway, and somebody runs them again · Snapshot files: replace the whole table · Half-updated is worse than old · Transactions: `begin`, `commit`, `rollback`. In DuckDB, `create or replace table` can be rolled back too · An empty file is a failure, not zero listings · Raise errors, do not print them.

**Diagram:** Two timelines of the same broken load. Without a transaction: listings new, users new, sheet old. With one: all three old. Highlight the mixed state.

**Worked example:** `begin`, `delete from t`, `select count(*)` gives 0, `rollback`, `select count(*)` gives the old number.

### `load_snapshots` (exercise): Load all three files, or none of them

Task and scaffold: [`originals/pipeline/load_snapshots.py`](originals/pipeline/load_snapshots.py) · Solution: [`solutions/pipeline/load_snapshots.py`](solutions/pipeline/load_snapshots.py) · Check: [`checks/test_load_snapshots.py`](checks/test_load_snapshots.py) · Read first: `safe_reloads`

**Goal:** Replace three tables together or not at all.

**Task in short:** Finish `load_snapshots(con, source_dir)`: check columns, load, refuse empty files, all in one transaction.

**Solution outline:** `begin`; the loop inside `try`; on `except Exception`, `rollback` and `raise`; then `commit` and return the counts.

**Check:** A good load returns 120, 1500 and 6 and splits the sheet on semicolons. Then `listings.csv` is cut to 10 rows and the sheet is broken in two ways (column missing, no rows): each must raise `ValueError` and leave `raw.listings` at 120 rows.

**Why the scaffold fails:** It ignores the delimiter, so DuckDB cannot read the sheet, and it has no checks and no transaction.

**Hints:**
1. If DuckDB says it had an error "sniffing" `city_sheet.csv`, it was told the wrong delimiter. Pass `delimiter` on to both functions.
2. Put `con.execute("begin")` before the loop and the loop inside `try:`. In `except Exception:` run `rollback`, then a bare `raise`, so the caller still sees the error.
3. Inside the loop: `check_columns(source_dir / name, columns, delimiter)`, then `counts[table] = load_csv(con, source_dir / name, table, delimiter)`, then `if counts[table] == 0: raise ValueError(f"{name} has no rows")`. After the `try` block: `con.execute("commit")`.

### `checkpoint_files` (exercise): Checkpoint 1: the files are in

Task and scaffold: [`originals/checkpoints/stage1_files.sql`](originals/checkpoints/stage1_files.sql) · Solution: [`solutions/checkpoints/stage1_files.sql`](solutions/checkpoints/stage1_files.sql) · Check: [`checks/test_checkpoint_files.py`](checks/test_checkpoint_files.py) · Read first: `safe_reloads`

**Goal:** Prove that the learner's own warehouse holds the three files.

**Task in short:** Run `pipeline.load_snapshots`, then write a query for listings per city.

**Solution outline:** `select city, count(*) as listings from raw.listings group by city`. Hanoi 46, Saigon 34, Da Nang 25, Hoi An 15.

**Check:** Real warehouse: 120, 1500 and 6 rows, each with `_loaded_at`. The query's rows equal the same count made by the check. Row order and column names do not matter.

**Why the scaffold fails:** There is no query, and before step 1 there is no warehouse file.

**Hints:**
1. If the check says there is no warehouse, step 1 did not run. Run it from the `stack` folder.
2. You want one row per city, so group by the city and count the rows of each group.
3. `select city, count(*) as listings from raw.listings group by city`

### Quiz topics for Stage 1

- Why raw columns are text
- What a guessed type does to `12,5`
- What `_loaded_at` is for
- Why values are passed as `?`
- A renamed column: which error is better, now or later
- What is in the tables after a `rollback`
- Snapshot files: replace or append
- Why an empty file is an error

## Stage 2: Ingest bookings from the API

### `api_windows` (lesson): Pages, windows and retries

`lessons/stage2/api_windows.md`

**Goal:** The learner can explain how to get one day of changes from an API that sends pages and sometimes fails.

**Sections:** Ask for what changed, not for everything (`updated_from` included, `updated_to` not, so two days never overlap) · Pages and `next_page` · Status codes: 2xx, 4xx is your mistake, 5xx is theirs · `requests.get` with `params` and `timeout`, `raise_for_status()` · Retry with a growing wait, only what can get better · Passing a function to a function (`lambda`), for `with_retry` · Check the count against `total`.

**Diagram:** The request for 2020-01-04 as two pages, 10 and 7 bookings, with `next_page` as the arrow from the first to the second and nothing after it. Highlight `total: 17`.

**Worked example:** Start the API with `--fail-first 2` and call the same address three times with `curl -i`: 503, 503, 200.

### `get_page` (exercise): Get one page from the API

Task and scaffold: [`originals/pipeline/api_client.py`](originals/pipeline/api_client.py) · Solution: [`solutions/pipeline/api_client.py`](solutions/pipeline/api_client.py) · Check: [`checks/test_get_page.py`](checks/test_get_page.py) · Read first: `api_windows`

**Goal:** Send one correct request and turn an error answer into a Python error.

**Task in short:** Finish `get_page(day, page, api_url)`.

**Solution outline:** `requests.get(f"{api_url}/v1/bookings", params={...}, timeout=10)`, `raise_for_status()`, `return response.json()`.

**Check:** Against a test API: page 1 and page 2 of 2020-01-04 (total 17), 31 January works (month end), the request goes to `api_url`, page 99 raises `requests.HTTPError`, and the timeout is 10.

**Why the scaffold fails:** It raises `NotImplementedError`.

**Hints:**
1. `requests.get` builds the address for you: give it the part before `?`, and a dict called `params` for the rest.
2. `updated_from` is `day.isoformat()`. `updated_to` is the next day: `(day + timedelta(days=1)).isoformat()`. Without `raise_for_status()`, a 400 looks like a good answer.
3. `response = requests.get(f"{api_url}/v1/bookings", params={"updated_from": ..., "updated_to": ..., "page": page}, timeout=10)`, then `response.raise_for_status()`, then `return response.json()`.

### `retry_requests` (exercise): Retry what is worth retrying

Task and scaffold: [`originals/pipeline/retry.py`](originals/pipeline/retry.py) · Solution: [`solutions/pipeline/retry.py`](solutions/pipeline/retry.py) · Check: [`checks/test_retry_requests.py`](checks/test_retry_requests.py) · Read first: `api_windows`

**Goal:** Retry temporary errors with a growing wait, and nothing else.

**Task in short:** Finish `is_temporary(error)` and `with_retry(call, attempts, base_delay, sleep)`.

**Solution outline:** A `for attempt in range(1, attempts + 1)` loop with `try: return call()`. On `requests.RequestException`, raise if it is the last attempt or not temporary, otherwise `sleep(base_delay * 2 ** (attempt - 1))`.

**Check:** With fake calls and a fake `sleep`: 503, a dropped connection and a timeout succeed on the third try with waits `[0.5, 1.0]`. A 400 is sent once. `attempts=3` means three calls and two waits.

**Why the scaffold fails:** It calls once and never catches anything. The 400 test passes on it, the other four do not.

**Hints:**
1. Use a loop that counts the attempts. A `return` inside `try` leaves the loop as soon as one attempt works.
2. In the `except` block there are two reasons to give up: this was the last attempt, or the error is not temporary. In both cases a bare `raise` sends the error on. Otherwise wait.
3. `except requests.RequestException as error:` then `if attempt == attempts or not is_temporary(error): raise` then `sleep(base_delay * 2 ** (attempt - 1))`. In `is_temporary`, test the two connection errors with `isinstance(error, (A, B))`, and for `requests.HTTPError` return `error.response.status_code >= 500`.

### `fetch_day` (exercise): Fetch every page of a day

Task and scaffold: [`originals/pipeline/fetch_day.py`](originals/pipeline/fetch_day.py) · Solution: [`solutions/pipeline/fetch_day.py`](solutions/pipeline/fetch_day.py) · Check: [`checks/test_fetch_day.py`](checks/test_fetch_day.py) · Read first: `api_windows`

**Goal:** Follow `next_page` to the end and prove nothing is missing.

**Task in short:** Finish `fetch_day(day, api_url)`.

**Solution outline:** `while page is not None:` get the page through `with_retry`, extend the list, set `page = body["next_page"]`. After the loop, compare `len(rows)` with `body["total"]`.

**Check:** 2020-03-31 returns 183 different bookings from 19 pages. A day on another `api_url` works. An API that answers 503 once per address still gives 17 rows for 2020-01-04. A faked answer with 1 row and `total` 2 raises `ValueError`.

**Why the scaffold fails:** It returns the first page only: 10 rows.

**Hints:**
1. You do not know the number of pages before you start. Loop until the API says there is no next page.
2. Start with `rows = []` and `page = 1`. In the loop, add the page's rows with `rows.extend(body["data"])` and move on with `page = body["next_page"]`. If the loop never ends, that last line is missing.
3. `while page is not None:` then `body = with_retry(lambda: get_page(day, page, api_url))`, the two lines from hint 2, and after the loop `if len(rows) != body["total"]: raise ValueError(...)`, then `return rows`.

### `upserts` (lesson): Rows that change: the upsert

`lessons/stage2/upserts.md`

**Goal:** The learner can explain what an upsert does and why it needs a guard against old versions.

**Sections:** Bookings change (table of booking 44 on 4 and 5 January) · Append gives two rows for one booking; replace-all needs the whole history every day · Upsert: insert or update by key · `on conflict ... do update` line by line, `excluded` · The guard: loading 4 January again must not undo 5 January · Safe to repeat: the word is **idempotent** · Fetch first, then open the warehouse: DuckDB lets one program write at a time.

**Diagram:** `raw.bookings` before and after the 5 January load: row 44 changes from pending to paid, two new rows appear (the drawing shows two; the 5 January load adds 20 bookings after 4 January). A crossed-out arrow shows the old version arriving again. Highlight row 44.

**Worked example:** A three-column table with one row, an upsert with an older `updated_at` (nothing changes) and one with a newer (the row changes).

### `upsert_bookings` (exercise): Upsert the bookings

Task and scaffold: [`originals/pipeline/upsert_bookings.py`](originals/pipeline/upsert_bookings.py) · Solution: [`solutions/pipeline/upsert_bookings.py`](solutions/pipeline/upsert_bookings.py) · Check: [`checks/test_upsert_bookings.py`](checks/test_upsert_bookings.py) · Read first: `upserts`

**Goal:** Keep one row per booking, always its latest version.

**Task in short:** Replace `do nothing` in the `UPSERT` statement.

**Solution outline:** `do update set` for the nine other columns and `_loaded_at`, all from `excluded`, then `where excluded.updated_at >= bookings.updated_at`.

**Check:** New rows are inserted unchanged. A newer version replaces every column (the test changes `check_in`, `nights` and `amount` too, so a forgotten column is named). `_loaded_at` moves. A bare `current_timestamp` after `do update set` is a binder error in DuckDB, so it fails with a message that names `excluded._loaded_at`; `now()` passes. An older version changes nothing.

**Why the scaffold fails:** `do nothing` keeps the first version for ever.

**Hints:**
1. `do nothing` ignores every later version. You want `do update set`, with one line per column.
2. Each line looks like `status = excluded.status`. List all columns except `booking_id`, and `_loaded_at` too: `excluded._loaded_at` is the time of this load. The check names any column you forgot.
3. After the last column, without a comma: `where excluded.updated_at >= bookings.updated_at`. This is what stops 4 January from undoing 5 January.

### `ingest_bookings` (exercise): Ingest one day of bookings

Task and scaffold: [`originals/pipeline/ingest_bookings.py`](originals/pipeline/ingest_bookings.py) · Solution: [`solutions/pipeline/ingest_bookings.py`](solutions/pipeline/ingest_bookings.py) · Check: [`checks/test_ingest_bookings.py`](checks/test_ingest_bookings.py) · Read first: `upserts`

**Goal:** Join fetching and saving into one command that is safe to run again.

**Task in short:** Finish `ingest_day(day, api_url)`.

**Solution outline:** `rows = fetch_day(day, api_url)`; `with connect() as con:` `begin`, `upsert_bookings(con, rows)`, `commit`; `return len(rows)`.

**Check:** The command for 2020-01-04 prints 17 and saves 17 rows. Days 4, 5, 4 leave booking 44 paid. The fetch happens before the warehouse is opened. An upsert that breaks after 5 rows leaves nothing of that day behind.

**Why the scaffold fails:** It raises `NotImplementedError`.

**Hints:**
1. Four steps, in this order: fetch, open, save, count. You already wrote the first and the third.
2. `with connect() as con:` closes the warehouse for you. A `begin` that never reaches `commit` is undone when the connection closes.
3. `rows = fetch_day(day, api_url)`, then inside the `with` block `con.execute("begin")`, `upsert_bookings(con, rows)`, `con.execute("commit")`. Return `len(rows)` after it.

### `checkpoint_bookings` (exercise): Checkpoint 2: the first week is in

Task and scaffold: [`originals/checkpoints/stage2_bookings.sql`](originals/checkpoints/stage2_bookings.sql) · Solution: [`solutions/checkpoints/stage2_bookings.sql`](solutions/checkpoints/stage2_bookings.sql) · Check: [`checks/test_checkpoint_bookings.py`](checks/test_checkpoint_bookings.py) · Read first: `upserts`

**Goal:** Prove that a week of bookings is in the learner's warehouse, one row each.

**Task in short:** Load 1 to 7 January, then count the bookings created on each day.

**Solution outline:** `select substr(created_at, 1, 10), count(*) from raw.bookings where created_at < '2020-01-08' group by 1`. Answers: 14, 14, 14, 14, 15, 16, 18.

**Check:** Real warehouse: all 105 bookings created before 8 January are there, no `booking_id` twice, booking 44 is no longer pending. The query equals the check's own count. All three stay true when more days are loaded later.

**Why the scaffold fails:** There is no query.

**Hints:**
1. `created_at` is text. The first ten characters are the day.
2. `substr(created_at, 1, 10)` cuts out the day. Text in this format sorts like time, so `created_at < '2020-01-08'` works.
3. `select substr(created_at, 1, 10) as created_day, count(*) as bookings from raw.bookings where created_at < '2020-01-08' group by created_day`

### Quiz topics for Stage 2

- `updated_from` included, `updated_to` not: which days a window covers
- When to stop asking for pages
- Retry or not: 400, 503, a dropped connection, a timeout
- The waits for a base delay of 0.5 seconds and four attempts
- What `excluded` means
- What the `updated_at` guard protects against
- What **idempotent** means, with an example
- Why the fetch comes before opening the warehouse

## Stage 3: Staging models with dbt

### `dbt_minimum` (lesson): The dbt you need for this project

`lessons/stage3/dbt_minimum.md`

**Goal:** The learner can say what dbt does with a `select` and run it for one model.

**Sections:** A model is a `select` in a file; dbt wraps it in `create view` or `create table` · The files (`dbt_project.yml`, `profiles.yml`, `models/`, `tests/`) · Run dbt from `stack/transform` · `source()` for tables dbt did not build, `ref()` for models: this is how dbt knows the order · Views for staging, tables for marts · `dbt debug`, `dbt ls`, `dbt run`, `dbt test`, `dbt build` · `--select name`, and `+name` for a model and everything before it · Until the last model is finished, always use `--select`.

**Diagram:** The project's graph: four sources, four staging models, four star tables, the mart. Highlight one path, `raw.bookings` to `stg_bookings` to `fct_bookings` to `mart_daily_revenue`.

**Worked example:** `stg_users.sql`, `uv run dbt build --select stg_users`, and the SQL dbt really ran, from `transform/target/run/`.

### `dbt_profile` (exercise): Connect dbt to the warehouse

Task and scaffold: [`originals/transform/profiles.yml`](originals/transform/profiles.yml) · Solution: [`solutions/transform/profiles.yml`](solutions/transform/profiles.yml) · Check: [`checks/test_dbt_profile.py`](checks/test_dbt_profile.py) · Read first: `dbt_minimum`

**Goal:** Point dbt at the same warehouse file the pipeline writes.

**Task in short:** Fill in path and schema of the `dev` output in `profiles.yml`.

**Solution outline:** `path: "{{ env_var('HOMESTAY_DB', '../warehouse/homestay.duckdb') }}"`, `schema: analytics`.

**Check:** `dbt debug` passes. With `HOMESTAY_DB` set, `stg_users` lands in the schema `analytics` of that file. Without it, dbt opens `../warehouse/homestay.duckdb`.

**Why the scaffold fails:** Its path is `:memory:`, which has no raw tables and is gone after the run.

**Hints:**
1. `:memory:` is a database that disappears when dbt ends. dbt needs the file your pipeline fills.
2. `env_var` takes two values: the name of the variable and a default. The whole `{{ ... }}` needs double quotes around it in YAML, so use single quotes inside.
3. `path: "{{ env_var('HOMESTAY_DB', '../warehouse/homestay.duckdb') }}"` and `schema: analytics`

### `declare_sources` (exercise): Declare the raw tables as sources

Task and scaffold: [`originals/transform/models/staging/_sources.yml`](originals/transform/models/staging/_sources.yml) · Solution: [`solutions/transform/models/staging/_sources.yml`](solutions/transform/models/staging/_sources.yml) · Check: [`checks/test_declare_sources.py`](checks/test_declare_sources.py) · Read first: `dbt_minimum`

**Goal:** Tell dbt about the raw tables, so models can use `source()`.

**Task in short:** Add `users`, `city_sheet` and `bookings` to the source `raw`.

**Solution outline:** Four `- name:` entries under `tables:`.

**Check:** `dbt ls` finds the four sources, and `dbt build --select staging` runs on them.

**Why the scaffold fails:** Three tables are missing, and `stg_users` already names one of them, so dbt cannot even read the project.

**Hints:**
1. dbt's error names a source that was not found. Compare that name with the list in the file.
2. Each table is one line, `- name: users`, lined up exactly under `- name: listings`.
3. Under `tables:` you need four lines: `listings`, `users`, `city_sheet` and `bookings`, each written `- name: ...`.

### `staging_rules` (lesson): What a staging model does

`lessons/stage3/staging_rules.md`

**Goal:** The learner can decide what belongs in a staging model and what does not.

**Sections:** One staging model per raw table: name, type, clean, nothing else · No joins and no business rules here · Money is `decimal`: as `double`, our paid amounts add up to 1200000.0000000324 · Time is UTC: `timestamp` against `timestamptz`, and booking times that move to the next day in Hanoi · Sheets kept by hand: trim, fix, `replace` the comma, remove duplicates with `distinct` · Clean first, then `distinct`: `Hanio` and `Hanoi` only become duplicates after the fix.

**Diagram:** The six rows of `raw.city_sheet` on the left and the four rows of `stg_cities` on the right, with lines that show which rows merge. Highlight the three rows that become Hanoi.

**Worked example:** `cast('2020-01-04T23:03:49Z' as timestamp)` and the same with `timestamptz`, both cast to `date`, in a session set to `Asia/Ho_Chi_Minh`: 4 January and 5 January.

### `stg_listings` (exercise): stg_listings: text to types

Task and scaffold: [`originals/transform/models/staging/stg_listings.sql`](originals/transform/models/staging/stg_listings.sql) · Solution: [`solutions/transform/models/staging/stg_listings.sql`](solutions/transform/models/staging/stg_listings.sql) · Check: [`checks/test_stg_listings.py`](checks/test_stg_listings.py) · Read first: `staging_rules`

**Goal:** Give every listing column its real type.

**Task in short:** Select five columns with the types in the header.

**Solution outline:** `cast(... as integer)`, `cast(... as decimal(12, 2))`, `cast(... as date)`, the text columns as they are.

**Check:** Exact column names, order and types, and 120 rows with 120 different ids.

**Why the scaffold fails:** `select *` returns text and `_loaded_at`.

**Hints:**
1. Open `stg_users.sql`. This model has the same shape with other columns.
2. `cast(listing_id as integer) as listing_id`. Name the columns one by one instead of `*`, and leave `_loaded_at` out.
3. The two other casts are `cast(nightly_price as decimal(12, 2)) as nightly_price` and `cast(listed_on as date) as listed_on`. `listing_name` and `city` need no cast.

### `stg_cities` (exercise): stg_cities: clean a hand-made sheet

Task and scaffold: [`originals/transform/models/staging/stg_cities.sql`](originals/transform/models/staging/stg_cities.sql) · Solution: [`solutions/transform/models/staging/stg_cities.sql`](solutions/transform/models/staging/stg_cities.sql) · Check: [`checks/test_stg_cities.py`](checks/test_stg_cities.py) · Read first: `staging_rules`

**Goal:** Turn a sheet kept by hand into one clean row per city.

**Task in short:** Fix the typo, the space and the decimal commas, and return each city once.

DuckDB guesses VARCHAR for `commission_pct`, so a guessed load keeps `12,5`. Only an explicit numeric type or cast loses it or stops.

**Solution outline:** `select distinct` over `case trim(city) when 'Hanio' then 'Hanoi' else trim(city) end`, `region`, and `cast(replace(commission_pct, ',', '.') as decimal(4, 1))`.

**Check:** Four cities with the right names, the type `DECIMAL(4,1)`, the percentages 12.5, 11.0, 10.0 and 9.5, and the right regions.

**Why the scaffold fails:** It passes the six raw rows through.

**Hints:**
1. Fix the values first. The three Hanoi rows are only equal after the typo and the comma are gone, and then you can remove duplicates.
2. `trim()` removes spaces, `replace(commission_pct, ',', '.')` fixes the comma, and `case ... when 'Hanio' then 'Hanoi'` fixes the typo. `select distinct` drops equal rows.
3. `select distinct case trim(city) when 'Hanio' then 'Hanoi' else trim(city) end as city, region, cast(replace(commission_pct, ',', '.') as decimal(4, 1)) as commission_pct from ...`

### `stg_bookings` (exercise): stg_bookings: money and time

Task and scaffold: [`originals/transform/models/staging/stg_bookings.sql`](originals/transform/models/staging/stg_bookings.sql) · Solution: [`solutions/transform/models/staging/stg_bookings.sql`](solutions/transform/models/staging/stg_bookings.sql) · Check: [`checks/test_stg_bookings.py`](checks/test_stg_bookings.py) · Read first: `staging_rules`

**Goal:** Cast money and time without changing what they mean.

**Task in short:** Cast one date, one amount and three times; keep the other columns.

**Solution outline:** `cast(... as date)`, `cast(... as decimal(12, 2))`, three `cast(... as timestamp)`.

**Check:** Exact types, no extra columns, 6059 rows, 5056 of them with `paid_at`, and booking 44 created at 2020-01-04 10:03:49.

**Why the scaffold fails:** Five columns are still text.

**Hints:**
1. Only five of the ten columns need a cast. The header says which.
2. Read the type names in the header again. `double` and `timestamptz` run without an error and are both wrong here.
3. `cast(check_in as date) as check_in`, `cast(amount as decimal(12, 2)) as amount`, and `cast(created_at as timestamp) as created_at`. The other two times work the same way.

### `checkpoint_staging` (exercise): Checkpoint 3: staging is built

Task and scaffold: [`originals/checkpoints/stage3_staging.sql`](originals/checkpoints/stage3_staging.sql) · Solution: [`solutions/checkpoints/stage3_staging.sql`](solutions/checkpoints/stage3_staging.sql) · Check: [`checks/test_checkpoint_staging.py`](checks/test_checkpoint_staging.py) · Read first: `staging_rules`

**Goal:** Prove that the staging layer exists in the learner's warehouse and joins cleanly.

**Task in short:** Build `staging`, then join listings to cities.

**Solution outline:** Join on `city`, group by `city, commission_pct`, count. Four rows.

**Check:** Real warehouse: 120, 4 and 1500 rows, `stg_bookings` has as many rows as `raw.bookings`, and the query equals the check's own join.

**Why the scaffold fails:** There is no query.

**Hints:**
1. The two tables share one column, the city.
2. `from analytics.stg_listings as l join analytics.stg_cities as c on c.city = l.city`. Every column in the `select` that is not counted must be in the `group by`.
3. `select l.city, c.commission_pct, count(*) as listings from analytics.stg_listings as l join analytics.stg_cities as c on c.city = l.city group by l.city, c.commission_pct`

### Quiz topics for Stage 3

- `source()` and `ref()`
- What `+` in `--select +name` adds
- A view or a table: what each stores
- `decimal` or `double` for money
- `timestamp` or `timestamptz` for a booking at 23:00 UTC
- Why `distinct` comes after the fixes
- What does not belong in a staging model
- What `env_var` with a default returns

## Stage 4: The star schema

### `grain_and_star` (lesson): Grain, facts and dimensions

`lessons/stage4/grain_and_star.md`

**Goal:** The learner can name the grain of a table and sort columns into facts and dimensions.

**Sections:** Grain: what one row is. Write it down first · Facts are events with numbers (bookings), dimensions describe them (listings, users, dates) · Why a star: one join from the fact to any question · A date table, for days on which nothing happened · Our keys come from the app and never change, so we use them as they are. The data modeling course explains when to make your own · Dimensions join to facts later, not inside `fct_bookings`.

**Diagram:** `fct_bookings` in the middle with its columns, `dim_listings`, `dim_users` and `dim_dates` around it, each arrow labelled with the key. Highlight "one row = one booking".

**Worked example:** "How many nights were booked in Hoi An?" as one join and one `sum`.

### `dim_listings` (exercise): dim_listings

Task and scaffold: [`originals/transform/models/marts/dim_listings.sql`](originals/transform/models/marts/dim_listings.sql) · Solution: [`solutions/transform/models/marts/dim_listings.sql`](solutions/transform/models/marts/dim_listings.sql) · Check: [`checks/test_dim_listings.py`](checks/test_dim_listings.py) · Read first: `grain_and_star`

**Goal:** Describe a listing in one row, with facts from two sources, without losing a listing.

**Task in short:** Left join `stg_listings` to `stg_cities` and return seven columns.

**Solution outline:** `from {{ ref('stg_listings') }} as l left join {{ ref('stg_cities') }} as c on c.city = l.city`.

**Check:** 120 rows, all seven columns, region and commission filled. Then Hoi An is removed from the raw sheet and the model is built again: still 120 rows.

**Why the scaffold fails:** It has no `region` and no `commission_pct`.

**Hints:**
1. The kind of join decides what happens to a listing whose city is not in the sheet.
2. Give both tables a short name, `l` and `c`, and put it in front of every column: both have a `city`.
3. `from {{ ref('stg_listings') }} as l left join {{ ref('stg_cities') }} as c on c.city = l.city`, and add `c.region` and `c.commission_pct` to the `select`.

### `dim_dates` (exercise): dim_dates

Task and scaffold: [`originals/transform/models/marts/dim_dates.sql`](originals/transform/models/marts/dim_dates.sql) · Solution: [`solutions/transform/models/marts/dim_dates.sql`](solutions/transform/models/marts/dim_dates.sql) · Check: [`checks/test_dim_dates.py`](checks/test_dim_dates.py) · Read first: `grain_and_star`

**Goal:** Make a row for every day, with or without bookings.

**Task in short:** 91 days with month start, day name and a weekend flag.

**Solution outline:** A `with days as (...)` around the scaffold's line, with the end changed to `date '2020-04-01'`. Then `cast(date_trunc('month', date_day) as date)`, `dayname(date_day)`, `isodow(date_day) >= 6`.

**Check:** 91 rows from 2020-01-01 to 2020-03-31, exactly four columns, and the right values for Saturday 29 February and Monday 2 March.

**Why the scaffold fails:** It makes seven days and one column.

**Hints:**
1. `range` leaves its end out, like `range()` in Python. Which end gives you 31 March as the last day?
2. Put the scaffold's `select` into `with days as (...)`, then select from `days` and add the three columns.
3. `cast(date_trunc('month', date_day) as date) as month_start`, `dayname(date_day) as day_name`, `isodow(date_day) >= 6 as is_weekend`. The range ends at `date '2020-04-01'`.

### `fct_bookings` (exercise): fct_bookings

Task and scaffold: [`originals/transform/models/marts/fct_bookings.sql`](originals/transform/models/marts/fct_bookings.sql) · Solution: [`solutions/transform/models/marts/fct_bookings.sql`](solutions/transform/models/marts/fct_bookings.sql) · Check: [`checks/test_fct_bookings.py`](checks/test_fct_bookings.py) · Read first: `grain_and_star`

**Goal:** Build the fact table and write the revenue rule in exactly one place.

**Task in short:** Nine columns from `stg_bookings`, with two dates and `revenue`.

**Solution outline:** `cast(created_at as date)`, `cast(paid_at as date)`, `case when status = 'paid' then amount else 0 end as revenue`.

**Check:** 6059 rows, one per booking. Both dates are `DATE`, and booking 44 is created on 4 and paid on 5 January. Revenue per status is 1200000.00 for paid and 0 for the other three, never empty.

**Why the scaffold fails:** It has no dates, and it counts every status.

**Hints:**
1. Start with the two dates: they are the times from staging, cast to `date`.
2. The rule for `revenue` needs `case when ... then ... else ... end`. Without `else 0`, the other bookings get an empty value.
3. `case when status = 'paid' then amount else 0 end as revenue`, `cast(created_at as date) as created_date`, `cast(paid_at as date) as paid_date`

### `join_traps` (lesson): Joins that change the total

`lessons/stage4/join_traps.md`

**Goal:** The learner can predict when a join changes a total, and check for it.

**Sections:** Fan-out: one row matches two · Lost rows: an inner join and a missing key · What Hanoi three times in the sheet would do: 212 rows in `dim_listings` instead of 120, and Hanoi's revenue times three · Count the rows before and after every join · Fix the dimension, do not hide it with `distinct` on the result.

**Diagram:** One Hanoi listing row, three Hanoi sheet rows, three result rows. Highlight the total that grew.

**Worked example:** The quarter with the fan-out: 1,200,000.00 becomes 2,123,354.64, with no error message.

### `checkpoint_star` (exercise): Checkpoint 4: the star is built

Task and scaffold: [`originals/checkpoints/stage4_star.sql`](originals/checkpoints/stage4_star.sql) · Solution: [`solutions/checkpoints/stage4_star.sql`](solutions/checkpoints/stage4_star.sql) · Check: [`checks/test_checkpoint_star.py`](checks/test_checkpoint_star.py) · Read first: `join_traps`

**Goal:** Prove that the star is built and answers a question with one join.

**Task in short:** Build the star, then bookings and nights per city.

**Solution outline:** `fct_bookings` join `dim_listings` on `listing_id`, group by city, `count(*)`, `sum(nights)`.

**Check:** Real warehouse: 120, 1500 and 91 rows in the dimensions; `fct_bookings` has the row count and the nights of `raw.bookings`; the query equals the check's own answer from the raw tables. The numbers depend on the days loaded, so the check works them out.

**Why the scaffold fails:** There is no query.

**Hints:**
1. The city is in the dimension and the nights are in the fact. `listing_id` is in both.
2. Group by the city. You need one `count(*)` and one `sum`.
3. `select d.city, count(*) as bookings, sum(f.nights) as nights from analytics.fct_bookings as f join analytics.dim_listings as d on d.listing_id = f.listing_id group by d.city`

### Quiz topics for Stage 4

- The grain of a given table
- Fact or dimension: sort five columns
- Why the date table has days without bookings
- Left or inner join when a city is missing from the sheet
- How many rows a join returns when one side has three matches
- Where the revenue rule is written
- `range` and its last day

## Stage 5: Tests and one revenue number

### `data_tests` (lesson): Data tests

`lessons/stage5/data_tests.md`

**Goal:** The learner can choose a data test for a rule and read its result.

**Sections:** A data test is a query that returns bad rows · The four built-in tests, each with the mistake it catches in this project · `unique` alone lets empty values through, so keys need `not_null` too · `dbt build` runs a model's tests before it builds what depends on the model, and skips that if a test fails · Tests on data and tests on code (Stage 9) answer different questions · `data_tests:` and `arguments:` in YAML.

**Diagram:** `raw` to staging to star to mart, with a gate after the star. A bad row stops at the gate and the mart keeps yesterday's numbers. Highlight the gate.

**Worked example:** A booking with the status `payed`: the test's SQL, its one row, and dbt's `FAIL 1`.

### `star_tests` (exercise): Test the star schema

Task and scaffold: [`originals/transform/models/marts/_marts.yml`](originals/transform/models/marts/_marts.yml) · Solution: [`solutions/transform/models/marts/_marts.yml`](solutions/transform/models/marts/_marts.yml) · Check: [`checks/test_star_tests.py`](checks/test_star_tests.py) · Read first: `data_tests`

**Goal:** Protect the star schema with the four built-in tests.

**Task in short:** Add seven tests to `_marts.yml` (the scaffold has one of the eight).

**Solution outline:** `data_tests: [unique, not_null]` on both keys, `not_null` on `region` and `fct_bookings.listing_id`, `relationships` and `accepted_values` with `arguments:`.

**Check:** Good data passes. Then the check breaks the built tables in eight ways, one at a time (double and empty keys, no region, unknown listing, unknown status and so on), and `dbt test` must fail each time. How the tests are written does not matter.

**Why the scaffold fails:** It notices only one of the eight.

**Hints:**
1. The check's messages name the bad data nobody noticed. Match each one to a line in the header.
2. A test without settings is one word in the list: `data_tests: [unique, not_null]`. A test with settings goes on its own lines, with `arguments:` under its name.
3. For the status: `- accepted_values:`, below it `arguments:`, below that `values: [pending, paid, cancelled, refunded]`. Each level is two spaces further in. `relationships` is in the header.

### `one_revenue_number` (lesson): One revenue number

`lessons/stage5/one_revenue_number.md`

**Goal:** The learner can define a metric so that two teams cannot get two numbers from it.

**Sections:** Marketing said 1.20M, sales said 1.35M, and both queries were right · A metric is a rule: which rows, which column, which date · Ours: the amount of paid bookings, on the day they were paid · What a refund does: the booking leaves the total, so an old day can go down. We accept that and say so · Write the rule once (`fct_bookings.revenue`) and let everybody read the mart · Prove it: compare the end with the beginning.

**Diagram:** Before: two dashboards, two queries, 1.20M and 1.35M. After: both read `mart_daily_revenue` and show 1.20M. Highlight the one rule.

**Worked example:** The three sums on `fct_bookings` for one small set of rows: one paid, one pending, one refunded.

### `mart_daily_revenue` (exercise): mart_daily_revenue

Task and scaffold: [`originals/transform/models/marts/mart_daily_revenue.sql`](originals/transform/models/marts/mart_daily_revenue.sql) · Solution: [`solutions/transform/models/marts/mart_daily_revenue.sql`](solutions/transform/models/marts/mart_daily_revenue.sql) · Check: [`checks/test_mart_daily_revenue.py`](checks/test_mart_daily_revenue.py) · Read first: `one_revenue_number`

**Goal:** Build the one table the dashboard reads.

**Task in short:** Revenue and paid bookings per day and city, zero days included.

**Solution outline:** `cities` (distinct from `dim_listings`), `paid` (sum per `paid_date` and city), then `dim_dates cross join cities left join paid` with `coalesce(..., 0)`.

**Check:** 364 rows, no empty values. Every day and city equals the check's own sum from the raw tables, and the first wrong one is named. The total is 1200000.00.

**Why the scaffold fails:** It has no zero days, counts on `created_date`, and adds up `amount` for every status.

**Hints:**
1. Start with the days and the cities, not with the bookings. Then no day can be missing.
2. Three steps: a list of cities, the paid sums per `paid_date` and city, and at the end `dim_dates` cross joined to the cities and left joined to the sums.
3. The last step: `select d.date_day, c.city, coalesce(p.revenue, 0) as revenue, coalesce(p.paid_bookings, 0) as paid_bookings from {{ ref('dim_dates') }} as d cross join cities as c left join paid as p on p.paid_date = d.date_day and p.city = c.city`. In `paid`, filter on `f.status = 'paid'`.

### `revenue_matches_raw` (exercise): Prove the revenue number

Task and scaffold: [`originals/transform/tests/assert_revenue_matches_raw.sql`](originals/transform/tests/assert_revenue_matches_raw.sql) · Solution: [`solutions/transform/tests/assert_revenue_matches_raw.sql`](solutions/transform/tests/assert_revenue_matches_raw.sql) · Check: [`checks/test_revenue_matches_raw.py`](checks/test_revenue_matches_raw.py) · Read first: `one_revenue_number`

**Goal:** Compare the published number with the rows it came from.

**Task in short:** A query that returns a row only when raw and mart disagree.

**Solution outline:** Two one-row `with` blocks, `cross join`, `where raw_total.total <> mart_total.total`.

**Check:** Passes on good data. Must return a row when the mart is 190 too high, when the mart is empty, when a paid booking is missing from raw, and when raw is empty.

**Why the scaffold fails:** `where false` never returns a row, so nothing can make it fail.

**Hints:**
1. A test that can never fail is worth nothing. Start with the two totals, one query for each.
2. Put each total in its own `with` block, with one row and one column. Then `cross join` them, which gives one row with both numbers, and filter.
3. `select raw_total.total as raw_revenue, mart_total.total as mart_revenue from raw_total cross join mart_total where raw_total.total <> mart_total.total`. Both totals use `coalesce(sum(...), 0) as total`.

### `checkpoint_revenue` (exercise): Checkpoint 5: marketing and sales agree

Task and scaffold: [`originals/checkpoints/stage5_revenue.sql`](originals/checkpoints/stage5_revenue.sql) · Solution: [`solutions/checkpoints/stage5_revenue.sql`](solutions/checkpoints/stage5_revenue.sql) · Check: [`checks/test_checkpoint_revenue.py`](checks/test_checkpoint_revenue.py) · Read first: `one_revenue_number`

**Goal:** Show where the two numbers came from, side by side with the agreed one.

**Task in short:** Run the full `dbt build`, then one query with marketing, sales and agreed.

**Solution outline:** Two `sum(amount) filter (where ...)` and `sum(revenue)`.

**Check:** Real warehouse: the mart equals the paid total in `raw.bookings`, and the query equals the check's own three sums. The numbers are for the days loaded so far.

**Why the scaffold fails:** There is no query.

**Hints:**
1. One row with three sums. Each sum looks at other rows of the same table.
2. DuckDB can filter inside a sum: `sum(amount) filter (where status = 'paid')`. `sum(case when ... then amount end)` works too.
3. `select sum(amount) filter (where status = 'paid') as marketing, sum(amount) filter (where status in ('paid', 'pending')) as sales, sum(revenue) as agreed from analytics.fct_bookings`

### Quiz topics for Stage 5

- What a data test returns when all is well
- Why a key needs `unique` and `not_null`
- Which test catches a booking for a listing that does not exist
- Which test catches the status `payed`
- Why marketing and sales had different numbers
- Which day a payment counts on
- What a refund does to an old day
- A test that can never fail

## Stage 6: The daily run

### `what_a_runner_does` (lesson): What a runner does

`lessons/stage6/what_a_runner_does.md`

**Goal:** The learner can explain what turns three commands into a daily run.

**Sections:** Order: the models need today's rows · Stop at the first failure, or you publish a number made from half the data · Exit codes: 0 is success, everything else is not. `echo $?` · A run log, so "did it work?" is a query · A context manager in ten lines: before, `yield`, after · One writer at a time: close the warehouse before you start the next process.

**Diagram:** ingest, load, transform as three boxes. In the second row, load fails, transform is crossed out, and `ops.pipeline_runs` gets `failed`. Highlight the failed row.

**Worked example:** `uv run python -m pipeline.ingest_bookings --day 2020-01-08; echo $?` with the API running (0) and stopped (1).

### `run_log` (exercise): Write down every run

Task and scaffold: [`originals/pipeline/run_log.py`](originals/pipeline/run_log.py) · Solution: [`solutions/pipeline/run_log.py`](solutions/pipeline/run_log.py) · Check: [`checks/test_run_log.py`](checks/test_run_log.py) · Read first: `what_a_runner_does`

**Goal:** Leave one honest row for every run, also for the ones that crash.

**Task in short:** Finish the context manager `record_run(day)`.

**Solution outline:** Insert the `running` row inside its own `with connect()`, then `try: yield run_id`, `except Exception as error: finish(run_id, "failed", str(error)); raise`, then `finish(run_id, "success")`.

**Check:** A good run gives one `success` row with `finished_at`. An error gives `failed` with its text, and the error comes through. During the run the row says `running`, and the warehouse can be opened. Two runs give two rows.

**Why the scaffold fails:** It writes nothing.

**Hints:**
1. The code before `yield` runs at the start of the `with` block, the code after it at the end. An error inside the block appears at the `yield` line.
2. Open the warehouse, create the table, insert the row and leave the `with connect()` block, all before `yield`. Then put `try` around the `yield` alone.
3. `con.execute("insert into ops.pipeline_runs (run_id, run_day, status) values (?, ?, 'running')", [run_id, day])`. After it, `try: yield run_id`, `except Exception as error: finish(run_id, "failed", str(error))` and `raise`. The last line of the function is `finish(run_id, "success")`.

### `run_daily` (exercise): Run the day in order

Task and scaffold: [`originals/pipeline/run_daily.py`](originals/pipeline/run_daily.py) · Solution: [`solutions/pipeline/run_daily.py`](solutions/pipeline/run_daily.py) · Check: [`checks/test_run_daily.py`](checks/test_run_daily.py) · Read first: `what_a_runner_does`

**Goal:** Run the steps in order, stop on failure and tell the scheduler.

**Task in short:** Finish `run_daily(day)` and the exit code.

**Solution outline:** A `for` loop over `STEPS` inside `with record_run(day)`; `sys.exit(f"Run for {args.day} failed: {error}")` at the bottom.

**Check:** The command for 2020-01-08 ends with 0, logs `success` and builds the models. With a `load` that fails, `transform` does not run and the log says `failed`. With the API down, the exit code is not 0.

**Why the scaffold fails:** `run_daily` raises `NotImplementedError`, and the bottom prints the failure and still exits with 0.

**Hints:**
1. Two lines around one call: a `with` and a `for`. `run_step` raises an error when a step fails, and an error leaves both.
2. Do not write `try` inside `run_daily`. The `except` at the bottom is the place, and it has to end the program with `sys.exit(...)`.
3. `with record_run(day):`, inside it `for step in STEPS:`, inside it `print(f"[{day}] {step}", flush=True)` and `run_step(step, day.isoformat())`. At the bottom, replace `print(` with `sys.exit(`.

### `reruns_and_backfills` (lesson): Reruns and backfills

`lessons/stage6/reruns_and_backfills.md`

**Goal:** The learner can rerun a failed day and load a range without fear.

**Sections:** Why reruns are safe here (window, upsert, snapshots, tables rebuilt) · Rerun one day: the same command again · Backfill: many days, oldest first, models once at the end · If a backfill stops, start it again from the day that failed · Three queries on `ops.pipeline_runs` for the morning: the last run, failed days, days without a success.

**Diagram:** A calendar strip from 1 to 10 January: check marks, a blue cross on 6 January, and empty days after it. Highlight the command that starts again at 6 January.

**Worked example:** `select run_day, status, error from ops.pipeline_runs order by started_at desc limit 5` after a run with the API stopped and a second run with it on.

### `backfill` (exercise): Backfill a range of days

Task and scaffold: [`originals/pipeline/backfill.py`](originals/pipeline/backfill.py) · Solution: [`solutions/pipeline/backfill.py`](solutions/pipeline/backfill.py) · Check: [`checks/test_backfill.py`](checks/test_backfill.py) · Read first: `reruns_and_backfills`

**Goal:** Load a range of days with one build at the end.

**Task in short:** Finish `backfill(first, last)`.

**Solution outline:** Check the order of the dates, a `while day <= last` loop with `record_run` around `ingest_day`, two `run_step` calls, and the number of days.

**Check:** 30 January to 2 February is four days in order, each with a `success` row, and returns 4. `load` and `transform` run once each, after the last day. A day that fails stops everything: no later day, no build. Dates in the wrong order raise `ValueError`.

**Why the scaffold fails:** It raises `NotImplementedError`.

**Hints:**
1. The last day is included. Think about `<` and `<=` in your loop.
2. `day += timedelta(days=1)` goes to the next day, also across the end of a month. The two `run_step` calls stand after the loop, not in it.
3. `while day <= last:`, inside it `with record_run(day):` with `print(f"{day}: {ingest_day(day)} bookings changed", flush=True)`, then `day += timedelta(days=1)`. After the loop `run_step("load", last.isoformat())`, `run_step("transform", last.isoformat())` and `return (last - first).days + 1`.

### `checkpoint_quarter` (exercise): Checkpoint 6: the whole quarter

Task and scaffold: [`originals/checkpoints/stage6_quarter.sql`](originals/checkpoints/stage6_quarter.sql) · Solution: [`solutions/checkpoints/stage6_quarter.sql`](solutions/checkpoints/stage6_quarter.sql) · Check: [`checks/test_checkpoint_quarter.py`](checks/test_checkpoint_quarter.py) · Read first: `reruns_and_backfills`

**Goal:** Load the quarter with one command and see the agreed number.

**Task in short:** Backfill 91 days, then revenue per month.

**Solution outline:** Join the mart to `dim_dates` on `date_day`, group by `month_start`: 170307.84, 387342.24 and 642349.92.

**Check:** Real warehouse: all 91 days have a `success` row, the mart adds up to 1200000.00, and the query returns the three months.

**Why the scaffold fails:** There is no query, and most days are not loaded yet.

**Hints:**
1. If days are missing, the check names the first one. Run the backfill again: days that are already loaded do no harm.
2. `month_start` is in `dim_dates`. Join on `date_day`, group by the month.
3. `select d.month_start, sum(m.revenue) as revenue from analytics.mart_daily_revenue as m join analytics.dim_dates as d on d.date_day = m.date_day group by d.month_start`

### Quiz topics for Stage 6

- What happens to `transform` when `load` fails
- What an exit code of 0 tells a scheduler
- Why the run log row is written before the work
- Why the warehouse is closed before `yield`
- Which day to start a stopped backfill from
- Why a backfill builds the models once
- Which query answers: did last night work?

## Stage 7: Schedule it with Airflow

### `airflow_minimum` (lesson): The Airflow you need for this project

`lessons/stage7/airflow_minimum.md`

**Goal:** The learner can read a small DAG file and say what Airflow adds to `run_daily`.

**Sections:** What `run_daily` cannot do: start itself, try again, show last month's runs · DAG, task, operator, dependency (`>>`) · `BashOperator` runs a command, with `cwd` as its folder · Keep the DAG thin: the logic stays in `pipeline/` · Retries and `default_args` · A task whose upstream failed does not run · Reading a DAG without Airflow running: `DagBag` and `import_errors` · Optional, not checked: run one day for real with `airflow db migrate` and `airflow dags test homestay_daily 2020-01-09`.

**Diagram:** `run_daily.py` with three steps in one box, next to the DAG with three boxes and arrows, a clock and "2 retries". The commands are the same. Highlight the clock.

**Worked example:** A one-task DAG that echoes `{{ ds }}`, read with `DagBag` in five lines of Python.

### `which_day` (lesson): Which day does a run load?

`lessons/stage7/which_day.md`

**Goal:** The learner can say which day a scheduled run loads.

**Sections:** A day can only be loaded when it is over · The data interval: from the last tick of the clock to this one · `CronDataIntervalTimetable("0 1 * * *", timezone="UTC")`: the run that starts on 11 January at 01:00 covers 10 January 01:00 to 11 January 01:00, and `ds` is `2020-01-10` · The trap: in Airflow 3, `"@daily"` and plain cron text make runs without an interval, and `ds` is the day the run starts. In Airflow 2 the same text gave the day before, so old examples mislead · `{{ ds }}` is filled in at run time. `date.today()` would load the wrong day on every rerun · `catchup=False` and `max_active_runs=1`.

**Diagram:** A time line with ticks at 01:00 on 10, 11 and 12 January, the interval as a band, the run as an arrow at its end, and `ds` pointing at the start. Highlight the band.

**Worked example:** the same run under `CronDataIntervalTimetable` and under plain `"0 1 * * *"`, in a table: starts, interval start, `ds`. (`"@daily"` ticks at 00:00, not 01:00.)

### `homestay_dag` (exercise): The daily DAG

Task and scaffold: [`originals/dags/homestay_daily.py`](originals/dags/homestay_daily.py) · Solution: [`solutions/dags/homestay_daily.py`](solutions/dags/homestay_daily.py) · Check: [`checks/test_homestay_dag.py`](checks/test_homestay_dag.py) · Read first: `which_day`

**Goal:** Schedule the pipeline without copying its logic.

**Task in short:** Finish `dags/homestay_daily.py`.

**Solution outline:** The timetable, `catchup=False`, `max_active_runs=1`, `default_args={"retries": 2, "retry_delay": timedelta(minutes=5)}`, three `BashOperator` tasks and `ingest >> load >> transform`.

**Check:** Reads the DAG with `DagBag`: timetable, start date, `catchup`, `max_active_runs`; the three tasks and their order; retries; and for `ds` 2020-01-09 the exact command and folder of each task.

**Why the scaffold fails:** `@daily`, one task and a fixed date.

**Hints:**
1. Fix the `with DAG(...)` part first. The check tells you which setting is wrong.
2. `{{ ds }}` goes into the command as plain text: `"python -m pipeline.steps ingest --day {{ ds }}"`. In an f-string you would have to double every brace.
3. Copy the `ingest` operator twice and change the name in `task_id` and in the command. The last line, inside the `with` block, is `ingest >> load >> transform`. The retries are `default_args={"retries": 2, "retry_delay": timedelta(minutes=5)}`.

### `dag_test` (exercise): Test the DAG without running Airflow

Task and scaffold: [`originals/tests/test_dag.py`](originals/tests/test_dag.py) · Solution: [`solutions/tests/test_dag.py`](solutions/tests/test_dag.py) · Check: [`checks/test_dag_test.py`](checks/test_dag_test.py) · Read first: `airflow_minimum`

**Goal:** Write a test that catches a broken DAG before Airflow does.

**Task in short:** Finish `test_dag()` in `tests/test_dag.py`.

**Solution outline:** `assert bag.import_errors == {}`, get the DAG, compare `downstream_task_ids`, and check `"{{ ds }}" in task.bash_command` for every task.

**Check:** Runs the learner's test four times. It must pass on the reference DAG and fail on three broken ones: a wrong import, `transform` before `load`, and a fixed date.

**Why the scaffold fails:** `assert bag is not None` is true for every DAG, also for a broken one.

**Hints:**
1. A useful test can fail. Break your own DAG on purpose, run the test and see if it notices.
2. Three groups of `assert`: the import errors, the order, the commands. Get the DAG with `bag.dags["homestay_daily"]`.
3. `assert bag.import_errors == {}`, then `dag = bag.dags["homestay_daily"]`, `assert dag.get_task("ingest").downstream_task_ids == {"load"}` and the same for `load`, and `for task in dag.tasks: assert "{{ ds }}" in task.bash_command`.

### `checkpoint_dag` (exercise): Checkpoint 7: the DAG runs your pipeline

Task and scaffold: [`originals/checkpoints/stage7_dag.yml`](originals/checkpoints/stage7_dag.yml) · Solution: [`solutions/checkpoints/stage7_dag.yml`](solutions/checkpoints/stage7_dag.yml) · Check: [`checks/test_checkpoint_dag.py`](checks/test_checkpoint_dag.py) · Read first: `which_day`

**Goal:** Prove that the learner's DAG runs the learner's pipeline, and that they can read a schedule.

**Task in short:** Answer four questions in the YAML file.

**Solution outline:** `2020-01-10T01:00`, `2020-01-10`, `[ingest, load]`, 3.

**Check:** Copies the learner's own stack to a temporary folder, fills `ds` with 2020-01-09 in the commands of their DAG and runs them in order against a temporary warehouse and API: 26 bookings must arrive in `raw.bookings` and `fct_bookings`, with a `success` row in `ops.pipeline_runs`. Then it compares the answers.

**Why the scaffold fails:** The answers are `null`.

**Hints:**
1. The run starts when its interval ends. The interval is 24 hours long.
2. `ds` is the date of the start of the interval. For the retries, count the first try too.
3. The interval starts at `"2020-01-10T01:00"`, so `ds` is `"2020-01-10"`. `ingest` works, `load` is tried 1 + 2 times, and `transform` never starts.

### Quiz topics for Stage 7

- What Airflow adds to `run_daily`
- `ds` for a run that starts on 11 January at 01:00 with an interval timetable
- The same with `@daily` in Airflow 3
- Why the DAG has no logic of its own
- How many attempts 2 retries give
- What happens to a task whose upstream failed
- Where a DAG file with a broken import shows up in `DagBag`
- Why `date.today()` is wrong in a DAG

## Stage 8: The dashboard

### `dashboard_minimum` (lesson): The Streamlit you need for this project

`lessons/stage8/dashboard_minimum.md`

**Goal:** The learner can predict what Streamlit does when somebody changes a filter.

**Sections:** A page is a Python script; every change runs it again from the top · `st.title`, `st.selectbox`, `st.metric`, `st.line_chart`, `st.caption`, `st.warning` · `st.columns` · Keep SQL in `dashboard/data.py` and the page in `app.py` · Read-only connections: several readers can share the file, and a reader blocks the pipeline only while it is open, so open, read and close · `?` parameters, because a filter is input from a user · Formatting money: `f"${total:,.0f}"`.

**Diagram:** The page on the left, the script on the right. Changing City sends an arrow back to line 1. Highlight "runs again from the top".

**Worked example:** An eight-line page with one filter and one number.

### `dashboard_data` (exercise): Read the numbers for the dashboard

Task and scaffold: [`originals/dashboard/data.py`](originals/dashboard/data.py) · Solution: [`solutions/dashboard/data.py`](solutions/dashboard/data.py) · Check: [`checks/test_dashboard_data.py`](checks/test_dashboard_data.py) · Read first: `dashboard_minimum`

**Goal:** Read the mart safely and hand the page a tidy table.

**Task in short:** Finish `list_cities()` and `daily_revenue(city)`.

**Solution outline:** `select distinct city ... order by city`; `sum` per `date_day` with `where ? is null or city = ?` and `[city, city]`.

**Check:** The four cities in order; 91 rows, sorted, with the totals 1200000 and 4779; Hanoi alone; a city name with SQL in it finds nothing; and both functions work while another read-only connection is open, which a writing one would not.

**Why the scaffold fails:** Both functions return nothing.

**Hints:**
1. Both functions have the same shape: `with connect(read_only=True) as con:`, one query, `fetchall()`.
2. One query can serve both cases: `where ? is null or city = ?`. It has two question marks, so pass the city twice: `[city, city]`. Or build two queries with an `if`.
3. `select date_day, sum(revenue) as revenue, sum(paid_bookings) as paid_bookings from analytics.mart_daily_revenue where ? is null or city = ? group by date_day order by date_day`. For the cities, make a list out of the rows: `[row[0] for row in ...]`.

### `trust_the_number` (lesson): A number people can trust

`lessons/stage8/trust_the_number.md`

**Goal:** The learner can say what a dashboard must show besides the number.

**Sections:** Three questions every reader has: what does it mean, how old is it, does it match the other page · Say the definition on the page · Say through which day the data goes · If the last run failed, say so and keep the old number · Read the shared table, never work revenue out again in the dashboard.

**Diagram:** The same $1,200,000 twice. The left page has nothing around it. The right one has "Data through 2020-03-31" and the definition. Highlight the two lines.

**Worked example:** The run log after a failed 31 March, and the sentence the page should show.

### `freshness` (exercise): Say how fresh the number is

Task and scaffold: [`originals/dashboard/freshness.py`](originals/dashboard/freshness.py) · Solution: [`solutions/dashboard/freshness.py`](solutions/dashboard/freshness.py) · Check: [`checks/test_freshness.py`](checks/test_freshness.py) · Read first: `trust_the_number`

**Goal:** Turn the run log into one sentence for the reader.

**Task in short:** Finish `freshness()`, which returns a level and a message.

**Solution outline:** Read `run_day, status` ordered by `started_at desc`; collect the successful days; error if there are none; `Data through {max(loaded)}`; ok or warning, depending on the first row.

**Check:** Seven run logs: none, only a failed run, last run good, last run failed, still running, and an old day loaded again after a newer one (which must not move the date back), once with success and once with failure.

**Why the scaffold fails:** It always says `Data is fresh`.

**Hints:**
1. Two different questions: which is the latest day that worked, and how did the last run go? One is about `run_day`, the other about `started_at`.
2. Fetch all runs with `order by started_at desc`. The first row is the last run. For the day, take `max()` of the days with the status `success`.
3. `loaded = [day for day, status in runs if status == "success"]`. If it is empty, return the error. `through = f"Data through {max(loaded)}"`. If `runs[0][1] == "success"`, return `"ok", through`. Otherwise add `. The last run, for {runs[0][0]}, did not finish`.

### `dashboard_app` (exercise): Build the dashboard

Task and scaffold: [`originals/dashboard/app.py`](originals/dashboard/app.py) · Solution: [`solutions/dashboard/app.py`](solutions/dashboard/app.py) · Check: [`checks/test_dashboard_app.py`](checks/test_dashboard_app.py) · Read first: `dashboard_minimum`

**Goal:** Put the agreed number, its history, its age and its meaning on one page.

**Task in short:** Six steps in `dashboard/app.py`.

**Solution outline:** See `solutions/dashboard/app.py`, 15 lines below the title.

**Check:** Opens the page with Streamlit's `AppTest`, without a browser: $1,200,000 and 4,779; the five choices; $461,677 after choosing Hanoi; a line chart; a caption with "revenue" and "paid"; the freshness caption, and a warning after a failed run.

**Why the scaffold fails:** The page has only a title.

**Hints:**
1. Work from the top of the list and look at the page after each step. Streamlit offers to run it again when you save.
2. `st.selectbox` returns the choice. Turn "All cities" into `None` before you call `daily_revenue`. `[*a, *b]` joins two lists.
3. `choice = st.selectbox("City", ["All cities", *list_cities()])`, `frame = daily_revenue(None if choice == "All cities" else choice)`, `st.metric("Revenue", f"${frame['revenue'].sum():,.0f}")`. The bookings use `:,` without `.0f`.

### `checkpoint_dashboard` (exercise): Checkpoint 8: the agreed number on a page

Task and scaffold: [`originals/checkpoints/stage8_dashboard.yml`](originals/checkpoints/stage8_dashboard.yml) · Solution: [`solutions/checkpoints/stage8_dashboard.yml`](solutions/checkpoints/stage8_dashboard.yml) · Check: [`checks/test_checkpoint_dashboard.py`](checks/test_checkpoint_dashboard.py) · Read first: `trust_the_number`

**Goal:** Prove that the learner's own page shows the agreed number from their own warehouse.

**Task in short:** Open the dashboard, choose Hanoi, and write down three values.

**Solution outline:** 461677, 1861, "2020-03-31".

**Check:** Opens the learner's `app.py` on the learner's warehouse with `AppTest`: Revenue must read $1,200,000. Then it compares the answers.

**Why the scaffold fails:** The answers are `null`.

**Hints:**
1. The check needs the whole quarter. If Revenue is lower, go back to the backfill in Checkpoint 6.
2. Read the page with Hanoi chosen. The date is at the top, after "Data through".
3. Write the revenue without `$` and commas: `461677`. Put the date in quotes: `"2020-03-31"`.

### Quiz topics for Stage 8

- What Streamlit runs again when a filter changes
- Why the dashboard reads the mart and not the bookings
- Read-only connections: what they allow and what they block
- Why the city is a `?` parameter
- What to show when the last run failed
- Which date `Data through` shows after an old day was loaded again
- What a reader needs next to the number

## Stage 9: CI and ship

### `ci_minimum` (lesson): Tests on every push

`lessons/stage9/ci_minimum.md`

**Goal:** The learner can say which mistakes CI catches and what it runs.

**Sections:** "It works on my laptop" · Three kinds of tests in this project: checks on data (dbt), on the DAG file, and on the whole pipeline · A test on a temporary warehouse: what the `stack` fixture in `tests/conftest.py` does · A test must be able to fail · GitHub Actions: a workflow, triggers, a job, steps · The machine starts empty: get the code, get uv, install, lint, test · Why versions are pinned · `ruff check` in one line.

**Diagram:** A pull request, a clean machine that runs the six steps, and a red cross on step 6. Highlight the red cross. A red cross stops a merge only when a rule on `main` requires the check.

**Worked example:** The path of a bug: somebody drops the `p.city = c.city` join, and the dbt test inside `run_day` turns red. Removing `where f.status = 'paid'` turns no test red: revenue stays, only `paid_bookings` changes.

### `pipeline_tests` (exercise): Test the pipeline from end to end

Task and scaffold: [`originals/tests/test_pipeline.py`](originals/tests/test_pipeline.py) · Solution: [`solutions/tests/test_pipeline.py`](solutions/tests/test_pipeline.py) · Check: [`checks/test_pipeline_tests.py`](checks/test_pipeline_tests.py) · Read first: `ci_minimum`

**Goal:** Test the two promises of the pipeline: safe to repeat, and paid bookings only.

**Task in short:** Write two tests with the `stack` fixture.

**Solution outline:** Run, query, run again, compare. Then run, and compare the mart's sum with the paid sum in raw.

**Check:** Runs the learner's tests on the reference stack (both pass), on one that adds the same rows again on every run (the first must fail), and on one that counts pending bookings (the second must fail).

**Why the scaffold fails:** Both tests raise `NotImplementedError`.

**Hints:**
1. For the first test, remember the result of a query in a variable, run the day again, and compare.
2. `stack.query("select count(*), sum(revenue) from analytics.fct_bookings")` returns a list with one tuple. Two such lists can be compared with `==`.
3. For the second test: `paid = stack.query("select sum(cast(amount as decimal(12, 2))) from raw.bookings where status = 'paid'")`, then `assert stack.query("select sum(revenue) from analytics.mart_daily_revenue") == paid`.

### `ci_workflow` (exercise): Run the tests on every push

Task and scaffold: [`originals/.github/workflows/ci.yml`](originals/.github/workflows/ci.yml) · Solution: [`solutions/.github/workflows/ci.yml`](solutions/.github/workflows/ci.yml) · Check: [`checks/test_ci_workflow.py`](checks/test_ci_workflow.py) · Read first: `ci_minimum`

**Goal:** Write a workflow that installs the project and runs its checks.

**Task in short:** Two triggers and six steps in `ci.yml`.

**Solution outline:** See `solutions/.github/workflows/ci.yml`.

**Check:** Reads the YAML: `push` limited to `main`, and `pull_request`; the six steps, each present and in order (extra steps are fine); nothing that hides a failure, such as `continue-on-error`. It does not run on GitHub.

**Why the scaffold fails:** It starts only by hand, and only gets the code.

**Hints:**
1. A step has either `uses:` for a ready-made action or `run:` for a command, never both.
2. `on:` has two keys. `push:` has `branches: [main]` under it. `pull_request:` has nothing after the colon.
3. The second step is `- uses: astral-sh/setup-uv@v10.4.2`, the third `- run: uv venv --python 3.12`. The last three are `- run:` lines too, copied from the header.

### `ship_it` (lesson): Make it your own repo

`lessons/stage9/ship_it.md`

**Goal:** The learner can turn the course folder into a project of their own.

**Sections:** Why a repo of its own (GitHub reads workflows only at the top of a repo, and this one is yours) · What goes in, and what stays out: code and sources in, `warehouse/`, `.venv/` and logs out · A README somebody can follow: what it is, how data flows, how to run it, what revenue means · Test it like a stranger: clone and run · Optional, not checked: `gh repo create homestay-stack --public --source . --push`, then watch the Actions tab · What to say about it in an interview: the question, the traps you handled, the one number · Where to go next.

**Diagram:** The course clone with `stack/` inside, an arrow to `~/homestay-stack`, and an arrow to GitHub with a green tick. Highlight the fresh clone.

**Worked example:** `git status` in the new repo, with `warehouse/` not in the list, and `git check-ignore warehouse`.

### `ship_repo` (exercise): Final checkpoint: a fresh clone works

Task and scaffold: [`originals/checkpoints/stage9_ship.yml`](originals/checkpoints/stage9_ship.yml) · Solution: [`solutions/checkpoints/stage9_ship.yml`](solutions/checkpoints/stage9_ship.yml) · Check: [`checks/test_ship_repo.py`](checks/test_ship_repo.py) · Read first: `ship_it`

**Goal:** Finish with a repo that works on a computer that has never seen it.

**Task in short:** Write the README, copy `stack/` out, commit it, and give the check its folder.

**Solution outline:** The commands in the scaffold's header, and `solutions/README.md` as a model README.

**Check:** The folder is its own git repo on `main` with nothing uncommitted; the workflow is at the top; no warehouse, `.venv` or build files in git. The README has no `TODO`, names the four commands or files a reader needs, and says that only paid bookings count. Then the check clones the repo and runs `ruff check .` and `pytest` in the clone.

**Why the scaffold fails:** `repo` is `null`.

**Hints:**
1. Do the steps in the header in order. The check says which one is not done yet.
2. If the clone fails but your folder works, something is missing from git. `git status --ignored` shows what stays out.
3. Changed something after the commit? `git add . && git commit -m "Fix the README"`. The last section of the README can be one sentence: revenue is the amount of paid bookings, counted on the day they were paid.

### Quiz topics for Stage 9

- What CI catches that your laptop does not
- Where GitHub looks for workflows
- Which step comes first and why
- Why versions are pinned
- Data test or code test: sort four examples
- How to find out whether a test can fail
- What must stay out of the repo
- What a fresh clone proves
