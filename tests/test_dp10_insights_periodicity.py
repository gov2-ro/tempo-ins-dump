"""DP-10: insights show one periodicity when TIME_PERIOD mixes years and quarters.

Synthetic corpus: MIXG holds 2021..2025 and 2021-Q1..2026-Q2; ANNG holds the
years alone; QTRG holds the quarters alone.
"""
import duckdb
import pytest

import fix02b_corpus as fc

YEARS = [str(y) for y in range(2021, 2026)]
QUARTERS = [f"{y}-Q{q}" for y in range(2021, 2027) for q in range(1, 5)
            if (y, q) <= (2026, 2)]
VALUES = {**{y: 100.0 + 10 * i for i, y in enumerate(YEARS)},
          **{p: 20.0 + i for i, p in enumerate(QUARTERS)}}
SETS = {"MIXG": YEARS + QUARTERS, "ANNG": YEARS, "QTRG": QUARTERS}


def _add(corpus):
    db = duckdb.connect(str(corpus / "metadata.duckdb"))
    did = db.execute("SELECT max(dimension_id) FROM dimensions").fetchone()[0]
    nid = db.execute("SELECT max(nom_item_id) FROM dimension_options").fetchone()[0]
    for code, periods in SETS.items():
        fc._write(corpus / "parquet" / f"{code}.parquet",
                  "TIME_PERIOD VARCHAR, OBS_VALUE DOUBLE", [(p, VALUES[p]) for p in periods])
        db.execute("INSERT INTO matrices (matrix_code, matrix_name, matrix_name_en, row_count, "
                   "definitie) VALUES (?, ?, ?, ?, ?)", [code, code, code, len(periods), code])
        db.execute("INSERT INTO matrix_profiles VALUES (?, 'count', 'x', 2021, 2026, '[]')", [code])
        did += 1
        db.execute("INSERT INTO dimensions VALUES (?, ?, 1, 'Perioade', 'TIME_PERIOD', ?)",
                   [did, code, len(periods)])
        for off, p in enumerate(periods):
            nid += 1
            q = int(p[-1]) if "Q" in p else None
            db.execute("INSERT INTO dimension_options VALUES (?, ?, ?, ?, NULL)",
                       [did, nid, p, off])
            db.execute("INSERT INTO dimension_options_parsed VALUES "
                       "(?, 'time', ?, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, 0.9)",
                       [nid, int(p[:4])])
            if q:
                db.execute("UPDATE dimension_options_parsed SET quarter = ? "
                           "WHERE nom_item_id = ?", [q, nid])
            db.execute("INSERT INTO sdmx_codes VALUES (?, ?, ?)", [nid, p, p])
    db.close()


@pytest.fixture
def client(tmp_path, monkeypatch):
    real = fc.build_corpus

    def build(tp, structure=False):
        corpus = real(tp, True)
        _add(corpus)
        return corpus
    monkeypatch.setattr(fc, "build_corpus", build)
    return fc.make_client(tmp_path, monkeypatch)


def _kpis(client, code):
    r = client.get(f"/api/datasets/{code}/insights", params={"lang": "ro"})
    assert r.status_code == 200, r.text
    return {k["key"]: k for k in r.json()["kpis"]}


def test_mixed_dataset_shows_years_only(client):
    k = _kpis(client, "MIXG")
    latest = k["latest"]
    assert (latest["period"], latest["value"]) == ("2025", 140.0)
    assert latest["sparkline_periods"] == YEARS
    assert latest["provenance"]["granularity"] == "annual"
    assert latest["provenance"]["granularity_omitted"] == ["quarterly"]
    assert k["yoy"]["provenance"]["comparison"]["from_period"] == "2024"
    assert k["yoy"]["value"] == 7.7  # 130 → 140, one decimal
    assert k["overall"]["since"] == "2021"
    assert k["overall"]["value"] == pytest.approx(40.0)


def test_one_periodicity_is_unchanged(client):
    mixed, years = _kpis(client, "MIXG"), _kpis(client, "ANNG")
    assert "granularity" not in years["latest"]["provenance"]
    for key in ("latest", "yoy", "overall"):
        assert years[key]["value"] == mixed[key]["value"]


def test_quarters_only_stay_quarterly(client):
    k = _kpis(client, "QTRG")
    assert k["latest"]["period"] == "2026-Q2"
    assert k["latest"]["value"] == VALUES["2026-Q2"]
    assert k["latest"]["sparkline_periods"] == QUARTERS[-12:]
    assert k["overall"]["since"] == "2021-Q1"
    assert "granularity" not in k["latest"]["provenance"]
