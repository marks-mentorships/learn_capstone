import pytest
import requests
from conftest import must_raise, need
from pipeline.retry import is_temporary, with_retry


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


def test_which_errors_are_temporary():
    for status, want in ((500, True), (503, True), (400, False), (404, False)):
        need(is_temporary(http_error(status)) is want, f"is_temporary must return {want} for an HTTPError with status {status}")
    need(is_temporary(ValueError("not a request")) is False, "is_temporary must return False for every other error, such as a ValueError")


@pytest.mark.parametrize("error", [http_error(503), requests.ConnectionError("dropped"), requests.Timeout("slow")], ids=["503", "connection", "timeout"])
def test_temporary_errors_are_retried(error):
    call, waits = Flaky(error, error), []
    try:
        result = with_retry(call, sleep=waits.append)
    except requests.RequestException:
        pytest.fail(f"with_retry gave up on a temporary error: {error}")
    need(result == "done", "with_retry must return what call() returns")
    need(waits == [0.5, 1.0], f"After two failures the waits must be 0.5 and 1.0 seconds, using sleep(). They were {waits}")


def test_base_delay_is_used():
    waits = []
    with_retry(Flaky(http_error(503), http_error(503)), base_delay=2, sleep=waits.append)
    need(waits == [2, 4], f"With base_delay=2 the waits must be 2 and 4 seconds. They were {waits}")


def test_a_wrong_request_is_not_retried():
    call = Flaky(http_error(400), http_error(400))
    with must_raise(requests.HTTPError, "A 400 must reach the caller. Raise the error again when it is not temporary"):
        with_retry(call, sleep=lambda s: None)
    need(call.calls == 1, "A 400 means the request is wrong. Do not send it again")


def test_gives_up_after_the_last_try():
    call, waits = Flaky(*[http_error(503)] * 9), []
    with must_raise(requests.HTTPError, "Every try failed, but with_retry raised no error. Raise it again after the last try"):
        with_retry(call, attempts=3, sleep=waits.append)
    need(call.calls == 3, f"attempts=3 must call 3 times in total, not {call.calls}")
    need(len(waits) == 2, "Do not wait after the last try")
