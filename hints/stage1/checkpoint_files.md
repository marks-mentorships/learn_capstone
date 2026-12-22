## Hint 1

If the check says there is no warehouse, step 1 did not run. Run it from the `stack` folder.

## Hint 2

You want one row per city, so group by the city and count the rows of each group.

## Hint 3

`select city, count(*) as listings from raw.listings group by city`
