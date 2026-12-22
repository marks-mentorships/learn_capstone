from datetime import date

import pipeline.ingest_bookings as module
from conftest import must_raise, need, query, run


def test_the_command_loads_a_day():
    done = run("-m", "pipeline.ingest_bookings", "--day", "2020-01-04")
    need(done.returncode == 0, "The command failed: " + (done.stderr.strip().splitlines() or ["no message"])[-1])
    need("17 bookings changed" in done.stdout, f"ingest_day must return the number of changed bookings, 17. The command printed: {done.stdout.strip()}")
    need(query("select count(*) from raw.bookings") == [(17,)], "raw.bookings must have the 17 bookings of 2020-01-04. Did you commit?")


def test_loading_a_day_twice_changes_nothing():
    module.ingest_day(date(2020, 1, 4))
    module.ingest_day(date(2020, 1, 5))
    module.ingest_day(date(2020, 1, 4))
    need(query("select status from raw.bookings where booking_id = 44") == [("paid",)], "Loading 2020-01-04 again must not undo 2020-01-05")


def test_the_warehouse_is_closed_while_fetching(monkeypatch):
    order = []
    real_fetch, real_connect = module.fetch_day, module.connect
    monkeypatch.setattr(module, "fetch_day", lambda *a, **k: order.append("fetch") or real_fetch(*a, **k))
    monkeypatch.setattr(module, "connect", lambda *a, **k: order.append("connect") or real_connect(*a, **k))
    module.ingest_day(date(2020, 1, 4))
    need(order[:1] == ["fetch"], "Fetch the rows first, then open the warehouse")


def test_a_failed_load_leaves_nothing_behind(monkeypatch):
    real = module.upsert_bookings

    def breaks(con, rows):
        real(con, rows[:5])
        raise RuntimeError("the laptop went to sleep")

    module.ingest_day(date(2020, 1, 1))
    before = query("select count(*) from raw.bookings")
    monkeypatch.setattr(module, "upsert_bookings", breaks)
    with must_raise(RuntimeError, "The load failed, but ingest_day() raised no error. Do not catch it"):
        module.ingest_day(date(2020, 1, 4))
    need(query("select count(*) from raw.bookings") == before, "Half a day was saved. Put the upsert between begin and commit")
