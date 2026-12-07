# Price Watch: specification

A small command-line tool that answers: **"How much did the price of an item change between 2 weeks, in each city?"**

Data: `data/food-prices.csv`: **real** weekly average prices from the Pakistan Bureau of Statistics (Sensitive Price Indicator), 6 cities × 8 items × 12 weeks (6 Aug – 22 Oct 2026), 576 rows. Columns: `week_ending, city, item, unit, price_rs`. 12 prices are empty: PBS did not collect rice (IRRI-6/9) in Lahore.

## Task 1: `load_prices(csv_path, parquet_path)`
- Load the CSV into an in-memory DuckDB table `prices` with types: `week_ending DATE, city TEXT, item TEXT, unit TEXT, price_rs DOUBLE`.
- Empty prices stay **NULL**. Never replace them with 0.
- Write the table to `parquet_path` (Parquet format) and return the DuckDB connection.

## Task 2: `price_change(con, item, start, end)`
- `item` is matched **case-insensitively** ("onions" = "Onions").
- Returns a dict: `{"rows": [...], "missing": [...]}`.
  - `rows`: one dict per city that has a price in **both** weeks: `{"city", "old", "new", "pct_change"}`, where `pct_change = (new − old) / old × 100`, **rounded to 1 decimal**. Sorted by `pct_change`, largest first.
  - `missing`: the names of cities without a price in one or both weeks, sorted A–Z. They are **not** in `rows` (a missing price is not 0).
- Errors (raise `ValueError` with these exact starting words):
  - item not in the data → `"Unknown item: <item>. Known items: <list>"`
  - week not in the data → `"No data for week <date>"`

## Task 3: `city_summary(con)`
- Returns a list of tuples `(city, rows, missing_prices)`, one per city, sorted by city name.

## Task 4: command line
- `python -m price_watch ITEM START END` prints one line per city: city, old price, new price, percent change (with a % sign), in the same order as `rows`; then, if any, a line `Missing data: <cities>`.
- Errors are printed as one clear line (no Python traceback) and the program exits with code 1.

## Definition of done
- `pytest` passes (all tests in `tests/test_price_watch.py`).
- You read and understood every line the AI wrote, and you can explain it.
- No secrets, no absolute paths from your own computer, no unused code.
- One commit per task, with a message that says what changed.
