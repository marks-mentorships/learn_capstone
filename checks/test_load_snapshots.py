import shutil

import duckdb
import pytest
from conftest import BOX, must_raise, need, query
from pipeline.load_snapshots import load_snapshots
from pipeline.warehouse import connect


@pytest.fixture
def source(tmp_path):
    return shutil.copytree(BOX / "source", tmp_path / "source")


def load(source):
    try:
        with connect() as con:
            return load_snapshots(con, source)
    except duckdb.Error as error:
        reason = str(error).splitlines()[0].split(' "')[0].strip()
    hint = "city_sheet.csv is separated by semicolons: pass the delimiter to load_csv(). " if "sniffing" in reason else ""
    pytest.fail(f"The load stopped with a DuckDB error. {hint}DuckDB said: {reason}")


def test_all_three_files_load(source):
    need(load(source) == {"listings": 120, "users": 1500, "city_sheet": 6}, "Expected 120 listings, 1500 users and 6 city_sheet rows")
    need(("Hanio", "12,5") in query("select city, commission_pct from raw.city_sheet"), "city_sheet.csv is separated by semicolons: pass the delimiter")


@pytest.mark.parametrize("broken", ["city;region\nHanoi;North\n", "city;region;commission_pct\n"], ids=["column missing", "no rows"])
def test_a_broken_file_changes_nothing(source, broken):
    load(source)
    lines = (source / "listings.csv").read_text().splitlines(keepends=True)
    (source / "listings.csv").write_text("".join(lines[:11]))
    (source / "city_sheet.csv").write_text(broken)
    with must_raise(ValueError, "city_sheet.csv is broken (a column is missing, or it has no rows), but load_snapshots() raised no ValueError"):
        load(source)
    need(query("select count(*) from raw.listings") == [(120,)], "The sheet was broken, but raw.listings changed anyway. Load all three files in one transaction")
