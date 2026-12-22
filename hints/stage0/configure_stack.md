## Hint 1

`os.environ` works like a dict of the variables your terminal passed in. A dict has a method that returns a default when the key is missing.

## Hint 2

`os.environ.get("HOMESTAY_API", "...")` gives the variable or the default. The variable is always text, so the path needs `Path(...)` around the whole thing.

## Hint 3

`DB_PATH = Path(os.environ.get("HOMESTAY_DB", STACK_DIR / "warehouse" / "homestay.duckdb"))`. Write `API_URL` the same way, without `Path`.
