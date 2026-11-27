"""DP-07: break line positions (chart-annotations.js) and the old _judet link rules (api.js), via Node."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node not installed")

LOAD = (
    "const fs=require('fs');const rd=f=>fs.readFileSync('app/static/js/'+f,'utf8');"
    "const core=new Function(rd('number-core.js')+';return NumberCore;')();"
    "const ann=new Function(rd('chart-annotations.js')+';return {breakPositions};')();"
    "const API=new Function('window',rd('api.js')+';return API;')({TEMPO_CONFIG:{}});"
    "const pos=(cats,brk)=>ann.breakPositions(cats,c=>{const m=/(\\d{4})(?:-Q(\\d))?(?:-(\\d\\d))?/.exec(c);"
    "return {year:+m[1],quarter:m[2]?+m[2]:null,month:m[3]?+m[3]:null};},brk,core).map(p=>p.x);"
)


def _js(expr):
    r = subprocess.run([NODE, "-e", LOAD + f"console.log(JSON.stringify({expr}))"], cwd=ROOT,
                       env=os.environ, capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    return json.loads(r.stdout)


def test_break_between_years():
    assert _js("pos(['2020','2021','2022','2023'],[{between:['2021','2022']}])") == [1.5]


def test_no_break_when_axis_is_on_one_side():
    assert _js("pos(['2022','2023'],[{between:['2021','2022']}])") == []
    assert _js("pos(['2018','2019','2020'],[{between:['2021','2022']}])") == []


def test_first_month_inside_a_year():
    q = "['2004-Q4','2005-Q1','2005-Q2','2005-Q3','2005-Q4']"
    assert _js(f"pos({q},[{{between:['2004','2005'],first_month:7}}])") == [2.5]


def test_two_breaks():
    assert _js("pos(['2000','2001','2002','2003'],[{between:['2000','2001']},{between:['2002','2003']}])") == [0.5, 2.5]


def test_judet_url_swap_keeps_lang_drops_filters():
    u = _js("API.codeSwapUrl('http://h/dataset-v2.html?code=AGR101B_judet&lang=en&f=%7B%7D&t=1','AGR101B_judet','AGR101B_localitate')")
    assert u == "http://h/dataset-v2.html?code=AGR101B_localitate&lang=en&t=1"
    u = _js("API.codeSwapUrl('http://h/dataset/AGR101B_judet?lang=en&f=x','AGR101B_judet','AGR101B')")
    assert u == "http://h/dataset/AGR101B?lang=en"


def test_judet_successor_only_for_judet_codes():
    out = subprocess.run(
        [NODE, "-e", LOAD + "(async()=>{const seen=[];API.fetch=async p=>{seen.push(p);"
         "if(p==='/datasets/A_localitate')throw new Error('404');return {}};"
         "console.log(JSON.stringify([await API.judetSuccessor('A_judet'),await API.judetSuccessor('B'),seen]))})()"],
        cwd=ROOT, env=os.environ, capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    assert json.loads(out.stdout) == ["A", None, ["/datasets/A_localitate", "/datasets/A"]]
