"""Exercise: Write down every run

"Did last night's run work?" should be one query. ops.pipeline_runs gets one row per run.

Your task: finish record_run(), used as `with record_run(day):` around the work.
1. Before the work: create the table and insert a row with a new run_id, the day, and the status
   'running'. A run that crashes hard then stays visible as 'running'.
2. If the work raises an error: call finish(run_id, "failed", str(error)) and raise the error again.
3. If the work ends: call finish(run_id, "success").
Close the warehouse before the `yield`. The work needs to write to the same file, from another process.

There is nothing to run yet: press v. The next exercise is the first to use record_run().
"""

import uuid
from contextlib import contextmanager
from datetime import date

from pipeline.warehouse import connect

CREATE_TABLE = """
create table if not exists ops.pipeline_runs (
    run_id      varchar primary key,
    run_day     date,
    status      varchar,
    error       varchar,
    started_at  timestamp with time zone default current_timestamp,
    finished_at timestamp with time zone
)
"""


def finish(run_id: str, status: str, error: str | None = None) -> None:
    with connect() as con:
        con.execute(
            "update ops.pipeline_runs set status = ?, error = ?, finished_at = current_timestamp where run_id = ?",
            [status, error, run_id],
        )


@contextmanager
def record_run(day: date):
    run_id = str(uuid.uuid4())
    # TODO: create the table and insert the 'running' row
    yield run_id
    # TODO: finish the row, for success and for failure
