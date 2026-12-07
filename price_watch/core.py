"""Price Watch core functions. See SPEC.md for the full rules.

Each function below has a docstring that describes what it must do.
Ask your AI coding assistant to implement them one at a time, then run `pytest`.
"""
from pathlib import Path

import duckdb


def load_prices(csv_path: str | Path, parquet_path: str | Path) -> duckdb.DuckDBPyConnection:
    """Task 1. Load the CSV into an in-memory DuckDB table called `prices`,
    with typed columns (week_ending DATE, city TEXT, item TEXT, unit TEXT, price_rs DOUBLE),
    write the same table to `parquet_path`, and return the connection.
    Empty prices must stay NULL (never 0)."""
    raise NotImplementedError


def price_change(con: duckdb.DuckDBPyConnection, item: str, start: str, end: str) -> dict:
    """Task 2. Percent change of `item` between the weeks `start` and `end` (YYYY-MM-DD), per city.
    See SPEC.md for the exact return value, sorting, rounding and error rules."""
    raise NotImplementedError


def city_summary(con: duckdb.DuckDBPyConnection) -> list[tuple[str, int, int]]:
    """Task 3. One row per city: (city, rows, missing_prices), sorted by city name."""
    raise NotImplementedError
