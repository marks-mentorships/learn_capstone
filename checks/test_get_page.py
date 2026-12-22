from datetime import date

import requests
from conftest import API, must_raise, need, start_api
from pipeline.api_client import get_page


def test_reads_the_page_you_ask_for():
    first, second = get_page(date(2020, 1, 4)), get_page(date(2020, 1, 4), 2)
    need(isinstance(first, dict), "Return the JSON body as a dict: response.json()")
    need((first["page"], first["total"]) == (1, 17), "Page 1 of 2020-01-04 must report 17 rows in total. Is updated_to the next day?")
    need(second["page"] == 2, "get_page(day, 2) must ask for page 2")


def test_the_last_day_of_a_month():
    need(get_page(date(2020, 1, 31))["page"] == 1, "The day after 31 January is 1 February. Use timedelta(days=1)")


def test_uses_api_url():
    other = start_api()
    get_page(date(2020, 1, 4), 1, other.url)
    need(sum(other.request_counts.values()) == 1, "Send the request to api_url, not to a fixed address")


def test_an_error_answer_raises():
    with must_raise(requests.HTTPError, "The API answered 400, but get_page() raised no error. Call response.raise_for_status()"):
        get_page(date(2020, 1, 4), 99, API.url)


def test_has_a_timeout(monkeypatch):
    seen = {}
    real = requests.Session.request
    monkeypatch.setattr(requests.Session, "request", lambda self, *a, **k: seen.update(k) or real(self, *a, **k))
    get_page(date(2020, 1, 4))
    need(seen.get("timeout") == 10, "Set timeout=10 on the request")
