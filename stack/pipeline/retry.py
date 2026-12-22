"""Exercise: Retry what is worth retrying

A 503 or a dropped connection often works a second later. A 400 never will: the request is wrong.

Your task: finish both functions.
is_temporary(error) returns True for
  - requests.ConnectionError and requests.Timeout,
  - requests.HTTPError when error.response.status_code is 500 or more,
and False for everything else.
with_retry(call, ...) runs call() and returns its result. When it raises a temporary error,
wait and try again, up to `attempts` tries in total. Wait base_delay seconds after the first
failure, then twice as long each time (0.5, 1, 2). Wait with sleep(seconds), not time.sleep, so a
test can pass its own. Raise the error itself when it is not temporary, or after the last try.

Try it, from the stack folder:
    uv run python -c "import requests; from pipeline.retry import is_temporary; print(is_temporary(requests.Timeout()))"
You should see:   True
"""

import time

import requests


def is_temporary(error: Exception) -> bool:
    return True  # TODO


def with_retry(call, attempts: int = 4, base_delay: float = 0.5, sleep=time.sleep):
    return call()  # TODO: catch requests.RequestException, decide, wait, try again
