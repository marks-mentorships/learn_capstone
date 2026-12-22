## Hint 1

For the first test, remember the result of a query in a variable, run the day again, and compare.

## Hint 2

`stack.query("select count(*), sum(revenue) from analytics.fct_bookings")` returns a list with one tuple. Two such lists can be compared with `==`.

## Hint 3

For the second test: `paid = stack.query("select sum(cast(amount as decimal(12, 2))) from raw.bookings where status = 'paid'")`, then `assert stack.query("select sum(revenue) from analytics.mart_daily_revenue") == paid`.
