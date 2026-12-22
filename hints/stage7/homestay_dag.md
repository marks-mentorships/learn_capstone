## Hint 1

Fix the `with DAG(...)` part first. The check tells you which setting is wrong.

## Hint 2

`{{ ds }}` goes into the command as plain text: `"python -m pipeline.steps ingest --day {{ ds }}"`. In an f-string you would have to double every brace.

## Hint 3

Copy the `ingest` operator twice and change the name in `task_id` and in the command. The last line, inside the `with` block, is `ingest >> load >> transform`. The retries are `default_args={"retries": 2, "retry_delay": timedelta(minutes=5)}`.
