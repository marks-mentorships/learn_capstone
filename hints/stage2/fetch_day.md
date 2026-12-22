## Hint 1

You do not know the number of pages before you start. Loop until the API says there is no next page.

## Hint 2

Start with `rows = []` and `page = 1`. In the loop, add the page's rows with `rows.extend(body["data"])` and move on with `page = body["next_page"]`. If the loop never ends, that last line is missing.

## Hint 3

`while page is not None:` then `body = with_retry(lambda: get_page(day, page, api_url))`, the two lines from hint 2, and after the loop `if len(rows) != body["total"]: raise ValueError(...)`, then `return rows`.
