## Hint 1

You need two lists: the names in `expected` that are not in `found`, and the names in `found` that are not in `expected`.

## Hint 2

`missing = [c for c in expected if c not in found]`. Write `extra` the other way round. Raise only when one of them has something in it.

## Hint 3

`if missing or extra: raise ValueError(f"{path.name}: missing columns {missing}, unexpected columns {extra}")`
