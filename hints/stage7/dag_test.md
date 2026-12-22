## Hint 1

A useful test can fail. Break your own DAG on purpose, run the test and see if it notices.

## Hint 2

Three groups of `assert`: the import errors, the order, the commands. Get the DAG with `bag.dags["homestay_daily"]`.

## Hint 3

`assert bag.import_errors == {}`, then `dag = bag.dags["homestay_daily"]`, `assert dag.get_task("ingest").downstream_task_ids == {"load"}` and the same for `load`, and `for task in dag.tasks: assert "{{ ds }}" in task.bash_command`.
