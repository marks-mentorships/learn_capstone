## Hint 1

`range` leaves its end out, like `range()` in Python. Which end gives you 31 March as the last day?

## Hint 2

Put the scaffold's `select` into `with days as (...)`, then select from `days` and add the three columns.

## Hint 3

The range ends at `date '2020-04-01'`. The three new columns:

```sql
cast(date_trunc('month', date_day) as date) as month_start,
dayname(date_day) as day_name,
isodow(date_day) >= 6 as is_weekend
```
