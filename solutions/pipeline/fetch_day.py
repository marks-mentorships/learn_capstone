from datetime import date

from pipeline.api_client import get_page
from pipeline.config import API_URL
from pipeline.retry import with_retry


def fetch_day(day: date, api_url: str = API_URL) -> list[dict]:
    rows = []
    page = 1
    while page is not None:
        body = with_retry(lambda: get_page(day, page, api_url))
        rows.extend(body["data"])
        page = body["next_page"]
    if len(rows) != body["total"]:
        raise ValueError(f"{day}: got {len(rows)} rows, the API reported {body['total']}")
    return rows


if __name__ == "__main__":
    print(f"2020-03-31: {len(fetch_day(date(2020, 3, 31)))} rows")
