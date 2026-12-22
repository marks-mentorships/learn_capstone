"""Exercise: Backfill a range of days

Loading 91 days with run_daily would build the dbt models 91 times. A backfill ingests each
day, then loads the files and builds the models once.

Your task: finish backfill(). It must
1. raise ValueError if `first` is after `last`,
2. for each day from first to last, both included and oldest first: call ingest_day(day) inside
   `with record_run(day):`, and print the day and the number it returns. If a day fails, stop there.
3. then run the steps "load" and "transform" once, with run_step(step, last.isoformat()),
4. return the number of days.

The API must be running in another tab.
Try it, from the stack folder:   uv run python -m pipeline.backfill --from 2020-01-01 --to 2020-01-10
You should see:   one line per day, three raw.* row counts, the output of dbt, and last:   10 days loaded
"""

import argparse
from datetime import date, timedelta

from pipeline.ingest_bookings import ingest_day
from pipeline.run_log import record_run
from pipeline.steps import run_step


def backfill(first: date, last: date) -> int:
    raise NotImplementedError("write backfill()")  # TODO


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="first", type=date.fromisoformat, required=True)
    parser.add_argument("--to", dest="last", type=date.fromisoformat, required=True)
    args = parser.parse_args()
    print(f"{backfill(args.first, args.last)} days loaded")
