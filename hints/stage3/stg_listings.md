## Hint 1

Open `stg_users.sql`. This model has the same shape with other columns.

## Hint 2

`cast(listing_id as integer) as listing_id`. Name the columns one by one instead of `*`, and leave `_loaded_at` out.

## Hint 3

The two other casts are `cast(nightly_price as decimal(12, 2)) as nightly_price` and `cast(listed_on as date) as listed_on`. `listing_name` and `city` need no cast.
