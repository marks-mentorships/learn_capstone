## Hint 1

Use a loop that counts the attempts. A `return` inside `try` leaves the loop as soon as one attempt works.

## Hint 2

In the `except` block there are two reasons to give up: this was the last attempt, or the error is not temporary. In both cases a bare `raise` sends the error on. Otherwise wait.

## Hint 3

`except requests.RequestException as error:` then `if attempt == attempts or not is_temporary(error): raise` then `sleep(base_delay * 2 ** (attempt - 1))`. In `is_temporary`, test the two connection errors with `isinstance(error, (A, B))`, and for `requests.HTTPError` return `error.response.status_code >= 500`.
