import argparse
from datetime import date

from pipeline.config import API_URL
from pipeline.fetch_day import fetch_day
from pipeline.upsert_bookings import upsert_bookings
from pipeline.warehouse import connect


def ingest_day(day: date, api_url: str = API_URL) -> int:
    rows = fetch_day(day, api_url)
    with connect() as con:
        con.execute("begin")
        upsert_bookings(con, rows)
        con.execute("commit")
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=date.fromisoformat, required=True, help="YYYY-MM-DD")
    args = parser.parse_args()
    print(f"{args.day}: {ingest_day(args.day)} bookings changed")
