from pathlib import Path

from pipeline.config import STACK_DIR
from pipeline.warehouse import connect


def load_csv(con, path: Path, table: str, delimiter: str = ",") -> int:
    con.execute(
        f"""
        create or replace table raw.{table} as
        select *, current_timestamp as _loaded_at
        from read_csv(?, delim = ?, header = true, all_varchar = true)
        """,
        [str(path), delimiter],
    )
    return con.execute(f"select count(*) from raw.{table}").fetchone()[0]


if __name__ == "__main__":
    with connect() as con:
        rows = load_csv(con, STACK_DIR / "source" / "listings.csv", "listings")
        print(f"raw.listings: {rows} rows")
