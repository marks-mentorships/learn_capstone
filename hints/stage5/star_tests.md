## Hint 1

The check's messages name the bad data nobody noticed. Match each one to a line in the header.

## Hint 2

A test without settings is one word in the list: `data_tests: [unique, not_null]`. A test with settings goes on its own lines, with `arguments:` under its name.

## Hint 3

For the status, write this under the `status` column of `fct_bookings`. Each level is two spaces further in.

```yaml
      - name: status
        data_tests:
          - accepted_values:
              arguments:
                values: [pending, paid, cancelled, refunded]
```

`relationships` has the same shape. The header of the file shows it.
