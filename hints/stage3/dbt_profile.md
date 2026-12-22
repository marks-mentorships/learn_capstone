## Hint 1

`:memory:` is a database that disappears when dbt ends. dbt needs the file your pipeline fills.

## Hint 2

`env_var` takes two values: the name of the variable and a default. The whole `{{ ... }}` needs double quotes around it in YAML, so use single quotes inside.

## Hint 3

```yaml
path: "{{ env_var('HOMESTAY_DB', '../warehouse/homestay.duckdb') }}"
schema: analytics
```

Then run `uv run dbt debug` from `stack/transform` and read the `path:` line.
