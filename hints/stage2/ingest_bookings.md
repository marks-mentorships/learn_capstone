## Hint 1

Four steps, in this order: fetch, open, save, count. You already wrote the first and the third.

## Hint 2

`with connect() as con:` closes the warehouse for you. A `begin` that never reaches `commit` is undone when the connection closes.

## Hint 3

`rows = fetch_day(day, api_url)`, then inside the `with` block `con.execute("begin")`, `upsert_bookings(con, rows)`, `con.execute("commit")`. Return `len(rows)` after it.
