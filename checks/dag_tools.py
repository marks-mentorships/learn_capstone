"""Read a DAG file the way Airflow does, without a scheduler or a database."""

import warnings
from pathlib import Path

from conftest import need


def load_dag(folder: Path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        from airflow.dag_processing.dagbag import DagBag
        bag = DagBag(str(folder))
    need(not bag.import_errors, "Airflow cannot import the DAG: " + (next(iter(bag.import_errors.values()), "").strip().splitlines() or [""])[-1])
    need("homestay_daily" in bag.dags, "There is no DAG with the id homestay_daily")
    return bag.dags["homestay_daily"]


def commands(dag, day: str) -> list[tuple[str, str, str]]:
    """(task id, command for the day, folder) in the order Airflow would run them."""
    from jinja2 import Template
    return [(t.task_id, Template(t.bash_command).render(ds=day), t.cwd) for t in dag.topological_sort()]
