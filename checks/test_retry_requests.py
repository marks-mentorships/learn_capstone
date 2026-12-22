import pytest
import requests
from conftest import need
from pipeline.retry import with_retry


def http_error(status):
    response = requests.Response()
    response.status_code = status
    return requests.HTTPError(f"status {status}", response=response)


class Flaky:
    """Raises the given errors, one per call, then returns "done"."""

    def __init__(self, *errors):
        self.errors, self.calls = list(errors), 0

    def __call__(self):
        self.calls += 1
        if self.errors:
            raise self.errors.pop(0)
        return "done"


@pytest.mark.parametrize("error", [http_error(503), requests.ConnectionError("dropped"), requests.Timeout("slow")], ids=["503", "connection", "timeout"])
def test_temporary_errors_are_retried(error):
    call, waits = Flaky(error, error), []
    try:
        result = with_retry(call, sleep=waits.append)
    except requests.RequestException:
        pytest.fail(f"with_retry gave up on a temporary error: {error}")
    need(result == "done", "with_retry must return what call() returns")
    need(waits == [0.5, 1.0], f"After two failures the waits must be 0.5 and 1.0 seconds, using sleep(). They were {waits}")


def test_a_wrong_request_is_not_retried():
    call = Flaky(http_error(400), http_error(400))
    with pytest.raises(requests.HTTPError):
        with_retry(call, sleep=lambda s: None)
    need(call.calls == 1, "A 400 means the request is wrong. Do not send it again")


def test_gives_up_after_the_last_try():
    call, waits = Flaky(*[http_error(503)] * 9), []
    with pytest.raises(requests.HTTPError):
        with_retry(call, attempts=3, sleep=waits.append)
    need(call.calls == 3, f"attempts=3 must call 3 times in total, not {call.calls}")
    need(len(waits) == 2, "Do not wait after the last try")
