from conftest import BOX, need, query
from pipeline.load_files import load_csv
from pipeline.warehouse import connect


def load(*args):
    with connect() as con:
        return load_csv(con, *args)


def test_returns_the_row_count():
    need(load(BOX / "source" / "listings.csv", "listings") == 120, "load_csv must return the number of rows, 120 for listings.csv")


def test_every_column_is_text():
    load(BOX / "source" / "listings.csv", "listings")
    types = dict(query("select column_name, data_type from information_schema.columns where table_name = 'listings'"))
    typed = [c for c, t in types.items() if t != "VARCHAR" and c != "_loaded_at"]
    need(not typed, f"These columns are not text: {', '.join(typed)}. Use all_varchar = true")


def test_loaded_at_is_filled():
    load(BOX / "source" / "listings.csv", "listings")
    columns = [r[0] for r in query("select column_name from information_schema.columns where table_name = 'listings'")]
    need("_loaded_at" in columns, "raw.listings has no _loaded_at column")
    need(query("select count(_loaded_at) from raw.listings") == [(120,)], "_loaded_at is empty")


def test_loading_twice_replaces(tmp_path):
    load(BOX / "source" / "users.csv", "guests")
    small = tmp_path / "small.csv"
    small.write_text("user_id;username\n1;a\n2;b\n")
    need(load(small, "guests", ";") == 2, "A second load must replace the table, and use the delimiter it is given")
    need(query("select user_id, username from raw.guests order by 1") == [("1", "a"), ("2", "b")], "raw.guests does not hold the rows of the last file")
