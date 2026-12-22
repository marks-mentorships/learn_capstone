## Hint 1

Fix the values first. The three Hanoi rows are only equal after the typo and the comma are gone, and then you can remove duplicates.

## Hint 2

`trim()` removes spaces, `replace(commission_pct, ',', '.')` fixes the comma, and `case ... when 'Hanio' then 'Hanoi'` fixes the typo. `select distinct` drops equal rows.

## Hint 3

```sql
select distinct
    case trim(city) when 'Hanio' then 'Hanoi' else trim(city) end as city,
    region,
    cast(replace(commission_pct, ',', '.') as decimal(4, 1)) as commission_pct
from ...
```

Keep the `from` line that is already in the file.
