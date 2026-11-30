"""DP-01 part 1 (option B): app/data/curated_totals.json names total options that the
label rule (TOTAL_RE) cannot recognise. Their KPI is INS's own total, never a sum."""
import json
from pathlib import Path

import duckdb
import pytest

import app.services.dimension_structure as dstruct

from fix02b_corpus import make_client

LISTED = Path(dstruct.CURATED_TOTALS_FILE)
TOTAL = "Consum total de X"


def _client(tmp_path, monkeypatch, curated):
    client = make_client(tmp_path, monkeypatch)
    corpus = tmp_path / "corpus"
    pq = str(corpus / "parquet" / "ADDX.parquet")
    tmp = str(corpus / "parquet" / "ADDX.tmp.parquet")
    c = duckdb.connect()
    c.execute(f"COPY (SELECT replace(CATEGORY, 'Total', '{TOTAL}') AS CATEGORY, TIME_PERIOD, OBS_VALUE "
              f"FROM read_parquet('{pq}')) TO '{tmp}' (FORMAT PARQUET)")
    c.close()
    Path(tmp).replace(pq)
    db = duckdb.connect(str(corpus / "metadata.duckdb"))
    db.execute(f"UPDATE dimension_options SET option_label = '{TOTAL}' WHERE option_label = 'Total'")
    db.execute(f"UPDATE sdmx_codes SET sdmx_value = '{TOTAL}', display_label_en = '{TOTAL}' "
               "WHERE sdmx_value = 'Total'")
    db.execute("CREATE TABLE kpi_total_checks (matrix_code VARCHAR PRIMARY KEY, period VARCHAR, "
               "ours DOUBLE, ins DOUBLE, rel DOUBLE, status VARCHAR, reason VARCHAR)")
    db.execute("INSERT INTO kpi_total_checks VALUES ('ADDX', '2023', 170, NULL, NULL, 'unresolved', "
               "'no_total_option:CATEGORY')")
    db.close()
    monkeypatch.setattr(dstruct, "_curated", curated)
    return client


def _latest(client):
    ins = client.get("/api/datasets/ADDX/insights").json()
    return next((k for k in ins["kpis"] if k["key"] == "latest"), None), ins


def test_listed_total_is_the_kpi(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch, {("ADDX", "CATEGORY"): TOTAL})
    latest, _ = _latest(client)
    assert latest is not None
    assert latest["value"] == pytest.approx(120.0)          # the total's own cell, not a sum
    assert latest["provenance"]["method"] == "aggregate_row"
    assert latest["provenance"]["filters"] == {"CATEGORY": [TOTAL]}


def test_unlisted_dataset_is_still_refused(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch, {})
    latest, ins = _latest(client)
    assert latest is None
    assert any(s["key"] == "latest" for s in ins["suppressed"])


def test_load_marks_the_curated_entry(tmp_path, monkeypatch):
    _client(tmp_path, monkeypatch, {("ADDX", "CATEGORY"): TOTAL})
    conn = duckdb.connect(str(tmp_path / "corpus" / "metadata.duckdb"), read_only=True)
    s = dstruct.load(conn, "ADDX")["CATEGORY"]
    assert (s["aggregate_value"], s["additive"], s["source"]) == (TOTAL, False, "curated")


# ------------------------------------------------------------------ the list itself
def _entries():
    return json.loads(LISTED.read_text(encoding="utf-8"))["totals"]


def test_list_entries_are_complete_and_unique():
    entries = _entries()
    assert entries
    for e in entries:
        assert all(isinstance(e.get(k), str) and e[k].strip() for k in ("code", "column", "option", "reason")), e
    keys = [(e["code"], e["column"]) for e in entries]
    assert len(keys) == len(set(keys))


@pytest.mark.corpus
def test_listed_options_exist_in_the_parquet():
    from app.config import PARQUET_DIR
    for e in _entries():
        path = Path(PARQUET_DIR) / f"{e['code']}.parquet"
        assert path.exists(), e
        got = duckdb.connect().execute(
            f'SELECT count(*) FROM read_parquet(?) WHERE "{e["column"]}" = ?',
            [str(path), e["option"]]).fetchone()[0]
        assert got > 0, f"{e['code']}: option not found: {e['option']!r}"


# ------------------------------------------------- KS-1: the `additive` allow-list
def _additive_entries():
    import json
    from app.services.dimension_structure import CURATED_TOTALS_FILE
    return json.loads(CURATED_TOTALS_FILE.read_text(encoding="utf-8"))["additive"]


def test_additive_entries_are_complete_and_unique():
    entries = _additive_entries()
    assert entries
    for e in entries:
        assert e.get("code") and e.get("column") and len(e.get("reason", "")) > 20, e
    keys = [(e["code"], e["column"]) for e in entries]
    assert len(keys) == len(set(keys))


def test_additive_loader_ignores_an_entry_without_a_reason(tmp_path, monkeypatch):
    import json
    from app.services import dimension_structure as dstruct
    f = tmp_path / "c.json"
    f.write_text(json.dumps({"additive": [{"code": "A", "column": "X", "reason": "ok"},
                                          {"code": "B", "column": "X"}]}))
    monkeypatch.setattr(dstruct, "CURATED_TOTALS_FILE", f)
    monkeypatch.setattr(dstruct, "_additive", None)
    assert dstruct.additive_sums() == {("A", "X"): "ok"}
    assert dstruct.additive_columns("A") == ["X"] and dstruct.additive_columns("B") == []


@pytest.mark.corpus
def test_additive_entries_name_a_code_and_a_dimension_that_exist():
    """The entry's column is a column of the parquet, and the stored check still says INS publishes
    no total (an entry for a dataset that gained a total would be stale)."""
    from app.config import PARQUET_DIR
    from app.db import get_conn
    db = get_conn()
    by_code = {(e["code"], e["column"]) for e in _additive_entries()}
    for e in _additive_entries():
        path = Path(PARQUET_DIR) / f"{e['code']}.parquet"
        assert path.exists(), e
        cols = [r[0] for r in duckdb.connect().execute(
            "DESCRIBE SELECT * FROM read_parquet(?)", [str(path)]).fetchall()]
        assert e["column"] in cols, e
        row = db.execute("SELECT status, reason FROM kpi_total_checks WHERE matrix_code = ?",
                         [e["code"]]).fetchone()
        assert row and row[0] == "unresolved" and row[1].startswith("no_total_option:"), (e, row)
        # the dimension INS has no total for is itself listed, or the entry set never serves the sum
        assert row[1].partition(":")[2] in {c for (code, c) in by_code if code == e["code"]}, (e, row)
