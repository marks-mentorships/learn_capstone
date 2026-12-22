# Tests on every push

## "It works on my laptop"

Tuan changes one line and runs the pipeline. It works for him. His laptop has a full warehouse, packages he installed months ago, and a file he never added to git. An has none of these.

**CI** (continuous integration) runs your checks on a new, empty machine each time the code changes. It catches:

- a change that breaks a test you forgot to run,
- a file that is on your laptop but not in git,
- a package that is missing from `requirements.txt`.

It does not catch a mistake that no test looks for.

## Three kinds of tests

| Test | What it checks | Where |
|---|---|---|
| Data test | The rows: no duplicate keys, revenue matches raw | `transform/`, run by `dbt build` |
| DAG test | The DAG file: its tasks and their order | `tests/test_dag.py` |
| Pipeline test | The whole daily run, from API to mart | `tests/test_pipeline.py` |

A data test looks at today's data. A pipeline test looks at the code: run it, and see what it does.

## A temporary warehouse

`tests/conftest.py` is given. It defines a **fixture** named `stack`. A fixture is something pytest builds for a test that asks for it by name. Each test gets:

- a new, empty warehouse in a temporary folder,
- its own booking API on a free port,
- `stack.run_day(day)`, which runs your whole daily pipeline for that day and fails the test if the run fails,
- `stack.query(sql)`, which returns the rows as a list of tuples.

So a test never touches `warehouse/homestay.duckdb`, and you do not start the API first. Here is a test of something simple, the number of listings:

Save it as `tests/test_example.py`:

```python
def test_listings_are_loaded(stack):
    stack.run_day("2020-01-04")
    assert stack.query("select count(*) from raw.listings") == [(120,)]
```

Run it from `stack/`, and delete the file when you have finished this section:

```bash
uv run pytest tests/test_example.py -q
```

```text
1 passed in 8.02s
```

## A test must be able to fail

A test that always passes tells you nothing. To find out whether yours can fail, break what it checks and run it again. Change `120` to `121`, and pytest says:

```text
E   assert [(120,)] == [(121,)]
FAILED tests/test_example.py::test_listings_are_loaded - assert [(120,)] == [...
1 failed in 7.33s
```

The test is useful: it noticed. Then put `120` back. The check of the next exercise does the same to your tests: it breaks the pipeline and expects them to turn red.

## GitHub Actions

**GitHub Actions** is GitHub's CI. You describe it in a YAML file under `.github/workflows/`.

- A **workflow** is one such file.
- A **trigger** (`on:`) says when it starts.
- A **job** is a list of steps on one machine (`runs-on:`).
- A **step** either uses a ready-made action (`uses:`) or runs a command (`run:`).

A small example, not the one you will write:

```yaml
name: Hello

on:
  push:
    branches: [dev]
  workflow_dispatch:

jobs:
  greet:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: echo "hello"
```

`push` with `branches: [dev]` starts it on a push to `dev`. `workflow_dispatch` adds a button to start it by hand. `pull_request:`, with nothing after the colon, would start it for every pull request.

## The machine starts empty

The machine has none of your files or packages. So the job does, in this order:

1. get the code,
2. get uv,
3. make a virtual environment with Python 3.12,
4. install `requirements.txt`,
5. lint,
6. test.

Each step needs the ones before it. If a step fails, the steps after it do not run.

![A pull request starts a clean machine that runs six steps. Step 6, the tests, has a highlighted cross, so the pull request shows a red cross.](../../images/stage9/ci_minimum/01_clean_machine.png)

A failed job puts a red cross on the pull request. A cross alone does not block the merge. To block it, the repo needs a rule on `main` that requires this check.

## Why versions are pinned

`requirements.txt` says `duckdb==2.0.1`, not `duckdb`. The `==` **pins** the version. Without it, the machine installs whatever is newest that day, and a run can fail although you changed nothing. Only the packages you list are fixed: the packages they depend on can still move.

The actions name versions too. `actions/checkout@v7` fixes the major version only. `astral-sh/setup-uv@v10.4.2` names one exact release.

## ruff check

`ruff check .` is a **linter**: it reads the Python files without running them and reports mistakes such as an unused import or an unknown name.

```text
F401 [*] `os` imported but unused
 --> lint_demo.py:1:8
```

## Worked example: the path of a bug

Somebody edits `mart_daily_revenue.sql` and shortens the last line:

```sql
left join paid as p on p.paid_date = d.date_day and p.city = c.city   -- before
left join paid as p on p.paid_date = d.date_day                       -- after
```

The query still runs. But now every city gets the revenue of every city, so the total is too big. With the two tests of the next exercise written, `uv run pytest -q` prints, among other lines:

```text
.FF                                                                      [100%]
FAILED tests/test_pipeline.py::test_rerun_changes_nothing - AssertionError: ....
FAILED tests/test_pipeline.py::test_only_paid_bookings_count - AssertionError...
2 failed, 1 passed in 30.94s
```

Why both? `dbt build` runs inside the daily run. Its data test `assert_revenue_matches_raw` fails, so the run fails, and `stack.run_day` fails every test that calls it. The log above those two lines names it:

```text
[ERROR]: in test assert_revenue_matches_raw (tests/assert_revenue_matches_raw.sql)
```

### A bug that nothing catches

Now remove the line `where f.status = 'paid'` from the same file. All the tests stay green. Revenue is still right, because `fct_bookings` already counts 0 for bookings that are not paid. But on the full quarter, `sum(paid_bookings)` goes from 4779 to 5056: it now counts 277 refunded bookings. No error appears, and no test looks at that column. A test only protects what it checks.

## Common mistakes

- Running a new test only once and seeing it pass. Break something and see it fail.
- Testing against your own warehouse. CI has none.
- Adding `|| true` or `continue-on-error` to get a green tick. The failure is hidden, not fixed.
- Writing a workflow inside the course folder and waiting for it to run. GitHub reads `.github/workflows` only at the top of a repo.

Press `n` and do the exercise.
