"""DP-10: detect_trends reads one periodicity of a mixed TIME_PERIOD."""
import json

import duckdb
import pytest

import detect_trends as dt

# A jump in 2020, so the series has a breakpoint to find.
ANNUAL = {2012 + i: v for i, v in enumerate(
    [100.0, 102.0, 104.0, 106.0, 108.0, 110.0, 112.0, 114.0, 180.0, 182.0, 184.0, 186.0])}
ANNUAL_ROWS = [(str(y), v) for y, v in ANNUAL.items()]
QUARTER_ROWS = [(f"{y}-Q{q}", v / 4) for y, v in ANNUAL.items() for q in range(1, 5)]
KEYS = ("trend_direction", "trend_slope", "breakpoint_years", "max_value_year",
        "min_value_year", "yoy_growth_latest")


def _run(tmp_path, rows, granularity="annual", name="t"):
    path = tmp_path / f"{name}.parquet"
    con = duckdb.connect()
    con.execute("CREATE TABLE t (TIME_PERIOD VARCHAR, OBS_VALUE DOUBLE)")
    con.executemany("INSERT INTO t VALUES (?, ?)", rows)
    con.execute(f"COPY t TO '{path}' (FORMAT parquet)")
    got = dt.process_dataset(con, name, str(path), "TIME_PERIOD", None, granularity)
    return {k: got[k] for k in KEYS} | {"has_seasonality": got["has_seasonality"]}


def test_quarters_beside_years_change_nothing(tmp_path):
    years = _run(tmp_path, ANNUAL_ROWS, name="a")
    mixed = _run(tmp_path, ANNUAL_ROWS + QUARTER_ROWS, name="m")
    assert mixed == years
    assert json.loads(years["breakpoint_years"]) == [2020]


def test_incomplete_last_year_is_left_out(tmp_path, capsys):
    # Two years only as annual rows: the quarters are the pick.
    rows = ANNUAL_ROWS[:2] + QUARTER_ROWS + [("2024-Q1", 46.0), ("2024-Q2", 46.0)]
    got = _run(tmp_path, rows, "quarterly")
    assert json.loads(got["breakpoint_years"]) == [2020]
    assert got["min_value_year"] == 2012 and got["max_value_year"] == 2023
    assert "incomplete years left out: 2024" in capsys.readouterr().out


def test_monthly_only_keeps_a_partial_year(tmp_path):
    rows = [(f"{y}-{m:02d}", 10.0) for y in (2021, 2022, 2023) for m in range(1, 13)]
    got = _run(tmp_path, rows + [("2024-01", 10.0)], "monthly")
    assert got["min_value_year"] == 2024
    assert got["max_value_year"] == 2021
    assert got["yoy_growth_latest"] == pytest.approx(-91.6667, abs=1e-3)


def test_legacy_parquet_keeps_one_periodicity(tmp_path):
    con = duckdb.connect()
    con.execute("CREATE TABLE dimension_options_parsed (nom_item_id INTEGER, dim_type VARCHAR, "
                "year INTEGER, quarter INTEGER, month INTEGER)")
    con.execute("CREATE TABLE t (per_nom_id INTEGER, value DOUBLE)")
    nid = 0
    for y in (2020, 2021, 2022):
        for q in (None, 1, 2, 3, 4):
            nid += 1
            con.execute("INSERT INTO dimension_options_parsed VALUES (?, 'time', ?, ?, NULL)",
                        [nid, y, q])
            value = 100.0 * (y - 2019) if q is None else 25.0 * (y - 2019)
            con.execute("INSERT INTO t VALUES (?, ?)", [nid, value])
    path = tmp_path / "v2.parquet"
    con.execute(f"COPY t TO '{path}' (FORMAT parquet)")
    got = dt.process_dataset(con, "v2", str(path), "per_nom_id", None, "annual")
    # 100, 200, 300: the quarters would double each year.
    assert got["yoy_growth_latest"] == pytest.approx(50.0)
    assert got["trend_slope"] == pytest.approx(0.5)


def test_legacy_table_without_periodicity_columns(tmp_path, capsys):
    con = duckdb.connect()
    con.execute("CREATE TABLE dimension_options_parsed (nom_item_id INTEGER, dim_type VARCHAR, "
                "year INTEGER)")
    con.execute("INSERT INTO dimension_options_parsed VALUES (1,'time',2020),(2,'time',2021)")
    path = tmp_path / "old.parquet"
    con.execute(f"COPY (SELECT * FROM (VALUES (1, 10.0), (2, 20.0)) v(per_nom_id, value)) "
                f"TO '{path}' (FORMAT parquet)")
    got = dt.process_dataset(con, "old", str(path), "per_nom_id", None, "annual")
    assert got["yoy_growth_latest"] == pytest.approx(100.0)
    assert "periodicity unknown" in capsys.readouterr().out
