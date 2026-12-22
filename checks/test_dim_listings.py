import duckdb
from conftest import DB, dbt, need, query, seed_raw


def test_one_row_per_listing():
    seed_raw()
    dbt("run", "--select", "+dim_listings")
    need(query("select count(*), count(distinct listing_id) from analytics.dim_listings") == [(120, 120)], "dim_listings must have 120 rows, one per listing")


def test_region_and_commission_are_joined():
    seed_raw()
    dbt("run", "--select", "+dim_listings")
    columns = {r[0] for r in query("select column_name from information_schema.columns where table_name = 'dim_listings'")}
    missing = {"listing_id", "listing_name", "city", "region", "commission_pct", "nightly_price", "listed_on"} - columns
    need(not missing, f"Missing columns: {', '.join(sorted(missing))}")
    need(query("select count(*) from analytics.dim_listings where region is null or commission_pct is null") == [(0,)], "Some listings have no region or commission_pct")
    need(query("select distinct region from analytics.dim_listings where city = 'Hoi An'") == [("Central",)], "Hoi An is in the region Central")


def test_a_city_missing_from_the_sheet_keeps_its_listings():
    seed_raw()
    with duckdb.connect(str(DB)) as con:
        con.execute("delete from raw.city_sheet where city = 'Hoi An'")
    dbt("run", "--select", "+dim_listings")
    need(query("select count(*) from analytics.dim_listings") == [(120,)], "With Hoi An gone from the sheet, its 15 listings disappeared. Use a left join")
    need(query("select count(*) from analytics.dim_listings where city = 'Hoi An'") == [(15,)], "With Hoi An gone from the sheet, its listings lost their city. Take city from stg_listings")
