"""Exercise: Get one page from the API

Your task: finish get_page(). It must
1. send GET {api_url}/v1/bookings with the parameters updated_from, updated_to and page.
   The window is one day: updated_from is `day`, updated_to is the day after. Both are YYYY-MM-DD.
2. set timeout=10, so a hanging server cannot hang the pipeline,
3. raise an error for a 4xx or 5xx answer,
4. return the JSON body as a dict.

The API must be running in another tab:   uv run python source_api/server.py
Try it, from the stack folder:            uv run python -m pipeline.api_client
You should see:                           page 1 of 2: 10 of 17 rows
"""

from datetime import date, timedelta

import requests

from pipeline.config import API_URL


def get_page(day: date, page: int = 1, api_url: str = API_URL) -> dict:
    raise NotImplementedError("write get_page()")  # TODO: requests.get(...), check the status, return the body


if __name__ == "__main__":
    body = get_page(date(2020, 1, 4))
    print(f"page {body['page']} of {body['total_pages']}: {len(body['data'])} of {body['total']} rows")
