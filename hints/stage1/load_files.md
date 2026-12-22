## Hint 1

Three things are missing: an option of `read_csv`, one more column in the `select`, and the real row count.

## Hint 2

The option is `all_varchar = true`. The column is `current_timestamp as _loaded_at`. The count needs a second query on the table you just made.

## Hint 3

End with `return con.execute(f"select count(*) from raw.{table}").fetchone()[0]`. `fetchone()` returns a tuple, and `[0]` takes the number out of it.
