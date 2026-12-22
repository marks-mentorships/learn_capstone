## Hint 1

The kind of join decides what happens to a listing whose city is not in the sheet.

## Hint 2

Give both tables a short name, `l` and `c`, and put it in front of every column: both have a `city`.

## Hint 3

```sql
from {{ ref('stg_listings') }} as l
left join {{ ref('stg_cities') }} as c on c.city = l.city
```

Add `c.region` and `c.commission_pct` to the `select`.
