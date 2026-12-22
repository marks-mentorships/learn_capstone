"""Exercise: Load a CSV file into the raw layer

Your task: finish load_csv(). It must
1. create or replace the table raw.<table> with every row of the CSV file,
2. keep every column as text (all_varchar = true), so nothing is changed or lost on the way in,
3. add one more column, _loaded_at, with current_timestamp,
4. return the number of rows in the table.

DuckDB reads a CSV file with read_csv(). Values go in as ? parameters. A table name cannot be a
parameter, so it goes into the string with an f-string; it comes from our own code, not from a user.

Try it, from the stack folder:   uv run python -m pipeline.load_files
You should see:                  raw.listings: 120 rows
"""

from pathlib import Path

from pipeline.config import STACK_DIR
from pipeline.warehouse import connect


def load_csv(con, path: Path, table: str, delimiter: str = ",") -> int:
    con.execute(
        f"""
        create or replace table raw.{table} as
        select *
        from read_csv(?, delim = ?, header = true)
        """,  # TODO: every column as text, and _loaded_at
        [str(path), delimiter],
    )
    return 0  # TODO: the number of rows in raw.<table>


if __name__ == "__main__":
    with connect() as con:
        rows = load_csv(con, STACK_DIR / "source" / "listings.csv", "listings")
        print(f"raw.listings: {rows} rows")
