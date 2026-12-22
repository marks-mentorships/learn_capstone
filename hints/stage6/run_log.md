## Hint 1

The code before `yield` runs at the start of the `with` block, the code after it at the end. An error inside the block appears at the `yield` line.

## Hint 2

Open the warehouse, create the table, insert the row and leave the `with connect()` block, all before `yield`. Then put `try` around the `yield` alone.

## Hint 3

`con.execute("insert into ops.pipeline_runs (run_id, run_day, status) values (?, ?, 'running')", [run_id, day])`. After it, `try: yield run_id`, `except Exception as error: finish(run_id, "failed", str(error))` and `raise`. The last line of the function is `finish(run_id, "success")`.
