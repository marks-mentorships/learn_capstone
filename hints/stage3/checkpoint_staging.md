## Hint 1

The two tables share one column, the city. Build staging first: `uv run dbt build --select staging` in `stack/transform`.

## Hint 2

`from analytics.stg_listings as l join analytics.stg_cities as c on c.city = l.city`. Every column in the `select` that is not counted must be in the `group by`.

## Hint 3

```sql
select l.city, c.commission_pct, count(*) as listings
from analytics.stg_listings as l
join analytics.stg_cities as c on c.city = l.city
group by l.city, c.commission_pct
```
