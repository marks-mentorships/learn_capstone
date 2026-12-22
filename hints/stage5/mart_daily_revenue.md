## Hint 1

Start with the days and the cities, not with the bookings. Then no day can be missing.

## Hint 2

Three steps: a list of cities, the paid sums per `paid_date` and city, and at the end `dim_dates` cross joined to the cities and left joined to the sums.

## Hint 3

The last step of the query is this. In `paid`, filter on `f.status = 'paid'`.

```sql
select
    d.date_day,
    c.city,
    coalesce(p.revenue, 0) as revenue,
    coalesce(p.paid_bookings, 0) as paid_bookings
from {{ ref('dim_dates') }} as d
cross join cities as c
left join paid as p on p.paid_date = d.date_day and p.city = c.city
```
