from conftest import DB, dbt, need, query, run, BOX, seed_raw


def test_dbt_can_connect():
    done = dbt("debug", ok=False)
    need("All checks passed!" in done.stdout, "dbt debug fails. Run it yourself in stack/transform and read the first error")


def test_models_land_in_the_right_place():
    seed_raw()
    dbt("build", "--select", "stg_users")
    need(DB.exists() and query("select count(*) from information_schema.tables where table_schema = 'analytics' and table_name = 'stg_users'") == [(1,)],
         "stg_users is not in the schema analytics of the file in HOMESTAY_DB. Check path and schema")


def test_the_default_path():
    (BOX / "warehouse").mkdir(exist_ok=True)
    import os
    saved = os.environ.pop("HOMESTAY_DB")
    try:
        run("-m", "dbt.cli.main", "run-operation", "run_query", "--args", "{sql: select 1}", cwd=BOX / "transform")
        run("-m", "dbt.cli.main", "debug", cwd=BOX / "transform")
    finally:
        os.environ["HOMESTAY_DB"] = saved
    need((BOX / "warehouse" / "homestay.duckdb").exists(), "Without HOMESTAY_DB, dbt must use ../warehouse/homestay.duckdb")
