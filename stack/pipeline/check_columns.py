"""Exercise: Stop when a file has changed shape

Someone renames a column in the sheet, and every number built on it goes wrong without an error.
Check the header before loading.

Your task: finish check_columns(). It must
1. read the first line of the file and split it by the delimiter,
2. do nothing if the names are exactly the expected ones, in any order,
3. raise ValueError if a column is missing or a new one appeared. The message must name
   every missing column and every unexpected column.

Try it, from the stack folder:
    uv run python -c "from pathlib import Path; from pipeline.check_columns import check_columns; check_columns(Path('source/users.csv'), ['user_id', 'email'])"
You should see, at the end of a traceback:
    ValueError: users.csv: missing columns ['email'], unexpected columns ['username', 'country', 'signed_up_on']
"""

import csv
from pathlib import Path


def check_columns(path: Path, expected: list[str], delimiter: str = ",") -> None:
    with open(path, newline="") as f:
        found = next(csv.reader(f, delimiter=delimiter), [])
    # TODO: compare `found` with `expected` and raise ValueError when they differ
