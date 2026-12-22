"""Exercise: Test the DAG without running Airflow

DagBag reads a folder of DAG files the way Airflow does, with no scheduler and no database.
A file that cannot be imported does not raise an error. It lands in bag.import_errors.

Your task: finish test_dag(), so it fails when somebody
1. breaks an import in the DAG file (import_errors must be an empty dict),
2. changes the order (ingest, then load, then transform),
3. replaces {{ ds }} in a command with a fixed date.
Useful: dag.get_task("ingest").downstream_task_ids is a set of task ids, dag.tasks is the list of
tasks, and task.bash_command is the command before {{ ds }} is filled in.

The check runs your test against a good DAG, where it must pass, and against three broken ones,
where it must fail.

Try it, from the stack folder:   uv run pytest tests/test_dag.py
You should see:   1 passed
"""

from pathlib import Path

from airflow.dag_processing.dagbag import DagBag

DAGS = Path(__file__).resolve().parent.parent / "dags"


def test_dag():
    bag = DagBag(str(DAGS))
    assert bag is not None  # TODO: replace this with checks that can fail
