import os
import sys

from conftest import STACK, need


def test_your_dashboard_shows_the_agreed_number(mine):
    mine.query("select 1 from analytics.mart_daily_revenue limit 1")  # a clear message when the file is missing or locked
    for name in [m for m in sys.modules if m.split(".")[0] in ("pipeline", "dashboard")]:
        del sys.modules[name]
    os.environ["HOMESTAY_DB"] = str(mine.db)
    sys.path.insert(0, str(STACK))
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(STACK / "dashboard" / "app.py"), default_timeout=60).run()
    need(not app.exception, "Your dashboard stopped with: " + (app.exception[0].message if app.exception else ""))
    values = {m.label: m.value for m in app.metric}
    need(values.get("Revenue") == "$1,200,000", f"Your dashboard shows {values.get('Revenue')} for the quarter, not $1,200,000. Is the whole quarter loaded?")


def test_answers(mine, answers):
    revenue, bookings = mine.query("select sum(revenue), sum(paid_bookings) from analytics.mart_daily_revenue where city = 'Hanoi'")[0]
    need(answers.get("hanoi_revenue") is not None, "hanoi_revenue is still empty")
    need(str(answers["hanoi_revenue"]).replace(",", "").replace("$", "") == f"{revenue:.0f}", "hanoi_revenue is not what the page shows for Hanoi")
    need(str(answers.get("hanoi_paid_bookings")).replace(",", "") == str(bookings), "hanoi_paid_bookings is not what the page shows for Hanoi")
    need(str(answers.get("last_day")) == "2020-03-31", "last_day is the day after Data through")
