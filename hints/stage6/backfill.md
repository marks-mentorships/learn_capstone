## Hint 1

The last day is included. Think about `<` and `<=` in your loop.

## Hint 2

`day += timedelta(days=1)` goes to the next day, also across the end of a month. The two `run_step` calls stand after the loop, not in it.

## Hint 3

`while day <= last:`, inside it `with record_run(day):` with `print(f"{day}: {ingest_day(day)} bookings changed", flush=True)`, then `day += timedelta(days=1)`. After the loop `run_step("load", last.isoformat())`, `run_step("transform", last.isoformat())` and `return (last - first).days + 1`.
