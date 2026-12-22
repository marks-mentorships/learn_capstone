## Hint 1

`do nothing` ignores every later version. You want `do update set`, with one line per column.

## Hint 2

Each line looks like `status = excluded.status`. List all columns except `booking_id`, and `_loaded_at` too: `excluded._loaded_at` is the time of this load. The check names any column you forgot.

## Hint 3

After the last column, without a comma: `where excluded.updated_at >= bookings.updated_at`. This is what stops 4 January from undoing 5 January.
