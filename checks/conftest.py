"""The sandbox every check runs in.

A check tests one file. The sandbox is a temporary copy of the stack made of the given files, the
reference solutions, and that one file from the learner. An exercise the learner skipped or broke
earlier therefore never fails a later check. Checkpoints are the exception: they use `mine`, the
learner's own files and warehouse.

CHECK_EXERCISE (set by StackVerifier) is the absolute path of the learner's file.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest
import yaml

ROOT = Path(os.environ.get("COURSE_ROOT", Path(__file__).resolve().parent.parent))
STACK = ROOT / "stack"
SOLUTIONS = ROOT / "solutions"
EXERCISE = Path(os.environ["CHECK_EXERCISE"])
REL = EXERCISE.relative_to(STACK.resolve())
IGNORE = shutil.ignore_patterns("warehouse", "target", "logs", "__pycache__", ".pytest_cache", ".ruff_cache")

TMP = Path(tempfile.mkdtemp(prefix="capstone_"))
BOX = TMP / "stack"
DB = TMP / "check.duckdb"
shutil.copytree(STACK, BOX, ignore=IGNORE)
shutil.copytree(SOLUTIONS, BOX, dirs_exist_ok=True)
shutil.copy2(EXERCISE, BOX / REL)

sys.dont_write_bytecode = True
sys.path.insert(0, str(BOX))
from source_api.server import make_server  # noqa: E402


def start_api(fail_first: int = 0):
    server = make_server(fail_first=fail_first)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    server.url = f"http://127.0.0.1:{server.server_port}"
    return server


API = start_api()
# Set before any stack module is imported: pipeline/config.py reads them at import time.
os.environ.update(HOMESTAY_DB=str(DB), HOMESTAY_API=API.url, AIRFLOW_HOME=str(TMP / "airflow"),
                  DBT_TARGET_PATH=str(TMP / "target"), DBT_LOG_PATH=str(TMP / "logs"),
                  DBT_SEND_ANONYMOUS_USAGE_STATS="false", PYTHONDONTWRITEBYTECODE="1")


def pytest_sessionfinish():
    shutil.rmtree(TMP, ignore_errors=True)


def need(ok, message: str) -> None:
    if not ok:
        pytest.fail(message)


@contextmanager
def must_raise(kind: type[BaseException], message: str):
    """Like pytest.raises, but the learner reads `message` instead of "DID NOT RAISE"."""
    try:
        yield
    except kind:
        return
    pytest.fail(message)


def query(sql: str, db: Path = DB) -> list[tuple]:
    need(db.exists(), "Nothing was written to the warehouse")
    try:
        with duckdb.connect(str(db), read_only=True) as con:
            return con.execute(sql).fetchall()
    except duckdb.ConnectionException:
        pytest.fail("Your code still has the warehouse open at this point. Leave the `with connect()` block first")
    except duckdb.CatalogException as error:
        if missing := re.search(r"Table with name (\S+) does not exist", str(error)):
            pytest.fail(f"The warehouse has no table {missing[1]}. The code that writes it did not run, or its transaction was never committed")
        raise


def run(*argv, cwd: Path = BOX, env: dict | None = None) -> subprocess.CompletedProcess:
    """Run a Python module or file of the sandbox: run("-m", "pipeline.run_daily", "--day", "2020-01-04")."""
    return subprocess.run([sys.executable, *argv], cwd=cwd, env={**os.environ, "PYTHONPATH": str(cwd), **(env or {})},
                          capture_output=True, text=True, stdin=subprocess.DEVNULL, check=False)


def seed_raw(until: str = "2020-04-01") -> None:
    """Fill raw.* straight from source/, the way the finished pipeline leaves it after the day before `until`."""
    source = BOX / "source"
    with duckdb.connect(str(DB)) as con:
        con.execute("create schema if not exists raw")
        for table, delim in (("listings", ","), ("users", ","), ("city_sheet", ";")):
            con.execute(f"create or replace table raw.{table} as select *, current_timestamp as _loaded_at "
                        f"from read_csv('{source}/{table}.csv', delim='{delim}', header=true, all_varchar=true)")
        con.execute(f"""
            create or replace table raw.bookings as
            select * replace (cast(booking_id as integer) as booking_id, cast(user_id as integer) as user_id,
                              cast(listing_id as integer) as listing_id, cast(nights as integer) as nights),
                   current_timestamp as _loaded_at
            from read_csv('{source}/booking_events.csv', header=true, all_varchar=true)
            where updated_at < '{until}'
            qualify row_number() over (partition by booking_id order by updated_at desc) = 1""")


def dbt(*args: str, ok: bool = True) -> subprocess.CompletedProcess:
    done = run("-m", "dbt.cli.main", "--no-use-colors", *args, cwd=BOX / "transform")
    if ok and done.returncode != 0:
        lines = [ln.partition("  ")[2].strip() for ln in done.stdout.splitlines()]
        at = next((i for i, ln in enumerate(lines) if "Error" in ln or "an error" in ln), 0)
        pytest.fail("dbt failed: " + " ".join(" ".join(lines[at:at + 6]).split())[:400])
    return done


@pytest.fixture(autouse=True)
def empty_warehouse():
    DB.unlink(missing_ok=True)


class Mine:
    """The learner's own warehouse."""

    db = STACK / "warehouse" / "homestay.duckdb"

    def query(self, sql: str) -> list[tuple]:
        if not self.db.exists():
            pytest.fail("There is no stack/warehouse/homestay.duckdb yet. Do step 1 of the checkpoint.")
        try:
            return query(sql, self.db)
        except duckdb.IOException:
            pytest.fail("Your warehouse is open in another program (a dashboard, a DuckDB shell or a running pipeline). Close it and check again.")
        except duckdb.Error as e:
            pytest.fail(" ".join(str(e).split())[:300])

    def answer(self) -> list[tuple]:
        """Run the learner's checkpoint query, with rows in a fixed order and numbers comparable."""
        sql = "\n".join(ln for ln in EXERCISE.read_text().splitlines() if not ln.lstrip().startswith("--")).strip()
        if not sql:
            pytest.fail("Write your query at the end of the checkpoint file.")
        return tidy(self.query(sql))


def tidy(rows: list[tuple]) -> list[tuple]:
    def cell(value):
        return Decimal(str(value)) if isinstance(value, (int, float, Decimal)) else str(value)
    return sorted(tuple(cell(v) for v in row) for row in rows)


@pytest.fixture
def mine():
    return Mine()


@pytest.fixture
def answers() -> dict:
    found = yaml.safe_load(EXERCISE.read_text()) or {}
    need(isinstance(found, dict), "Keep the names in the file as they are, and change only the values after the colons")
    return found
