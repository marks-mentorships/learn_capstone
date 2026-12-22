import duckdb
import pytest
from conftest import BOX, DB, dbt, need, seed_raw
from pipeline.run_log import CREATE_TABLE
from streamlit.testing.v1 import AppTest


@pytest.fixture(autouse=True)
def warehouse(empty_warehouse):
    seed_raw()
    dbt("run")
    record("2020-03-31", "success", 1)


def record(day, status, hour):
    with duckdb.connect(str(DB)) as con:
        con.execute("create schema if not exists ops")
        con.execute(CREATE_TABLE)
        con.execute("insert into ops.pipeline_runs (run_id, run_day, status, started_at) values (?, ?, ?, ?)",
                    [str(hour), day, status, f"2020-04-01 0{hour}:00:00+00"])


def open_app():
    app = AppTest.from_file(str(BOX / "dashboard" / "app.py"), default_timeout=60).run()
    need(not app.exception, "The dashboard stopped with: " + (app.exception[0].message if app.exception else ""))
    return app


def metric(app, label):
    found = [m.value for m in app.metric if m.label == label]
    need(found, f'There is no st.metric("{label}", ...)')
    return found[0]


def test_the_totals():
    app = open_app()
    need(metric(app, "Revenue") == "$1,200,000", f"Revenue for all cities must read $1,200,000. It reads {metric(app, 'Revenue')}")
    need(metric(app, "Paid bookings") == "4,779", f"Paid bookings must read 4,779. It reads {metric(app, 'Paid bookings')}")


def test_the_city_filter():
    app = open_app()
    boxes = [s for s in app.selectbox if s.label == "City"]
    need(boxes, 'There is no st.selectbox("City", ...)')
    need(boxes[0].options == ["All cities", "Da Nang", "Hanoi", "Hoi An", "Saigon"], f"The choices must be All cities and the four cities. They are {boxes[0].options}")
    boxes[0].select("Hanoi").run()
    need(metric(app, "Revenue") == "$461,677", f"With Hanoi chosen, revenue must read $461,677. It reads {metric(app, 'Revenue')}")
    need(metric(app, "Paid bookings") == "1,861", f"With Hanoi chosen, paid bookings must read 1,861. It reads {metric(app, 'Paid bookings')}")


def test_the_chart():
    need(open_app().get("vega_lite_chart"), "There is no st.line_chart on the page")


def test_the_definition_is_on_the_page():
    captions = " ".join(c.value.lower() for c in open_app().caption if "data through" not in c.value.lower())
    need("revenue" in captions and "paid" in captions, "Add an st.caption that says what revenue means")


def test_freshness_is_shown():
    app = open_app()
    need(any("Data through 2020-03-31" in c.value for c in app.caption), "Show the freshness message with st.caption when the level is ok")
    need(not app.warning, "Do not show a warning when the last run succeeded")
    record("2020-04-01", "failed", 2)
    need(any("did not finish" in w.value for w in open_app().warning), "The last run failed, but the page shows no st.warning with the message")
