"""Acceptance tests for Price Watch. Do not change these tests to make them pass:
change the code. (You may ADD tests of your own in another file.)"""
from pathlib import Path

import pytest

from price_watch.core import city_summary, load_prices, price_change

DATA = Path(__file__).resolve().parent.parent / "data" / "food-prices.csv"


@pytest.fixture(scope="module")
def parquet_path(tmp_path_factory):
    return tmp_path_factory.mktemp("out") / "prices.parquet"


@pytest.fixture(scope="module")
def con(parquet_path):
    return load_prices(DATA, parquet_path)


def test_row_count(con):
    assert con.execute("SELECT COUNT(*) FROM prices").fetchone()[0] == 576


def test_types(con):
    types = {row[0]: row[1] for row in con.execute("DESCRIBE prices").fetchall()}
    assert types["week_ending"] == "DATE"
    assert types["price_rs"] == "DOUBLE"


def test_missing_stays_null(con):
    nulls = con.execute("SELECT COUNT(*) FROM prices WHERE price_rs IS NULL").fetchone()[0]
    zeros = con.execute("SELECT COUNT(*) FROM prices WHERE price_rs = 0").fetchone()[0]
    assert nulls == 12 and zeros == 0


def test_parquet_written(con, parquet_path):
    import duckdb
    n = duckdb.connect().execute(f"SELECT COUNT(*) FROM read_parquet('{parquet_path}')").fetchone()[0]
    assert n == 576


def test_onions_change(con):
    result = price_change(con, "Onions", "2026-08-06", "2026-10-22")
    rows = result["rows"]
    assert [r["city"] for r in rows][:2] == ["Quetta", "Multan"]
    quetta = rows[0]
    assert quetta["old"] == pytest.approx(84.46)
    assert quetta["new"] == pytest.approx(144.68)
    assert quetta["pct_change"] == pytest.approx(71.3)
    assert rows[-1]["city"] == "Lahore" and rows[-1]["pct_change"] == pytest.approx(35.6)
    assert result["missing"] == []


def test_item_is_case_insensitive(con):
    a = price_change(con, "onions", "2026-08-06", "2026-10-22")
    b = price_change(con, "Onions", "2026-08-06", "2026-10-22")
    assert a == b


def test_missing_city_is_reported_not_zero(con):
    result = price_change(con, "Rice (IRRI-6/9)", "2026-08-06", "2026-10-22")
    assert "Lahore" in result["missing"]
    assert all(r["city"] != "Lahore" for r in result["rows"])
    assert len(result["rows"]) == 5


def test_unknown_item_gives_clear_error(con):
    with pytest.raises(ValueError, match="Unknown item"):
        price_change(con, "Mangoes", "2026-08-06", "2026-10-22")


def test_unknown_week_gives_clear_error(con):
    with pytest.raises(ValueError, match="No data for week"):
        price_change(con, "Onions", "2026-08-07", "2026-10-22")


def test_city_summary(con):
    summary = city_summary(con)
    assert len(summary) == 6
    assert summary[0] == ("Islamabad", 96, 0)
    assert ("Lahore", 96, 12) in summary
