from pathlib import Path

from airflow.dag_processing.dagbag import DagBag

DAGS = Path(__file__).resolve().parent.parent / "dags"


def test_dag():
    bag = DagBag(str(DAGS))
    assert bag.import_errors == {}
    dag = bag.dags["homestay_daily"]
    assert [t.task_id for t in dag.topological_sort()] == ["ingest", "load", "transform"]
    assert dag.get_task("ingest").downstream_task_ids == {"load"}
    assert dag.get_task("load").downstream_task_ids == {"transform"}
    for task in dag.tasks:
        assert "{{ ds }}" in task.bash_command
