from conftest import need, tidy


def test_the_three_tables_are_loaded(mine):
    for table, rows in (("listings", 120), ("users", 1500), ("city_sheet", 6)):
        need(mine.query(f"select count(*), count(_loaded_at) from raw.{table}") == [(rows, rows)], f"raw.{table} must have {rows} rows, each with _loaded_at")


def test_your_query(mine):
    expected = mine.query("select city, count(*) from raw.listings group by city")
    need(mine.answer() == tidy(expected), "Your query must return one row per city: the city, then its number of listings")
