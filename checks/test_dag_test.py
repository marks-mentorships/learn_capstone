import pytest
from conftest import BOX, need, run

DAG = BOX / "dags" / "homestay_daily.py"
GOOD = DAG.read_text()
BROKEN = {
    "an import that fails": GOOD.replace("import pendulum", "import pendulum_is_missing as pendulum"),
    "transform before load": GOOD.replace("ingest >> load >> transform", "ingest >> transform >> load"),
    "a fixed date instead of {{ ds }}": GOOD.replace("{{{{ ds }}}}", "2020-01-01"),
}


def learner_test(source: str):
    DAG.write_text(source)
    try:
        return run("-m", "pytest", "tests/test_dag.py", "-q")
    finally:
        DAG.write_text(GOOD)


def test_passes_on_a_good_dag():
    done = learner_test(GOOD)
    need(done.returncode == 0, "Your test fails on a correct DAG: " + next((ln[1:].strip() for ln in done.stdout.splitlines() if ln.startswith("E  ")), "it could not run"))


@pytest.mark.parametrize("problem", BROKEN)
def test_fails_on_a_broken_dag(problem):
    assert BROKEN[problem] != GOOD
    need(learner_test(BROKEN[problem]).returncode == 1, f"Your test did not notice {problem}")
