"""REST /data windowing counts a locality column by its data, not as 1 (backlog, 2026-11-27).

Split children's REF_AREA_2 records option_count 0, so `_rows_per_period` counted 3,181
localities as one. POP107D_grupe_localitate grouped by 4 dimensions was not windowed and
failed with HTTP 500 at the 160MB budget. A grouped column with no recorded count now takes
its distinct count in the file; the static engine (engine/query.js rowsPerPeriod) does the same.

LOCW: 2 counties x 30 localities x 12 years = 720 rows; REF_AREA_2 declares no options.
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from at01_fixtures import add_dataset, call, make_env

ROOT = Path(__file__).resolve().parent.parent
YEARS = [(str(y), {"year": y}) for y in range(2013, 2025)]
AREAS = [("Alba", {"geo_level": "county"}), ("Cluj", {"geo_level": "county"})]
DIMS = [{"dim_column_name": "REF_AREA", "option_count": 2}, {"dim_column_name": "REF_AREA_2", "option_count": 0},
        {"dim_column_name": "TIME_PERIOD", "option_count": 12}]


def build(corpus):
    rows = [(a, f"{a} loc {i:02d}", y, float(i)) for a in ("Alba", "Cluj") for i in range(30)
            for y, _ in YEARS]
    add_dataset(corpus, "LOCW", [("REF_AREA", "Judete", "geo", AREAS), ("REF_AREA_2", "Localitati", None, []),
                                 ("TIME_PERIOD", "Ani", "time", YEARS)], rows)


@pytest.fixture
def env(tmp_path, monkeypatch):
    import app.services.data_query as dq
    monkeypatch.setattr(dq, "MAX_DATA_ROWS", 100)
    return make_env(tmp_path, monkeypatch, build)


def test_unrecorded_columns_are_the_grouped_unfiltered_ones_without_a_count():
    from app.services.data_query import _unrecorded_group_cols
    g = ["REF_AREA", "REF_AREA_2", "TIME_PERIOD"]
    assert _unrecorded_group_cols(DIMS, g, {}, "TIME_PERIOD") == ["REF_AREA_2"]
    assert _unrecorded_group_cols(DIMS, g, {"REF_AREA_2": ["Alba loc 01"]}, "TIME_PERIOD") == []
    assert _unrecorded_group_cols(DIMS, ["REF_AREA", "TIME_PERIOD"], {}, "TIME_PERIOD") == []


def test_rows_per_period_takes_the_data_count_only_where_none_is_recorded():
    from app.services.data_query import _rows_per_period
    g = ["REF_AREA", "REF_AREA_2", "TIME_PERIOD"]
    assert _rows_per_period(DIMS, g, {}, "TIME_PERIOD", 720, 12) == 2.0               # before: 0 counted as 1
    assert _rows_per_period(DIMS, g, {}, "TIME_PERIOD", 720, 12, {"REF_AREA_2": 60}) == 120.0
    assert _rows_per_period(DIMS, g, {"REF_AREA_2": ["a", "b"]}, "TIME_PERIOD", 720, 12,
                            {"REF_AREA_2": 60}) == 4.0                                 # a filter still wins
    recorded = [dict(d, option_count=7) if d["dim_column_name"] == "REF_AREA_2" else d for d in DIMS]
    assert _rows_per_period(recorded, g, {}, "TIME_PERIOD", 720, 12, {"REF_AREA_2": 60}) == 14.0
    assert _rows_per_period(DIMS, [], {}, "TIME_PERIOD", 720, 12, {"REF_AREA_2": 60}) == 60.0


def test_a_locality_grouping_is_windowed_to_the_newest_periods(env):
    e = call("query_data", dataset="LOCW", group_by=["REF_AREA", "REF_AREA_2", "TIME_PERIOD"], lang="en")
    assert e["limits"]["time_windowed"] is True
    periods = {r[2] for r in e["data"]["rows"]}
    assert periods <= {"2020", "2021", "2022", "2023", "2024"} and "2024" in periods     # 5 = the minimum window
    r = env.client.get("/api/datasets/LOCW/data",
                       params={"group_by": json.dumps(["REF_AREA", "REF_AREA_2", "TIME_PERIOD"]), "limit": "100"})
    assert r.status_code == 200
    assert {row[2] for row in r.json()["rows"]} <= {"2020", "2021", "2022", "2023", "2024"}


def test_a_county_grouping_is_not_windowed(env):
    e = call("query_data", dataset="LOCW", group_by=["REF_AREA", "TIME_PERIOD"], lang="en")
    assert e["limits"]["time_windowed"] is False and len({r[1] for r in e["data"]["rows"]}) == 12


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_the_static_engine_uses_the_same_estimate():
    js = ("import('./app/static/js/engine/query.js').then(m => { const D = " + json.dumps(DIMS) + ";"
          "const g = ['REF_AREA','REF_AREA_2','TIME_PERIOD'], loc = Array.from({length: 60}, (_, i) => 'l' + i);"
          "console.log(JSON.stringify([m.rowsPerPeriod(D, g, {}, 'TIME_PERIOD', 720, 12),"
          "m.rowsPerPeriod(D, g, {}, 'TIME_PERIOD', 720, 12, {REF_AREA_2: loc}),"
          "m.rowsPerPeriod(D, g, {REF_AREA_2: ['a','b']}, 'TIME_PERIOD', 720, 12, {REF_AREA_2: loc})])); })")
    r = subprocess.run(["node", "--input-type=module", "-e", js], cwd=ROOT, capture_output=True, text=True,
                       timeout=60)
    assert r.returncode == 0, r.stderr[-2000:]
    assert json.loads(r.stdout) == [2, 120, 4]
