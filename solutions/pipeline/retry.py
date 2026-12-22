import time

import requests


def is_temporary(error: Exception) -> bool:
    if isinstance(error, (requests.ConnectionError, requests.Timeout)):
        return True
    return isinstance(error, requests.HTTPError) and error.response.status_code >= 500


def with_retry(call, attempts: int = 4, base_delay: float = 0.5, sleep=time.sleep):
    for attempt in range(1, attempts + 1):
        try:
            return call()
        except requests.RequestException as error:
            if attempt == attempts or not is_temporary(error):
                raise
            sleep(base_delay * 2 ** (attempt - 1))
