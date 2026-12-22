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
    con.execute("begin")
    try:
        for table, name, delimiter, columns in FILES:
            check_columns(source_dir / name, columns, delimiter)
            counts[table] = load_csv(con, source_dir / name, table, delimiter)
            if counts[table] == 0:
                raise ValueError(f"{name} has no rows")
    except Exception:
        con.execute("rollback")
        raise
    con.execute("commit")
    return counts


if __name__ == "__main__":
    with connect() as con:
        for table, rows in load_snapshots(con).items():
            print(f"raw.{table}: {rows} rows")
