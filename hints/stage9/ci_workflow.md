## Hint 1

A step has either `uses:` for a ready-made action or `run:` for a command, never both.

## Hint 2

`on:` has two keys. `push:` has `branches: [main]` under it. `pull_request:` has nothing after the colon.

## Hint 3

The second step is `- uses: astral-sh/setup-uv@v10.4.2`, the third `- run: uv venv --python 3.12`. The last three are `- run:` lines too, copied from the header.
