# Pages, windows and retries

The listings, users and city sheet came as files. Bookings come from the app's **API**: a server that answers requests with JSON. On your laptop it is a small stand-in, `source_api/server.py`.

Start it in a second terminal tab, from `~/learn_capstone/stack`, and leave it running:

```bash
uv run python source_api/server.py
```

## Ask for what changed, not for everything

Tuan does not download every booking every day. He asks for the bookings that changed in one **window** of time:

```text
http://127.0.0.1:8765/v1/bookings?updated_from=2020-01-04&updated_to=2020-01-05&page=1
```

`updated_from` is included. `updated_to` is not. So this window is 4 January only. The next window starts on 5 January, and two days never overlap.

## Pages and next_page

The API sends at most 10 bookings in one answer. Such a part is a **page**. 17 bookings changed on 4 January, so that day has two pages.

![The request for 4 January gives two pages. Page 1 holds 10 bookings and next_page 2. Page 2 holds 7 bookings and next_page null. Both say total 17.](../../images/stage2/api_windows/01_two_pages.png)

Each answer has these fields next to the bookings in `data`:

| Field | Meaning | Page 1 | Page 2 |
|---|---|---|---|
| `page` | the page you got | 1 | 2 |
| `total_pages` | how many pages the window has | 2 | 2 |
| `total` | how many bookings the window has | 17 | 17 |
| `next_page` | the page to ask for next | 2 | `null` |

`null` in JSON becomes `None` in Python. It means: stop.

**The trap:** if you read page 1 only, you get 10 bookings of 17. No error appears. Every total built on them is too low.

A loop that follows `next_page`, here on a pretend API of three letters:

```python
pages = {1: (["a", "b"], 2), 2: (["c"], None)}

rows = []
page = 1
while page is not None:
    letters, next_page = pages[page]
    rows.extend(letters)
    print("page", page, "gave", letters, "next is", next_page)
    page = next_page
print(rows)
```

```text
page 1 gave ['a', 'b'] next is 2
page 2 gave ['c'] next is None
['a', 'b', 'c']
```

`rows.extend(letters)` adds every item of one list to another.

## Status codes

Every answer starts with a **status code**.

| Code | Meaning | What to do |
|---|---|---|
| 2xx, such as 200 | it worked | use the answer |
| 4xx, such as 400 | your request is wrong | fix the request. Sending it again changes nothing |
| 5xx, such as 503 | the server has a problem | wait, then try again |

## Send a request with requests

```python
response = requests.get(url, params={"updated_from": "2020-01-04"}, timeout=10)
response.raise_for_status()
body = response.json()
```

- `params` is a dict. `requests` adds it to the address after the `?`.
- `timeout=10` gives up when the server is silent for 10 seconds. Without it, your program can wait for ever.
- `requests` does not stop on a 4xx or 5xx by itself. `raise_for_status()` turns such an answer into a `requests.HTTPError`.
- `response.json()` turns the body into a Python dict.

The request above has no `updated_to`, so it is wrong. `raise_for_status()` says so:

```text
requests.exceptions.HTTPError: 400 Client Error: Bad Request for url: http://127.0.0.1:8765/v1/bookings?updated_from=2020-01-04
```

A server that is not running gives no status code at all. You get `requests.ConnectionError`. A silent one gives `requests.Timeout`. Both are kinds of `requests.RequestException`, and so is `HTTPError`.

## Retry with a growing wait

A 503 or a dropped connection often works a moment later. So try again, but only for errors that can get better. A 400 never will.

Wait longer after each failure, so a busy server gets room to recover:

```python
base_delay = 0.5
for attempt in range(1, 4):
    print(f"after attempt {attempt}, wait {base_delay * 2 ** (attempt - 1)} s")
```

```text
after attempt 1, wait 0.5 s
after attempt 2, wait 1.0 s
after attempt 3, wait 2.0 s
```

After the last attempt there is no wait. Give up and raise the error.

## Passing a function to a function

A retry helper must call your request again and again. So you give it the function itself, not its result. A **lambda** is a small function without a name:

```python
def twice(task):
    print("first go:", task())
    print("second go:", task())


def greet(name):
    return f"hello {name}"


twice(lambda: greet("An"))
```

```text
first go: hello An
second go: hello An
```

`lambda: greet("An")` does not run `greet` yet. `twice` runs it each time it writes `task()`. Your `with_retry(call)` works the same way.

## Check the count against total

After the last page, count your rows. If the number is not `total`, something is missing. Stop with an error. A loud failure is better than a quiet wrong number.

## Worked example: an API that fails twice

Stop your API with `Ctrl + C`. Start it again so it answers 503 to the first two requests for each address:

```bash
uv run python source_api/server.py --fail-first 2
```

In your other tab, send the same request three times. Keep the quotes: the shell reads `?` and `&` in its own way without them.

```bash
curl -i "http://127.0.0.1:8765/v1/bookings?updated_from=2020-01-04&updated_to=2020-01-05&page=1"
```

`-i` shows the status line and headers too. The first and the second answer:

```text
HTTP/1.0 503 Service Unavailable
Server: BaseHTTP/0.6 Python/3.12.14
Date: Tue, 22 Dec 2026 13:12:37 GMT
Content-Type: application/json
Content-Length: 27

{
  "error": "try again"
}
```

The third answer, cut after the first booking. Your dates will differ.

```text
HTTP/1.0 200 OK
Server: BaseHTTP/0.6 Python/3.12.14
Date: Tue, 22 Dec 2026 13:12:37 GMT
Content-Type: application/json
Content-Length: 3145

{
  "page": 1,
  "total_pages": 2,
  "total": 17,
  "next_page": 2,
  "data": [
    {
      "booking_id": 17,
      "user_id": 1007,
      "listing_id": 72,
      "check_in": "2020-02-08",
      "nights": 3,
      "amount": "284.26",
      "status": "paid",
      "created_at": "2020-01-02T08:00:17Z",
      "paid_at": "2020-01-04T21:00:17Z",
      "updated_at": "2020-01-04T21:00:17Z"
    },
```

Stop this API with `Ctrl + C` and start it again without `--fail-first`.

## Common mistakes

- No `raise_for_status()`: an error body looks like a good answer.
- Reading page 1 only: 10 bookings instead of 17.
- Asking for page numbers until something breaks. Page 3 of 4 January answers 400, `"page must be 1 to 2"`. Stop when `next_page` is `None`.
- Retrying a 400. It fails the same way each time.
- Writing `with_retry(get_page(...))`. That runs the request first. Write `with_retry(lambda: get_page(...))`.
- `Connection refused`: the API is not running in the other tab.

Press `n` and do the exercise.
