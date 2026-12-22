import os
import subprocess
import sys

from conftest import BOX, need

SHOW = "from pipeline import config as c; print(type(c.DB_PATH).__name__, c.DB_PATH, c.API_URL, sep='|')"


def settings(**env):
    base = {k: v for k, v in os.environ.items() if not k.startswith("HOMESTAY_")}
    done = subprocess.run([sys.executable, "-c", SHOW], cwd=BOX, env={**base, **env}, capture_output=True, text=True)
    need(done.returncode == 0, "pipeline/config.py does not import: " + done.stderr.strip().splitlines()[-1] if done.stderr else "")
    return done.stdout.strip().split("|")


def test_defaults():
    kind, db, api = settings()
    need(db == str(BOX.resolve() / "warehouse" / "homestay.duckdb"), f"Without HOMESTAY_DB, DB_PATH must be warehouse/homestay.duckdb inside the stack folder. It is {db}")
    need(api == "http://127.0.0.1:8765", f"Without HOMESTAY_API, API_URL must be http://127.0.0.1:8765. It is {api}")


def test_environment_variables_win():
    kind, db, api = settings(HOMESTAY_DB="/tmp/other.duckdb", HOMESTAY_API="http://127.0.0.1:9999")
    need(db == "/tmp/other.duckdb", "DB_PATH does not follow HOMESTAY_DB")
    need("Path" in kind, "DB_PATH must be a Path when it comes from HOMESTAY_DB too. Wrap it in Path(...)")
    need(api == "http://127.0.0.1:9999", "API_URL does not follow HOMESTAY_API")
