import os
from pathlib import Path

STACK_DIR = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.environ.get("HOMESTAY_DB", STACK_DIR / "warehouse" / "homestay.duckdb"))
API_URL = os.environ.get("HOMESTAY_API", "http://127.0.0.1:8765")

if __name__ == "__main__":
    print(f"warehouse: {DB_PATH}")
    print(f"api:       {API_URL}")
