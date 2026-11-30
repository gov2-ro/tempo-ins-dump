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
WITHHELD = ('mismatch', 'no_total')    # KS-1: INS contradicts the sum, or publishes no total for it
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
    if state in WITHHELD:
        assert body["unavailable"] and body["rows"] == []
        assert body["aggregation"]["reason"] == reason
        assert latest is None
        assert {"key": "latest", "reason": reason}.items() <= next(
            s for s in ins["suppressed"] if s["key"] == "latest").items()
        return
    # every other state serves the same summed value, in /data and in the KPI (KS-1: not 'no_total')
    assert not body.get("unavailable")
    assert {r[0]: r[-1] for r in body["rows"]}["2025"] == pytest.approx(110.0)
    assert latest is not None and latest["value"] == pytest.approx(110.0)
    assert not any(s["key"] == "latest" for s in ins["suppressed"])
    check = latest["provenance"].get("source_check")
    change = [t for t in ins["sentences"] if t.startswith(("A crescut", "A scăzut"))]
    assert change, ins["sentences"]
    if state == 'match':
        assert reason not in codes and check["value"] == 110.0
        assert not any("INS" in t for t in change)
    else:
        short = {'source_total_unchecked': 'sumă neverificată cu INS'}[reason]
        assert change[0].endswith(f"({short}).")
        assert codes.count(reason) == 1
        assert check == {'source': 'INS', 'checked': False, 'reason': reason}
        # the change KPIs rest on the same sum and carry the same caveat
        for k in ins["kpis"]:
            if k.get("provenance") and k["key"] != "latest_by_option":
                assert k["provenance"].get("source_check") == check, k["key"]


@pytest.mark.parametrize("state", list(ROWS))
def test_picking_periods_keeps_the_headline_gate(tmp_path, monkeypatch, state):
    """A filter on time only still asks for the headline sum: the same gate. Before DP-12 it
    bypassed the gate and served even a sum INS contradicts without a word."""
    client = _client(tmp_path, monkeypatch, state)
    body = _data(client, ["TIME_PERIOD"], {"TIME_PERIOD": ["2025"]})
    codes = [w["code"] for w in body["aggregation"].get("warnings") or []]
    if state in WITHHELD:
        assert body["unavailable"] and body["aggregation"]["reason"] == REASON[state]
    else:
        assert not body.get("unavailable") and len(body["rows"]) == 1
        assert body["rows"][0][-1] == pytest.approx(110.0)
        assert (REASON[state] in codes) == (state != 'match')


@pytest.mark.parametrize("state", ['unchecked', 'mismatch', 'no_total'])
def test_a_filtered_or_raw_selection_is_not_this_gate(tmp_path, monkeypatch, state):
    """The gate guards the headline series only. The share card (/number.html) reads raw cells
    (no group_by), so it never carries the caveat or the refusal."""
    client = _client(tmp_path, monkeypatch, state)
    raw = _data(client, filters={"TIME_PERIOD": ["2025"]}, limit=5)
    assert not raw.get("unavailable") and raw["rows"]
    assert not [w for w in (raw.get("aggregation") or {}).get("warnings") or []
                if w["code"] in ("source_total_unchecked", "no_source_total")]
    # a pick on another dimension is a different sum: its own policy, not this gate
    one_sex = _data(client, ["TIME_PERIOD"], {"SEX": ["Feminin"]})
    assert not [w for w in (one_sex.get("aggregation") or {}).get("warnings") or []
                if w["code"] in ("source_total_unchecked", "no_source_total")]


@pytest.mark.parametrize("state", list(ROWS))
def test_composed_headline_tile_is_refused_on_a_mismatch_or_no_total(tmp_path, monkeypatch, state):
    import app.db as appdb
    import app.services.dashboard_composer as dc
    from app.services.dataset_meta import decide_grouped, get_aggregation_context
    _client(tmp_path, monkeypatch, state)
    monkeypatch.setattr(dc, "PARQUET_DIR", tmp_path / "corpus" / "parquet")
    conn = appdb.get_conn()
    ctx = get_aggregation_context(conn, 'POPX')
    decision = decide_grouped(ctx, ['TIME_PERIOD'], {})
    probe = dc._SliceProbe(conn, 'POPX', ctx['dimensions'])
    for filters in ({}, {'TIME_PERIOD': ['2025']}):          # a tile pinned to a period too
        refusal = probe.refusal({'group_by': ['TIME_PERIOD'], 'filters': filters}, decision)
        if state in WITHHELD:
            assert refusal == {'reason': REASON[state], 'evidence': 'source_total'}
        else:
            assert refusal is None


# ------------------------------------------------- a check vouches only for its own period
def _gate(period, status, latest):
    from types import SimpleNamespace
    from app.services.dataset_meta import source_total_gate
    conn = duckdb.connect()
    conn.execute(DDL)
    conn.execute("INSERT INTO kpi_total_checks VALUES ('M', ?, 10, 10, 0, ?, NULL)", [period, status])
    weak = SimpleNamespace(dimensions=[{'column': 'REF_AREA', 'treatment': 'partition',
                                        'verification': 'profile_flat'}])
    return source_total_gate(conn, 'M', weak, latest_period=latest)


@pytest.mark.parametrize("check_period,kpi_period,expected", [
    ('2026-09', '2025', 'source_total_unchecked'),        # SOM101E: monthly check, annual KPI
    ('2025', '2026-09', 'source_total_unchecked'),        # the reverse grain
    ('2024', '2025', 'source_total_unchecked'),           # stale (HZ-5)
    ('2026', '2025', 'source_total_unchecked'),           # a newer check of another year
    ('2025', 'Anul 2025', None),                          # one period, two spellings
    ('Luna septembrie 2025', '2025-09', None),
    ('Trimestrul II 2025', '2025-Q2', None),
])
def test_a_match_vouches_only_for_the_same_period(check_period, kpi_period, expected):
    reason, check = _gate(check_period, 'match', kpi_period)
    assert reason == expected
    assert (check is None) == (expected is not None)


def test_a_mismatch_of_any_period_still_withholds():
    assert _gate('2026-09', 'mismatch', '2025')[0] == 'source_total_mismatch'
    assert _gate('2024', 'mismatch', '2025')[0] == 'source_total_mismatch'


# ------------------------------------------------- a split child's match of the KPI's period (DP-12 C)
def _parent_gate(child_rows, latest=('2025', 263714.0), parent=('2026-09', 'match')):
    from types import SimpleNamespace
    from app.services.dataset_meta import source_total_gate
    conn = duckdb.connect()
    conn.execute(DDL)
    conn.execute("CREATE TABLE dataset_splits (parent_matrix_code VARCHAR, sub_matrix_code VARCHAR)")
    conn.execute("INSERT INTO kpi_total_checks VALUES ('P', ?, 1, 1, 0, ?, NULL)", list(parent))
    for code, period, ours, status in child_rows:
        conn.execute("INSERT INTO dataset_splits VALUES ('P', ?)", [code])
        conn.execute("INSERT INTO kpi_total_checks VALUES (?, ?, ?, ?, 0, ?, NULL)",
                     [code, period, ours, ours, status])
    weak = SimpleNamespace(dimensions=[{'column': 'REF_AREA', 'treatment': 'partition',
                                        'verification': 'profile_flat'}])
    return source_total_gate(conn, 'P', weak, latest_period=latest[0], latest_value=latest[1])


def test_som101e_shape_a_child_match_of_the_same_period_and_sum_vouches():
    reason, check = _parent_gate([('P_lunar', '2026-09', 999.0, 'match'),
                                  ('P_anual', '2025', 263714.0, 'match')])
    assert reason is None
    assert check == {'source': 'INS', 'period': '2025', 'value': 263714.0, 'relative_diff': 0.0,
                     'via': 'P_anual'}


@pytest.mark.parametrize("child_rows,parent", [
    ([('P_anual', '2025', 263715.0, 'match')], ('2026-09', 'match')),     # another sum
    ([('P_anual', '2024', 263714.0, 'match')], ('2026-09', 'match')),     # another period
    ([('P_anual', '2025', 263714.0, 'mismatch')], ('2026-09', 'match')),  # the child disagrees
    ([], ('2026-09', 'match')),                                           # no child row
])
def test_otherwise_the_parent_stays_unchecked(child_rows, parent):
    assert _parent_gate(child_rows, parent=parent) == ('source_total_unchecked', None)


def test_a_parent_mismatch_still_withholds_and_no_value_means_no_fallback():
    child = [('P_anual', '2025', 263714.0, 'match')]
    assert _parent_gate(child, parent=('2026-09', 'mismatch'))[0] == 'source_total_mismatch'
    assert _parent_gate(child, latest=('2025', None))[0] == 'source_total_unchecked'


# ------------------------------------------------- KS-1: the hand-checked allow-list
def _no_total_gate(code='M'):
    from types import SimpleNamespace
    from app.services.dataset_meta import source_total_gate
    conn = duckdb.connect()
    conn.execute(DDL)
    conn.execute("INSERT INTO kpi_total_checks VALUES ('M', '2025', 10, NULL, NULL, 'unresolved', 'no_total_option:CATEGORY')")
    weak = SimpleNamespace(dimensions=[{'column': 'CATEGORY', 'treatment': 'partition',
                                        'verification': 'profile_flat'}])
    return source_total_gate(conn, code, weak, latest_period='2025')


def test_no_source_total_is_withheld_unless_the_sum_is_on_the_allow_list(monkeypatch):
    from app.services import dimension_structure as dstruct
    from app.services.dataset_meta import withholds_source_total
    monkeypatch.setattr(dstruct, '_additive', {})
    reason, check = _no_total_gate()
    assert (reason, check) == ('no_source_total', None) and withholds_source_total(reason)
    monkeypatch.setattr(dstruct, '_additive', {('M', 'CATEGORY'): 'checked'})
    assert _no_total_gate() == (None, None)                    # served, no caveat
    monkeypatch.setattr(dstruct, '_additive', {('M', 'SEX'): 'another dimension'})
    assert _no_total_gate()[0] == 'no_source_total'
    monkeypatch.setattr(dstruct, '_additive', {('OTHER', 'CATEGORY'): 'another dataset'})
    assert _no_total_gate()[0] == 'no_source_total'


def test_unchecked_stays_a_caveat_and_mismatch_stays_withheld():
    from app.services.dataset_meta import withholds_source_total
    assert not withholds_source_total('source_total_unchecked') and not withholds_source_total(None)
    assert withholds_source_total('source_total_mismatch')


def test_an_allow_listed_column_does_not_vouch_for_another_weak_summed_dimension(monkeypatch):
    """KS-1 review: the entry covers COL only. A second weak summed dimension must be listed too."""
    from types import SimpleNamespace
    from app.services import dimension_structure as dstruct
    from app.services.dataset_meta import source_total_gate
    conn = duckdb.connect()
    conn.execute(DDL)
    conn.execute("INSERT INTO kpi_total_checks VALUES ('M', '2025', 10, NULL, NULL, 'unresolved', 'no_total_option:CATEGORY')")
    two = SimpleNamespace(dimensions=[
        {'column': 'CATEGORY', 'treatment': 'partition', 'verification': 'profile_flat'},
        {'column': 'AGE', 'treatment': 'partition', 'verification': 'profile_flat'},
        {'column': 'SEX', 'treatment': 'partition', 'verification': 'verified'}])   # verified: needs no entry
    monkeypatch.setattr(dstruct, '_additive', {('M', 'CATEGORY'): 'checked'})
    assert source_total_gate(conn, 'M', two, latest_period='2025')[0] == 'no_source_total'
    monkeypatch.setattr(dstruct, '_additive', {('M', 'CATEGORY'): 'checked', ('M', 'AGE'): 'checked'})
    assert source_total_gate(conn, 'M', two, latest_period='2025') == (None, None)
