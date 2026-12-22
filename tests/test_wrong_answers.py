"""Wrong answers that once passed their check, and correct ones that once failed.

Each case edits the solution of one exercise and runs its check. When you find another one, add a line.
"""

import shutil
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
ITEMS = {i["id"]: i for s in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"] for i in s["items"]}

CASES = [  # item, what the learner did, text in the solution, their text, should it pass?
    ("check_columns", "names only the first missing column", "missing columns {missing}", "missing columns {missing[:1]}", False),
    ("retry_requests", "does not retry a 500", ">= 500", "> 500", False),
    ("retry_requests", "ignores base_delay", "sleep(base_delay *", "sleep(0.5 *", False),
    ("fetch_day", "ignores api_url", "get_page(day, page, api_url)", "get_page(day, page)", False),
    ("upsert_bookings", "now() for _loaded_at", "excluded._loaded_at", "now()", True),
    ("upsert_bookings", "current_timestamp for _loaded_at", "excluded._loaded_at", "current_timestamp", False),
    ("stg_listings", "other column order", "    listing_name,\n    city,\n", "    city,\n    listing_name,\n", True),
    ("dim_dates", "Sunday is not a weekend day", ">= 6", "= 6", False),
    ("star_tests", "no not_null on the listing key", "      - name: listing_id\n        data_tests: [unique, not_null]", "      - name: listing_id\n        data_tests: [unique]", False),
    ("freshness", "the last run is the one with the newest day", "order by started_at desc", "order by run_day desc", False),
    ("pipeline_tests", "compares two tables that are wrong in the same way",
     "select sum(cast(amount as decimal(12, 2))) from raw.bookings where status = 'paid'", "select sum(revenue) from analytics.fct_bookings", False),
    ("pipeline_tests", "a test that cannot fail", "assert stack.query(\"select sum(revenue) from analytics.mart_daily_revenue\") == paid", "assert paid", False),
]


@pytest.mark.parametrize("item, answer, old, new, passes", CASES, ids=[f"{c[0]}: {c[1]}" for c in CASES])
def test_answer(tmp_path, monkeypatch, item, answer, old, new, passes):
    from verifier import stack
    course = tmp_path / "learn_capstone"
    for folder in ("checks", "solutions", "originals"):
        shutil.copytree(ROOT / folder, course / folder)
    shutil.copytree(ROOT / "stack", course / "stack", ignore=shutil.ignore_patterns("warehouse", "target", "logs"))
    shutil.copy2(ROOT / "curriculum.yaml", course)
    monkeypatch.setenv("COURSE_ROOT", str(course))
    monkeypatch.setattr(stack, "ROOT", course)
    exercise = ITEMS[item]["exercise"]
    solution = (ROOT / exercise.replace("stack/", "solutions/", 1)).read_text()
    assert old in solution, "the solution changed: update this case"
    (course / exercise).write_text(solution.replace(old, new))
    result = stack.StackVerifier().verify(str(course / exercise))
    assert result.tests and result.passed is passes, [(t.name, t.message) for t in result.failed_tests]
