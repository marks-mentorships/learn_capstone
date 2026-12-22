"""Exercise: Configure the stack

The pipeline and the dashboard read their settings from here, so none of their files has a path or an
address of its own.
Tests point the stack at a temporary warehouse by setting environment variables.

Your task:
1. DB_PATH: read the environment variable HOMESTAY_DB. If it is not set, use
   STACK_DIR / "warehouse" / "homestay.duckdb". It must be a Path in both cases.
2. API_URL: read HOMESTAY_API. If it is not set, use "http://127.0.0.1:8765".

Try it, from the stack folder:   uv run python -m pipeline.config
You should see two lines, with the path of your own folder:
    warehouse: .../stack/warehouse/homestay.duckdb
    api:       http://127.0.0.1:8765
"""

import os
from pathlib import Path

STACK_DIR = Path(__file__).resolve().parent.parent
DB_PATH = Path("homestay.duckdb")  # TODO: HOMESTAY_DB, or the default above
API_URL = "http://localhost:8000"  # TODO: HOMESTAY_API, or the default above

if __name__ == "__main__":
    print(f"warehouse: {DB_PATH}")
    print(f"api:       {API_URL}")
