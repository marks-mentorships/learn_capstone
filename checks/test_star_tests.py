import shutil

import duckdb
import pytest
from conftest import DB, dbt, need, seed_raw

BAD = {
    "two rows for one listing": ("dim_listings", "insert into analytics.dim_listings select * from analytics.dim_listings where listing_id = 7"),
    "a listing with no id": ("dim_listings", "insert into analytics.dim_listings select * replace (null as listing_id) from analytics.dim_listings where listing_id = 7"),  # an extra row: `relationships` must not notice it
    "a listing with no region": ("dim_listings", "update analytics.dim_listings set region = null where listing_id = 7"),
    "two rows for one booking": ("fct_bookings", "insert into analytics.fct_bookings select * from analytics.fct_bookings where booking_id = 44"),
    "a booking with no id": ("fct_bookings", "update analytics.fct_bookings set booking_id = null where booking_id = 44"),
    "a booking with no listing": ("fct_bookings", "update analytics.fct_bookings set listing_id = null where booking_id = 44"),
    "a booking for an unknown listing": ("fct_bookings", "update analytics.fct_bookings set listing_id = 999 where booking_id = 44"),
    "a booking with an unknown status": ("fct_bookings", "update analytics.fct_bookings set status = 'payed' where booking_id = 44"),
}


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """A warehouse with good data. Building it once keeps the check under a minute."""
    seed_raw()
    dbt("run")
    return shutil.copy2(DB, tmp_path_factory.mktemp("built") / "good.duckdb")


def dbt_test():
    return dbt("test", "--select", "dim_listings", "fct_bookings", "--exclude", "assert_revenue_matches_raw", ok=False)


def test_good_data_passes(built):
    shutil.copy2(built, DB)
    done = dbt_test()
    need(done.returncode == 0, "The tests fail on good data, or dbt cannot read _marts.yml. Run dbt test in stack/transform and read the error")


@pytest.mark.parametrize("problem", BAD)
def test_bad_data_is_caught(built, problem):
    shutil.copy2(built, DB)
    with duckdb.connect(str(DB)) as con:
        con.execute(BAD[problem][1])
    need(dbt_test().returncode != 0, f"No test noticed {problem}")
