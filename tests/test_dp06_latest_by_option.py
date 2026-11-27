"""DP-06: a dimension with no total shows the latest value of each option.

Synthetic corpus: FLATX has one flat indicator dimension (TYPE, 12 options, no
total); TWOX has two such dimensions; ADDX (from fix02b_corpus) has a Total.
"""
import json

import duckdb
import pytest

import fix02b_corpus as fc

TYPES = [f"Tip {i:02d}" for i in range(1, 13)]
# 2024: Tip 01..Tip 11 = 10*i; Tip 12 has no 2024 value (only 2023).
FLATX_ROWS = ([(t, "2023", 5.0 * i) for i, t in enumerate(TYPES, 1)]
              + [(t, "2024", 10.0 * i) for i, t in enumerate(TYPES[:11], 1)])
TWOX_ROWS = [(a, b, y, 1.0 + i)
             for i, (a, b, y) in enumerate(
                 (a, b, y) for a in ("A1", "A2", "A3") for b in ("B1", "B2", "B3")
                 for y in ("2023", "2024"))]


def _add(corpus):
    """Add FLATX and TWOX to the base synthetic corpus."""
    fc._write(corpus / "parquet" / "FLATX.parquet",
              "TYPE VARCHAR, TIME_PERIOD VARCHAR, OBS_VALUE DOUBLE", FLATX_ROWS)
    fc._write(corpus / "parquet" / "TWOX.parquet",
              "DA VARCHAR, DB VARCHAR, TIME_PERIOD VARCHAR, OBS_VALUE DOUBLE", TWOX_ROWS)
    db = duckdb.connect(str(corpus / "metadata.duckdb"))
    did = db.execute("SELECT max(dimension_id) FROM dimensions").fetchone()[0]
    nid = db.execute("SELECT max(nom_item_id) FROM dimension_options").fetchone()[0]
    spec = {
        "FLATX": ("Capacitate de cazare", len(FLATX_ROWS), [
            ("TYPE", "Tip structura", "indicator", TYPES),
            ("TIME_PERIOD", "Ani", "time", ["2023", "2024"])]),
        "TWOX": ("Doua dimensiuni fara total", len(TWOX_ROWS), [
            ("DA", "Dim A", "indicator", ["A1", "A2", "A3"]),
            ("DB", "Dim B", "indicator", ["B1", "B2", "B3"]),
            ("TIME_PERIOD", "Ani", "time", ["2023", "2024"])]),
    }
    for code, (name, n, dims) in spec.items():
        db.execute("INSERT INTO matrices (matrix_code, matrix_name, matrix_name_en, "
                   "row_count, definitie) VALUES (?, ?, ?, ?, ?)", [code, name, name, n, name])
        db.execute("INSERT INTO matrix_profiles VALUES (?, 'percentage', 'x', 2022, 2025, '[]')", [code])
        for i, (col, label, dtype, opts) in enumerate(dims, 1):
            did += 1
            db.execute("INSERT INTO dimensions VALUES (?, ?, ?, ?, ?, ?)",
                       [did, code, i, label, col, len(opts)])
            for off, o in enumerate(opts):
                nid += 1
                year = int(o) if dtype == "time" else None
                db.execute("INSERT INTO dimension_options VALUES (?, ?, ?, ?, NULL)",
                           [did, nid, o, off])
                db.execute("INSERT INTO dimension_options_parsed VALUES "
                           "(?, ?, ?, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, 0.9)",
                           [nid, dtype, year])
                db.execute("INSERT INTO sdmx_codes VALUES (?, ?, ?)", [nid, o, o])
    # Profiled as flat, no total, additive unknown (what the real corpus holds).
    for code, col, opts in (("FLATX", "TYPE", TYPES), ("TWOX", "DA", ["A1", "A2", "A3"]),
                            ("TWOX", "DB", ["B1", "B2", "B3"])):
        levels = json.dumps([{"level_id": "all", "name": "toate", "kind": "flat",
                              "members": opts, "verified": False, "n": len(opts)}])
        db.execute("INSERT INTO dimension_structure VALUES (?, ?, ?, 'all', 0, NULL, "
                   "FALSE, NULL, NULL, 1.0, 1.0, 'flat', 'flat')", [code, col, levels])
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


def _ins(client, code, lang="ro"):
    r = client.get(f"/api/datasets/{code}/insights", params={"lang": lang})
    assert r.status_code == 200, r.text
    return r.json()


def _kpi(ins, key):
    return next((k for k in ins["kpis"] if k["key"] == key), None)


def test_latest_by_option_top_ten_sorted(client):
    ins = _ins(client, "FLATX")
    k = _kpi(ins, "latest_by_option")
    assert k is not None, ins
    assert k["dimension"] == "TYPE" and k["dimension_label"] == "Tip structura"
    assert k["period"] == "2024" and k["label"] == "Ultima valoare, pe Tip structura"
    values = [i["value"] for i in k["items"]]
    assert values == [110.0, 100.0, 90.0, 80.0, 70.0, 60.0, 50.0, 40.0, 30.0, 20.0]
    assert k["items"][0] == {"value_code": "Tip 11", "label": "Tip 11", "value": 110.0}
    # 11 options have a 2024 value (Tip 12 has none): 10 shown, 1 more
    assert k["more"] == 1
    assert "provenance" in k


def test_option_without_latest_value_is_left_out(client):
    k = _kpi(_ins(client, "FLATX"), "latest_by_option")
    assert "Tip 12" not in {i["label"] for i in k["items"]}


def test_suppression_stays(client):
    ins = _ins(client, "FLATX")
    assert _kpi(ins, "latest") is None
    assert any(s["key"] == "latest" and s["reason"] == "arbitrary_pin" for s in ins["suppressed"])


def test_english_label(client):
    k = _kpi(_ins(client, "FLATX", "en"), "latest_by_option")
    assert k["label"] == "Latest value, by Tip structura"


def test_two_pinned_dimensions_get_no_per_option_kpi(client):
    ins = _ins(client, "TWOX")
    assert _kpi(ins, "latest_by_option") is None
    assert any(s["key"] == "latest" for s in ins["suppressed"])


def test_dimension_with_total_keeps_the_normal_kpi(client):
    ins = _ins(client, "ADDX")
    assert _kpi(ins, "latest") is not None
    assert _kpi(ins, "latest_by_option") is None
