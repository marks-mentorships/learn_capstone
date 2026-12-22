"""Exercise: Fetch every page of a day

Your task: finish fetch_day(). It must
1. start at page 1 and keep asking for the page named in "next_page" until that is None,
2. call the API through with_retry(), so one 503 does not end the run,
3. collect the rows of every page in one list,
4. raise ValueError if the number of rows is not the "total" the API reported,
5. return the list.

The API must be running in another tab.
Try it, from the stack folder:   uv run python -m pipeline.fetch_day
You should see:                  2020-03-31: 183 rows
"""

from datetime import date

from pipeline.api_client import get_page
from pipeline.config import API_URL
from pipeline.retry import with_retry


def fetch_day(day: date, api_url: str = API_URL) -> list[dict]:
    body = with_retry(lambda: get_page(day, 1, api_url))
    return body["data"]  # TODO: this is only the first page


if __name__ == "__main__":
    print(f"2020-03-31: {len(fetch_day(date(2020, 3, 31)))} rows")
