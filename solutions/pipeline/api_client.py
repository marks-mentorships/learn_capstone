from datetime import date, timedelta

import requests

from pipeline.config import API_URL


def get_page(day: date, page: int = 1, api_url: str = API_URL) -> dict:
    response = requests.get(
        f"{api_url}/v1/bookings",
        params={
            "updated_from": day.isoformat(),
            "updated_to": (day + timedelta(days=1)).isoformat(),
            "page": page,
        },
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    body = get_page(date(2020, 1, 4))
    print(f"page {body['page']} of {body['total_pages']}: {len(body['data'])} of {body['total']} rows")
