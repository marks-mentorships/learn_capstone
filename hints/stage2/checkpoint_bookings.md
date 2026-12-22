## Hint 1

`created_at` is text. The first ten characters are the day.

## Hint 2

`substr(created_at, 1, 10)` cuts out the day. Text in this format sorts like time, so `created_at < '2020-01-08'` works.

## Hint 3

`select substr(created_at, 1, 10) as created_day, count(*) as bookings from raw.bookings where created_at < '2020-01-08' group by created_day`
