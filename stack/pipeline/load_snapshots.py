"""Exercise: Load all three files, or none of them

The three files are full snapshots: each new file replaces the whole table. If the third file is
broken, the first two must not stay half-updated.

Your task: finish load_snapshots(). For each entry in FILES, in order:
1. check the columns with check_columns(),
2. load the file with load_csv(),
3. raise ValueError if the file had no rows.
Do it all inside one transaction: con.execute("begin") first, "commit" at the end, and
"rollback" plus `raise` if anything goes wrong. Return the row count per table as a dict.

Try it, from the stack folder:   uv run python -m pipeline.load_snapshots
You should see:
    raw.listings: 120 rows
    raw.users: 1500 rows
    raw.city_sheet: 6 rows
"""

from pipeline.check_columns import check_columns
from pipeline.config import STACK_DIR
from pipeline.load_files import load_csv
from pipeline.warehouse import connect

FILES = [
    # table, file name, delimiter, columns
    ("listings", "listings.csv", ",", ["listing_id", "listing_name", "city", "nightly_price", "listed_on"]),
    ("users", "users.csv", ",", ["user_id", "username", "country", "signed_up_on"]),
    ("city_sheet", "city_sheet.csv", ";", ["city", "region", "commission_pct"]),
]


def load_snapshots(con, source_dir=STACK_DIR / "source") -> dict[str, int]:
    counts = {}
    for table, name, delimiter, columns in FILES:
        counts[table] = load_csv(con, source_dir / name, table)
        # TODO: the delimiter, the column check, the empty-file check, and the transaction
    return counts


if __name__ == "__main__":
    with connect() as con:
        for table, rows in load_snapshots(con).items():
            print(f"raw.{table}: {rows} rows")
