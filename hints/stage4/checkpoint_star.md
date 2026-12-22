## Hint 1

The city is in the dimension and the nights are in the fact. `listing_id` is in both.

## Hint 2

Group by the city. You need one `count(*)` and one `sum`.

## Hint 3

```sql
select d.city, count(*) as bookings, sum(f.nights) as nights
from analytics.fct_bookings as f
join analytics.dim_listings as d on d.listing_id = f.listing_id
group by d.city
```
