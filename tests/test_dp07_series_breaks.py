"""DP-07: no change KPI across a recorded series break (synthetic notes)."""
import pytest

import fix02b_corpus as fc
from app.services import dataset_notes, insights


def _note(between, first_month=None, codes=("ADDX",), public=True):
    data = {"between": [str(b) for b in between]}
    if first_month:
        data["first_month"] = first_month
    return {"id": "brk", "codes": list(codes), "kind": "series_break", "public": public,
            "text": {"ro": "ruptura", "en": "break"}, "data": data}


def test_between_years():
    n = [_note((2021, 2022), codes=("D",))]
    assert insights.breaks_between("D", "2021", "2022", n)
    assert insights.breaks_between("D", "2022", "2023", n) == []
    assert insights.breaks_between("D", "2019", "2021", n) == []
    assert insights.breaks_between("D", "2020", "2023", n)


def test_first_month_splits_the_year():
    n = [_note((2004, 2005), first_month=7, codes=("D",))]
    # 2005-Q2 is still the old basis, 2005-Q3 the new one
    assert insights.breaks_between("D", "2004-Q4", "2005-Q2", n) == []
    assert insights.breaks_between("D", "2005-Q2", "2005-Q3", n)
    assert insights.breaks_between("D", "2005-Q3", "2006-Q3", n) == []
    assert insights.breaks_between("D", "2005-05", "2005-07", n)
    assert insights.breaks_between("D", "2005-07", "2005-08", n) == []


def test_other_dataset_and_private_notes_are_ignored():
    assert insights.breaks_between("OTHER", "2021", "2022", [_note((2021, 2022), codes=("D",))]) == []
    assert insights.breaks_between("D", "2021", "2022", [_note((2021, 2022), codes=("D",), public=False)]) == []
    assert insights.breaks_between("D", "2021", "2022", []) == []


@pytest.fixture
def client(tmp_path, monkeypatch):
    insights._cache.clear()
    c = fc.make_client(tmp_path, monkeypatch)
    yield c
    insights._cache.clear()


def _ins(client):
    insights._cache.clear()
    r = client.get("/api/datasets/ADDX/insights", params={"lang": "ro"})
    assert r.status_code == 200, r.text
    return r.json()


def test_change_across_break_is_suppressed(client, monkeypatch):
    monkeypatch.setattr(dataset_notes, "load", lambda *a, **k: [_note((2022, 2023))])
    ins = _ins(client)
    assert not any(k["key"] == "yoy" for k in ins["kpis"])
    s = next(x for x in ins["suppressed"] if x["key"] == "yoy")
    assert s["reason"] == "series_break" and s["column"] == "brk"
    assert s["between"] == ["2022", "2023"]
    assert not any("%" in x for x in ins.get("sentences", []))


def test_change_on_one_side_is_kept(client, monkeypatch):
    monkeypatch.setattr(dataset_notes, "load", lambda *a, **k: [_note((2020, 2021))])
    ins = _ins(client)
    assert any(k["key"] == "yoy" for k in ins["kpis"])


def test_no_notes_unchanged(client, monkeypatch):
    monkeypatch.setattr(dataset_notes, "load", lambda *a, **k: [])
    ins = _ins(client)
    assert any(k["key"] == "yoy" for k in ins["kpis"])
    assert not any(x.get("reason") == "series_break" for x in ins["suppressed"])
