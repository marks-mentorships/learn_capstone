## Hint 1

One row with three sums. Each sum looks at other rows of the same table.

## Hint 2

DuckDB can filter inside a sum: `sum(amount) filter (where status = 'paid')`. `sum(case when ... then amount end)` works too.

## Hint 3

One query does it.

```sql
select
    sum(amount) filter (where status = 'paid') as marketing,
    sum(amount) filter (where status in ('paid', 'pending')) as sales,
    sum(revenue) as agreed
from analytics.fct_bookings
```
