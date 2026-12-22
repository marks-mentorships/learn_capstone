from conftest import dbt, need, query, seed_raw


def test_columns_and_types():
    seed_raw()
    dbt("run", "--select", "stg_listings")
    found = query("select column_name, data_type from information_schema.columns where table_name = 'stg_listings' order by ordinal_position")
    want = [("listing_id", "INTEGER"), ("listing_name", "VARCHAR"), ("city", "VARCHAR"), ("nightly_price", "DECIMAL(12,2)"), ("listed_on", "DATE")]
    need(sorted(found) == sorted(want), "Expected " + ", ".join(" ".join(w) for w in want) + ". Found " + ", ".join(" ".join(f) for f in found))


def test_every_listing_is_there():
    seed_raw()
    dbt("run", "--select", "stg_listings")
    need(query("select count(*), count(distinct listing_id) from analytics.stg_listings") == [(120, 120)], "stg_listings must have 120 rows, one per listing")
