from datetime import date

import pipeline.fetch_day as module
import pytest
from conftest import need, start_api

DAY = date(2020, 3, 31)


def test_every_page_arrives():
    rows = module.fetch_day(DAY)
    need(len(rows) == 183, f"31 March has 183 changed bookings on 19 pages. You returned {len(rows)}")
    need(len({r["booking_id"] for r in rows}) == 183, "Some bookings are in the list twice")


def test_a_day_with_one_page():
    need(len(module.fetch_day(date(2020, 1, 31), start_api().url)) > 0, "fetch_day must work for any day and api_url")


def test_a_503_does_not_end_the_run(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda s: None)
    monkeypatch.setattr("pipeline.retry.with_retry.__defaults__", (4, 0.0, lambda s: None))
    api = start_api(fail_first=1)
    need(len(module.fetch_day(date(2020, 1, 4), api.url)) == 17, "The API answered 503 once per page. Call every page through with_retry()")


def test_a_short_answer_raises(monkeypatch):
    monkeypatch.setattr(module, "get_page", lambda day, page=1, api_url="": {"data": [{"booking_id": 1}], "total": 2, "next_page": None})
    with pytest.raises(ValueError):
        module.fetch_day(DAY)
