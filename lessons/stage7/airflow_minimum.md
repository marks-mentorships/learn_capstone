# The Airflow you need for this project

**Airflow** is a program that starts other programs on a schedule. This page covers only what `homestay_daily` needs.

## What `run_daily` cannot do

`run_daily.py` runs the three steps of one day, in order. It stops at the first failure. That is all it does.

- It does not start itself. Somebody must type the command every morning.
- It does not try again. If the API is down for one minute, the day is missing until Tuan notices.
- It does not show you last month's runs. Your `ops.pipeline_runs` table records them, but you have to query it.

Airflow does these three things.

![run_daily.py runs ingest, load and transform, started by hand. The DAG runs the same three steps as three tasks with 2 retries each, started by a clock every day at 01:00.](../../images/stage7/airflow_minimum/01_runner_vs_dag.png)

## DAG, task, operator, dependency

- A **task** is one unit of work, such as "load the files".
- An **operator** is a ready-made kind of task. You create a task from an operator.
- A **dependency** says which task waits for which. In `first >> second`, `second` starts after `first` succeeds.
- A **DAG** is the set of tasks and dependencies, plus a schedule. The letters mean directed acyclic graph: the arrows have a direction and never form a circle.

A DAG is written in a Python file. Yours is `stack/dags/homestay_daily.py`.

## `BashOperator` runs a command

`BashOperator` creates a task that runs one shell command.

```python
BashOperator(task_id="ingest", bash_command="...", cwd=STACK_DIR)
```

`task_id` is the name of the task. `bash_command` is the command. `cwd` is the folder the command runs in. Without `cwd`, `python -m pipeline.steps` cannot find the `pipeline` package.

A command can contain `{{ ds }}`. Airflow replaces it with the date of the run, just before the task starts. The next lesson explains which date that is.

## Keep the DAG thin

The DAG holds the schedule, the order and the retries. The logic stays in `pipeline/`. Each task calls one step. You can do the same from `~/learn_capstone/stack`, with the API running:

```bash
uv run python -m pipeline.steps ingest --day 2020-01-08
```

So you can run any step by hand, without Airflow. A fix in `pipeline/` also fixes the scheduled run.

## Retries and `default_args`

A **retry** is another try after a failure. `default_args` is a dictionary of settings that every task in the DAG gets:

```python
default_args={"retries": 2, "retry_delay": timedelta(minutes=5)}
```

2 retries means up to 3 attempts: the first try and two more. `retry_delay` is the wait between them.

## A task whose upstream failed does not run

The tasks before a task are its **upstream** tasks. When one of them fails for good, the task after it does not start.

We ran a small DAG with `first >> second >> third`, where the command of `second` is `exit 1`, with 2 retries. Airflow tried `second` three times. These were the final states (columns trimmed, rows sorted):

```text
task_id    state
first      success
second     failed
third      upstream_failed
```

`third` never ran. In your DAG, this is why a failed `load` cannot be followed by a `transform` on half-loaded data.

## Read a DAG without running Airflow

**DagBag** reads a folder of DAG files the way Airflow does. It needs no scheduler and no database. These are the parts you need for the test:

| Expression | What you get |
|---|---|
| `bag.import_errors` | a dictionary: file path to error text. Empty when every file imports |
| `bag.dags["homestay_daily"]` | the DAG with that id |
| `dag.tasks` | the list of tasks |
| `dag.get_task("ingest")` | one task |
| `task.downstream_task_ids` | a set of the task ids that come right after it |
| `task.bash_command` | the command as written, with `{{ ds }}` not yet filled in |

A file that cannot be imported does **not** raise an error in your code. It only lands in `bag.import_errors`. A test that never looks there can pass while the DAG is gone.

Importing Airflow creates the folder `~/airflow/logs`. That is harmless. You may also see log lines and a warning about the locale. They are harmless too.

## Worked example

Make a folder outside the project, with a one-task DAG in it:

```bash
mkdir -p ~/airflow_demo/dags
```

Save this as `~/airflow_demo/dags/hello.py`:

```python
import pendulum
from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

with DAG(dag_id="hello", schedule=None, start_date=pendulum.datetime(2020, 1, 1, tz="UTC")):
    BashOperator(task_id="say_day", bash_command="echo {{ ds }}")
```

`schedule=None` means no schedule. Save this as `~/airflow_demo/read_dag.py`:

```python
from pathlib import Path

from airflow.dag_processing.dagbag import DagBag

bag = DagBag(str(Path(__file__).parent / "dags"))
print("errors:", bag.import_errors)
dag = bag.dags["hello"]
print("tasks:", [task.task_id for task in dag.tasks])
print("command:", dag.get_task("say_day").bash_command)
```

Run it from `~/learn_capstone/stack`:

```bash
uv run python ~/airflow_demo/read_dag.py
```

Airflow prints a log line first. Then:

```text
errors: {}
tasks: ['say_day']
command: echo {{ ds }}
```

Nothing ran. DagBag only read the file.

Now change `import pendulum` in `hello.py` to `import pendulum_is_missing as pendulum` and run the script again. It ends with `KeyError: 'hello'`, because the DAG was never created. The reason is in `bag.import_errors`. The last line of that error text is:

```text
ModuleNotFoundError: No module named 'pendulum_is_missing'
```

## Optional: run one day for real

This part is not checked. Do it after your DAG passes its check, and after you have loaded the quarter.

If the API is not running yet, start it in its own terminal tab, from `~/learn_capstone/stack`:

```bash
uv run python source_api/server.py
```

In your work tab, also from `~/learn_capstone/stack`:

```bash
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
uv run airflow db migrate
uv run airflow dags test homestay_daily 2020-01-09
```

The first line tells Airflow where your DAG files are. `db migrate` creates Airflow's own database in `~/airflow`. `dags test` runs the three tasks once, now, with `{{ ds }}` set to the date you give. It does not wait for the schedule.

The output is long. Look for these two parts (the lines are shortened):

```text
2020-01-09: 26 bookings changed
DagRun Finished: dag_id=homestay_daily, logical_date=2020-01-09 00:00:00+00:00, ... state=success, ...
```

`dags test` is a manual run. `{{ ds }}` is the date you typed. The same line also shows `data_interval_start` and `data_interval_end` with other dates. Ignore them here. The next lesson is about scheduled runs.

After the success line you may see a long traceback that ends in `MissingGreenlet`. It comes from closing Airflow's database. The run has already succeeded.

If the API is not running, `ingest` fails and Airflow waits 5 minutes before each retry. Press `Ctrl+C`, start the API and run the command again.

Stop the API with `Ctrl+C` when you are done.

## Common mistakes

- Putting SQL or Python logic in the DAG file. Then `run_daily` and the DAG can give different numbers.
- Reading "2 retries" as 2 attempts. It is 3.
- Testing only that `DagBag` returns an object. It always does, also when your file is broken.
- Leaving out `cwd`. The command then runs in a temporary folder and cannot find your code.

Press `n` to move on.
