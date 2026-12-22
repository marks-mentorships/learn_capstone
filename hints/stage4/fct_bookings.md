## Hint 1

Start with the two dates: they are the times from staging, cast to `date`.

## Hint 2

The rule for `revenue` needs `case when ... then ... else ... end`. Without `else 0`, the other bookings get an empty value.

## Hint 3

```sql
case when status = 'paid' then amount else 0 end as revenue,
cast(created_at as date) as created_date,
cast(paid_at as date) as paid_date
```
