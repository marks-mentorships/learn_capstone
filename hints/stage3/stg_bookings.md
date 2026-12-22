## Hint 1

Only five of the ten columns need a cast. The header says which.

## Hint 2

Read the type names in the header again. `double` and `timestamptz` run without an error and are both wrong here.

## Hint 3

`cast(check_in as date) as check_in`, `cast(amount as decimal(12, 2)) as amount`, and `cast(created_at as timestamp) as created_at`. The other two times work the same way.
