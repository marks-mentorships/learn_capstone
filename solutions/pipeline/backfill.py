import argparse
from datetime import date, timedelta

from pipeline.ingest_bookings import ingest_day
from pipeline.run_log import record_run
from pipeline.steps import run_step


def backfill(first: date, last: date) -> int:
    if first > last:
        raise ValueError(f"--from {first} is after --to {last}")
    day = first
    while day <= last:
        with record_run(day):
            print(f"{day}: {ingest_day(day)} bookings changed", flush=True)
        day += timedelta(days=1)
    run_step("load", last.isoformat())
    run_step("transform", last.isoformat())
    return (last - first).days + 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="first", type=date.fromisoformat, required=True)
    parser.add_argument("--to", dest="last", type=date.fromisoformat, required=True)
    args = parser.parse_args()
    print(f"{backfill(args.first, args.last)} days loaded")
