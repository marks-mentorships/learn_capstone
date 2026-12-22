"""Exercise: Ingest one day of bookings

Your task: finish ingest_day(). It must
1. fetch the whole day with fetch_day(), before opening the warehouse. DuckDB lets one program
   write at a time, so do not hold the file while you wait for the network.
2. open the warehouse with `with connect() as con:`,
3. upsert the rows inside one transaction ("begin" ... "commit"),
4. return how many bookings changed.

The API must be running in another tab.
Try it, from the stack folder:   uv run python -m pipeline.ingest_bookings --day 2020-01-04
You should see:                  2020-01-04: 17 bookings changed
"""

import argparse
from datetime import date

from pipeline.config import API_URL
from pipeline.fetch_day import fetch_day
from pipeline.upsert_bookings import upsert_bookings
from pipeline.warehouse import connect


def ingest_day(day: date, api_url: str = API_URL) -> int:
    raise NotImplementedError("write ingest_day()")  # TODO


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=date.fromisoformat, required=True, help="YYYY-MM-DD")
    args = parser.parse_args()
    print(f"{args.day}: {ingest_day(args.day)} bookings changed")
