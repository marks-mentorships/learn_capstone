## Hint 1

Both functions have the same shape: `with connect(read_only=True) as con:`, one query, `fetchall()`.

## Hint 2

One query can serve both cases: `where ? is null or city = ?`. It has two question marks, so pass the city twice: `[city, city]`. Or build two queries with an `if`.

## Hint 3

`select date_day, sum(revenue) as revenue, sum(paid_bookings) as paid_bookings from analytics.mart_daily_revenue where ? is null or city = ? group by date_day order by date_day`. For the cities, make a list out of the rows: `[row[0] for row in ...]`.
