# ohtuvarasto

[![GHA workflow badge](https://github.com/ilmari21/ohtuvarasto/actions/workflows/main.yml/badge.svg)](https://github.com/ilmari21/ohtuvarasto/actions)

[![codecov](https://codecov.io/github/ilmari21/ohtuvarasto/graph/badge.svg?token=6AZW66G3H3)](https://codecov.io/github/ilmari21/ohtuvarasto)

## Warehouse web interface

Install the dependencies and start the Flask development server:

```sh
uv sync
PYTHONPATH=src uv run flask --app web run
```

Open http://127.0.0.1:5000 to create warehouses and manage their inventory.
