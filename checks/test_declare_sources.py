import yaml
from conftest import EXERCISE, dbt, need, seed_raw


def test_the_four_sources():
    done = dbt("ls", "--resource-type", "source", ok=False)
    found = {line.rsplit(".", 1)[-1] for line in done.stdout.split() if line.startswith("source:")}
    if not found:  # a model may name a source that is not declared yet, and then dbt lists nothing
        found = {t["name"] for s in yaml.safe_load(EXERCISE.read_text())["sources"] if s["name"] == "raw" for t in s["tables"]}
    missing = {"listings", "users", "city_sheet", "bookings"} - found
    need(not missing, f"These tables are not declared in the source raw: {', '.join(sorted(missing))}")


def test_models_can_read_them():
    seed_raw()
    dbt("build", "--select", "staging")
