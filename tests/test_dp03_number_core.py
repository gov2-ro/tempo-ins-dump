"""DP-03: share link builder and series rules (app/static/js/number-core.js), run through Node."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node not installed")

LOAD = ("const fs=require('fs'),vm=require('vm');"
        "vm.runInThisContext(fs.readFileSync('app/static/js/number-core.js','utf8'));")


def _js(expr):
    r = subprocess.run([NODE, "-e", LOAD + f"console.log(JSON.stringify({expr}))"], cwd=ROOT,
                       env=os.environ, capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    return json.loads(r.stdout)


def test_link_keeps_metadata_order_and_raw_values():
    link = _js("NumberCore.buildLink('CLV104A_x',['IND','TIME_PERIOD'],"
               "['TIME_PERIOD','IND','OBS_VALUE'],['2019','Consum total (alcool 100%)',9.1],'ro')")
    assert link == ("/number.html?code=CLV104A_x&IND=Consum%20total%20(alcool%20100%25)"
                    "&TIME_PERIOD=2019&lang=ro")


def test_link_refused_when_a_dimension_is_missing_or_null():
    assert _js("NumberCore.buildLink('A',['X','Y'],['X','OBS_VALUE'],['1',2],'ro')") is None
    assert _js("NumberCore.buildLink('A',['X'],['X','OBS_VALUE'],[null,2],'en')") is None


def test_params_errors():
    ok = _js("NumberCore.parseParams('?code=A&X=1&Y=2&lang=en',['X','Y'])")
    assert ok == {"error": None, "filters": {"X": "1", "Y": "2"}}
    assert _js("NumberCore.parseParams('?code=A&X=1',['X','Y'])")["error"] == "incomplete"
    assert _js("NumberCore.parseParams('?code=A&X=1&Y=2&Z=3',['X','Y'])")["error"] == "invalid"
    assert _js("NumberCore.parseParams('?code=A&X=1&X=2&Y=2',['X','Y'])")["error"] == "invalid"


PERIODS = ("[{value:'2020-01',parsed:{year:2020,month:1}},{value:'2020-02',parsed:{year:2020,month:2}},"
           "{value:'2020-03',parsed:{year:2020,month:3}},{value:'2021-01',parsed:{year:2021,month:1}},"
           "{value:'2021-02',parsed:{year:2021,month:2}},{value:'2021-03',parsed:{year:2021,month:3}}]")


def _ctx(values, current, points="false"):
    return _js(f"(()=>{{const c=NumberCore.seriesContext({PERIODS},new Map({json.dumps(values)}),"
               f"'{current}',{points});"
               "const s=x=>x&&{p:x.period.value,v:x.value,abs:x.abs,pct:x.pct,points:x.points};"
               "return {previous:s(c.previous),yearAgo:s(c.yearAgo),high:c.high&&[c.high.period.value,c.high.value],"
               "low:c.low&&[c.low.period.value,c.low.value]};})()")


def test_previous_and_year_ago():
    c = _ctx([["2020-01", 10], ["2020-02", 12], ["2020-03", 11], ["2021-02", 15], ["2021-03", 22]], "2021-03")
    # 2021-02 sits right before 2021-03 in the period order; year ago is 2020-03
    assert c["previous"]["p"] == "2021-02" and c["previous"]["abs"] == 7
    assert c["yearAgo"]["p"] == "2020-03" and round(c["yearAgo"]["pct"], 6) == 100.0
    assert c["high"] == ["2021-03", 22] and c["low"] == ["2020-01", 10]


def test_a_gap_gives_no_change():
    # 2021-02 has no value: 2021-03 has no previous period; 2020-03 is absent: no year-ago change
    c = _ctx([["2020-01", 10], ["2020-02", 12], ["2021-03", 22]], "2021-03")
    assert c["previous"] is None and c["yearAgo"] is None
    # the first period has no previous period, and no year-ago period exists for it
    c = _ctx([["2020-01", 10], ["2020-02", 12]], "2020-01")
    assert c["previous"] is None and c["yearAgo"] is None


def test_points_for_percentage_measures_and_zero_base():
    c = _ctx([["2020-01", 4.0], ["2020-02", 5.5]], "2020-02", "true")
    assert c["previous"]["points"] is True and c["previous"]["abs"] == 1.5 and c["previous"]["pct"] is None
    c = _ctx([["2020-01", 0], ["2020-02", 5]], "2020-02")
    assert c["previous"]["abs"] == 5 and c["previous"]["pct"] is None


def test_annual_series_has_no_year_ago():
    c = _js("(()=>{const P=[{value:'2018',parsed:{year:2018}},{value:'2019',parsed:{year:2019}}];"
            "const c=NumberCore.seriesContext(P,new Map([['2018',1],['2019',2]]),'2019',false);"
            "return {y:c.yearAgo,p:c.previous.abs};})()")
    assert c == {"y": None, "p": 1}


def test_unit_from_dimension_or_dataset_name_bracket():
    assert _js("NumberCore.unitOf('Litri','x [Kg]')") == "Litri"
    assert _js("NumberCore.unitOf('','Consum [Litri alcool pur (100%)]')") == "Litri alcool pur (100%)"
    assert _js("NumberCore.unitOf(null,'Consum')") == ""


def test_mixed_grain_dimension_compares_like_with_like():
    # PPA103A lists "Luna decembrie 2007" right before "Trimestrul I 2008" in one time dimension.
    r = _js("(()=>{const P=[{value:'2007Q4',parsed:{year:2007,quarter:4}},{value:'2007-12',parsed:{year:2007,month:12}},"
            "{value:'2008Q1',parsed:{year:2008,quarter:1}},{value:'2008-01',parsed:{year:2008,month:1}},"
            "{value:'2008',parsed:{year:2008}}];"
            "const q=NumberCore.sameGrain(P,'2008Q1');"
            "const c=NumberCore.seriesContext(q,new Map([['2007Q4',5],['2007-12',9],['2008Q1',6]]),'2008Q1',false);"
            "return {kept:q.map(p=>p.value),prev:c.previous&&c.previous.period.value,"
            "year:NumberCore.sameGrain(P,'2008').map(p=>p.value)};})()")
    assert r == {"kept": ["2007Q4", "2008Q1"], "prev": "2007Q4", "year": ["2008"]}


SEG_P = ("[{value:'2004',parsed:{year:2004}},{value:'2005',parsed:{year:2005}},{value:'2006',parsed:{year:2006}},"
         "{value:'2005Q2',parsed:{year:2005,quarter:2}},{value:'2005Q3',parsed:{year:2005,quarter:3}},"
         "{value:'2004Q4',parsed:{year:2004,quarter:4}}]")


def _seg(current, breaks):
    return _js(f"(()=>{{const r=NumberCore.sameSegment({SEG_P},'{current}',{breaks});"
               "return {kept:r.periods.map(p=>p.value),cut:r.cut};})()")


def test_series_break_keeps_the_side_of_the_shared_point():
    leu = "[{between:['2004','2005'],first_month:7}]"
    # annual: 2005 is new lei
    assert _seg("2006", leu) == {"kept": ["2005", "2006", "2005Q3"], "cut": ["2004", "2005"]}
    assert _seg("2004", leu)["kept"] == ["2004", "2005Q2", "2004Q4"]
    # quarterly: 2005 Q2 is still old lei, Q3 is new
    assert _seg("2005Q3", leu)["kept"] == ["2005", "2006", "2005Q3"]
    assert _seg("2005Q2", leu)["kept"] == ["2004", "2005Q2", "2004Q4"]
    # no break, or a note without `between`: nothing removed
    assert _seg("2005", "[]") == {"kept": ["2004", "2005", "2006", "2005Q2", "2005Q3", "2004Q4"], "cut": None}
    assert _seg("2005", "[{}]")["cut"] is None
