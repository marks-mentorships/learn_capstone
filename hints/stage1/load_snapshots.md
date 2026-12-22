## Hint 1

If DuckDB says it had an error "sniffing" `city_sheet.csv`, it was told the wrong delimiter. Pass `delimiter` on to both functions.

## Hint 2

Put `con.execute("begin")` before the loop and the loop inside `try:`. In `except Exception:` run `rollback`, then a bare `raise`, so the caller still sees the error.

## Hint 3

Inside the loop: `check_columns(source_dir / name, columns, delimiter)`, then `counts[table] = load_csv(con, source_dir / name, table, delimiter)`, then `if counts[table] == 0: raise ValueError(f"{name} has no rows")`. After the `try` block: `con.execute("commit")`.
