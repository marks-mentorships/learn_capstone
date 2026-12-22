import csv
from pathlib import Path


def check_columns(path: Path, expected: list[str], delimiter: str = ",") -> None:
    with open(path, newline="") as f:
        found = next(csv.reader(f, delimiter=delimiter), [])
    missing = [c for c in expected if c not in found]
    extra = [c for c in found if c not in expected]
    if missing or extra:
        raise ValueError(f"{path.name}: missing columns {missing}, unexpected columns {extra}")
