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
    with connect() as con:
        con.execute(CREATE_TABLE)
        con.execute("insert into ops.pipeline_runs (run_id, run_day, status) values (?, ?, 'running')", [run_id, day])
    try:
        yield run_id
    except Exception as error:
        finish(run_id, "failed", str(error))
        raise
    finish(run_id, "success")
