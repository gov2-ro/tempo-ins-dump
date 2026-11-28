"""DP-12 (owner decision 2026-11-28): a summed headline that INS never confirmed is served with
its reason as a caveat; only a sum INS contradicts stays withheld. One synthetic corpus, four
states of kpi_total_checks: match, unchecked, no INS total, mismatch."""
import json

import duckdb
import pytest

DDL = ("CREATE TABLE kpi_total_checks (matrix_code VARCHAR PRIMARY KEY, period VARCHAR, ours DOUBLE, "
       "ins DOUBLE, rel DOUBLE, status VARCHAR, reason VARCHAR)")
ROWS = {  # the row the checker wrote for POPX, or None for "never checked"
    'match': ('POPX', '2025', 110.0, 110.0, 0.0, 'match', None),
    'unchecked': None,
    'no_total': ('POPX', '2025', 110.0, None, None, 'unresolved', 'no_total_option:AGE'),
    'mismatch': ('POPX', '2025', 110.0, 100.0, 0.1, 'mismatch', None),
}
REASON = {'match': None, 'unchecked': 'source_total_unchecked', 'no_total': 'no_source_total',
          'mismatch': 'source_total_mismatch'}


def _client(tmp_path, monkeypatch, state):
    from fix02b_corpus import make_client
    client = make_client(tmp_path, monkeypatch, structure=True)
    db = duckdb.connect(str(tmp_path / "corpus" / "metadata.duckdb"))
    db.execute(DDL)
    if ROWS[state]:
        db.execute("INSERT INTO kpi_total_checks VALUES (?, ?, ?, ?, ?, ?, ?)", list(ROWS[state]))
    db.close()
    return client


def _data(client, group_by=None, filters=None, limit=None):
    params = {"filters": json.dumps(filters or {})}
    if group_by:
        params["group_by"] = json.dumps(group_by)
    if limit:
        params["limit"] = limit
    r = client.get("/api/datasets/POPX/data", params=params)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.parametrize("state", list(ROWS))
def test_headline_series_and_kpi_follow_one_rule(tmp_path, monkeypatch, state):
    client = _client(tmp_path, monkeypatch, state)
    reason = REASON[state]
    body = _data(client, ["TIME_PERIOD"])
    ins = client.get("/api/datasets/POPX/insights").json()
    latest = next((k for k in ins["kpis"] if k["key"] == "latest"), None)
    codes = [w["code"] for w in body["aggregation"].get("warnings") or []]
    if state == 'mismatch':
        assert body["unavailable"] and body["rows"] == []
        assert body["aggregation"]["reason"] == reason
        assert latest is None
        assert {"key": "latest", "reason": reason}.items() <= next(
            s for s in ins["suppressed"] if s["key"] == "latest").items()
        return
    # every other state serves the same summed value, in /data and in the KPI
    assert not body.get("unavailable")
    assert {r[0]: r[-1] for r in body["rows"]}["2025"] == pytest.approx(110.0)
    assert latest is not None and latest["value"] == pytest.approx(110.0)
    assert not any(s["key"] == "latest" for s in ins["suppressed"])
    check = latest["provenance"].get("source_check")
    if state == 'match':
        assert reason not in codes and check["value"] == 110.0
    else:
        assert codes.count(reason) == 1
        assert check == {'source': 'INS', 'checked': False, 'reason': reason}
        # the change KPIs rest on the same sum and carry the same caveat
        for k in ins["kpis"]:
            if k.get("provenance") and k["key"] != "latest_by_option":
                assert k["provenance"].get("source_check") == check, k["key"]


@pytest.mark.parametrize("state", ['unchecked', 'mismatch'])
def test_a_filtered_or_raw_selection_is_not_this_gate(tmp_path, monkeypatch, state):
    """The gate guards the headline series only. The share card (/number.html) reads raw cells
    (no group_by), so it never carries the caveat or the refusal."""
    client = _client(tmp_path, monkeypatch, state)
    raw = _data(client, filters={"TIME_PERIOD": ["2025"]}, limit=5)
    assert not raw.get("unavailable") and raw["rows"]
    assert not [w for w in (raw.get("aggregation") or {}).get("warnings") or []
                if w["code"] in ("source_total_unchecked", "no_source_total")]


@pytest.mark.parametrize("state", list(ROWS))
def test_composed_headline_tile_is_refused_only_on_a_mismatch(tmp_path, monkeypatch, state):
    import app.db as appdb
    import app.services.dashboard_composer as dc
    from app.services.dataset_meta import decide_grouped, get_aggregation_context
    _client(tmp_path, monkeypatch, state)
    monkeypatch.setattr(dc, "PARQUET_DIR", tmp_path / "corpus" / "parquet")
    conn = appdb.get_conn()
    ctx = get_aggregation_context(conn, 'POPX')
    decision = decide_grouped(ctx, ['TIME_PERIOD'], {})
    probe = dc._SliceProbe(conn, 'POPX', ctx['dimensions'])
    refusal = probe.refusal({'group_by': ['TIME_PERIOD'], 'filters': {}}, decision)
    if state == 'mismatch':
        assert refusal == {'reason': 'source_total_mismatch', 'evidence': 'source_total'}
    else:
        assert refusal is None
