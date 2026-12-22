import re

from conftest import BOX, need, run

UPSERT, FACT = BOX / "pipeline" / "upsert_bookings.py", BOX / "transform" / "models" / "marts" / "fct_bookings.sql"
RECONCILE = BOX / "transform" / "tests" / "assert_revenue_matches_raw.sql"
MARTS = BOX / "transform" / "models" / "marts" / "_marts.yml"


def learner_tests() -> dict[str, str]:
    done = run("-m", "pytest", "tests/test_pipeline.py", "-v", "--tb=no")
    return dict(re.findall(r"::(test_\w+) (PASSED|FAILED|ERROR)", done.stdout))


def with_changes(changes: dict) -> dict[str, str]:
    saved = {path: path.read_text() for path in changes}
    try:
        for path, text in changes.items():
            path.write_text(text)
        return learner_tests()
    finally:
        for path, text in saved.items():
            path.write_text(text)


def test_pass_on_a_good_stack():
    found = learner_tests()
    for name in ("test_rerun_changes_nothing", "test_only_paid_bookings_count"):
        need(name in found, f"There is no test called {name}")
        need(found[name] == "PASSED", f"{name} does not pass on a correct stack")


def test_notice_an_append_instead_of_an_upsert():
    # The dbt tests would stop the run before the learner's test could see the duplicates.
    broken = UPSERT.read_text().replace("integer primary key", "integer")
    broken = re.sub(r"on conflict.*?\"\"\"", '"""', broken, flags=re.S)
    found = with_changes({UPSERT: broken, MARTS: "version: 2\n", RECONCILE: "select 1 where false\n"})
    need(found.get("test_rerun_changes_nothing") == "FAILED", "With a pipeline that adds the same rows again on every run, test_rerun_changes_nothing still passes")


def test_notice_pending_bookings_in_revenue():
    broken = re.sub(r"case when.*?end as revenue", "amount as revenue", FACT.read_text(), flags=re.S)
    mart = BOX / "transform" / "models" / "marts" / "mart_daily_revenue.sql"
    # The mart must still build: a run that stops would fail any test, also one that checks nothing.
    leaky = (mart.read_text().replace("        f.paid_date,", "        f.created_date as paid_date,")
             .replace("group by f.paid_date", "group by f.created_date").replace("where f.status = 'paid'", ""))
    assert leaky.count("f.created_date") == 2 and "f.paid_date" not in leaky
    found = with_changes({FACT: broken, mart: leaky, RECONCILE: "select 1 where false\n"})
    need(found.get("test_only_paid_bookings_count") == "FAILED", "With pending bookings counted as revenue, test_only_paid_bookings_count still passes")
