from datetime import date

import pipeline.fetch_day as module
from conftest import must_raise, need, start_api

DAY = date(2020, 3, 31)


def test_every_page_arrives():
    rows = module.fetch_day(DAY)
    need(len(rows) == 183, f"31 March has 183 changed bookings on 19 pages. You returned {len(rows)}")
    need(len({r["booking_id"] for r in rows}) == 183, "Some bookings are in the list twice")


def test_uses_api_url():
    other = start_api()
    need(len(module.fetch_day(date(2020, 1, 31), other.url)) == 72, "31 January has 72 changed bookings. fetch_day must work for any day")
    need(other.request_counts, "Pass api_url on to get_page(), so the requests go to that address")


def test_a_503_does_not_end_the_run(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda s: None)
    monkeypatch.setattr("pipeline.retry.with_retry.__defaults__", (4, 0.0, lambda s: None))
    api = start_api(fail_first=1)
    need(len(module.fetch_day(date(2020, 1, 4), api.url)) == 17, "The API answered 503 once per page. Call every page through with_retry()")


def test_a_short_answer_raises(monkeypatch):
    monkeypatch.setattr(module, "get_page", lambda day, page=1, api_url="": {"page": 1, "total_pages": 1, "total": 2, "next_page": None, "data": [{"booking_id": 1}]})
    with must_raise(ValueError, "The API reported a total of 2 but sent 1 row, and fetch_day() raised no ValueError"):
        module.fetch_day(DAY)
