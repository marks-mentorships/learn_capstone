from decimal import Decimal

from conftest import dbt, need, query, seed_raw


def test_four_clean_cities():
    seed_raw()
    dbt("build", "--select", "stg_cities")
    names = [r[0] for r in query("select city from analytics.stg_cities order by city")]
    need("Hanio" not in names, "Hanio is still there")
    need(names == [n.strip() for n in names], "A city still has a space before or after its name")
    need(names == ["Da Nang", "Hanoi", "Hoi An", "Saigon"], f"Expected Da Nang, Hanoi, Hoi An and Saigon, each once. Found: {', '.join(names)}")


def test_commission_is_a_number():
    seed_raw()
    dbt("build", "--select", "stg_cities")
    kind = query("select data_type from information_schema.columns where table_name = 'stg_cities' and column_name = 'commission_pct'")
    need(kind == [("DECIMAL(4,1)",)], "commission_pct must be decimal(4, 1)")
    found = dict(query("select city, commission_pct from analytics.stg_cities"))
    want = {"Da Nang": Decimal("10.0"), "Hanoi": Decimal("12.5"), "Hoi An": Decimal("9.5"), "Saigon": Decimal("11.0")}
    need(found == want, f"The percentages are wrong: {({k: str(v) for k, v in found.items()})}")


def test_regions_are_kept():
    seed_raw()
    dbt("build", "--select", "stg_cities")
    need(dict(query("select city, region from analytics.stg_cities")) == {"Da Nang": "Central", "Hanoi": "North", "Hoi An": "Central", "Saigon": "South"}, "A region is wrong")
