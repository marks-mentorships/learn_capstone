## Hint 1

A test that can never fail is worth nothing. Start with the two totals, one query for each.

## Hint 2

Put each total in its own `with` block, with one row and one column. Then `cross join` them, which gives one row with both numbers, and filter.

## Hint 3

The last step of the query is this. Both totals use `coalesce(sum(...), 0) as total`.

```sql
select raw_total.total as raw_revenue, mart_total.total as mart_revenue
from raw_total
cross join mart_total
where raw_total.total <> mart_total.total
```
