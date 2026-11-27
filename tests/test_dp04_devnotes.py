"""DP-04: dev-notes CSV export/import and merge (app/static/js/dev-notes.js), run through Node."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node not installed")

LOAD = "const DN=require('./app/static/js/dev-notes.js');"


def _js(body):
    r = subprocess.run([NODE, "-e", LOAD + body], cwd=ROOT, env=os.environ,
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    return json.loads(r.stdout)


NOTE = ("{id:'a1',created:'2026-11-27T10:00:00.000Z',url:'http://localhost:8080/x?code=A&b=1',title:'T, \"x\"',"
        "comment:'linia 1\\nlinia 2, cu \"ghilimele\" și ăâîșț',selection:'',viewport:'360×640',status:'open',selector:''}")


def test_csv_has_bom_header_and_crlf_rows():
    out = _js(f"console.log(JSON.stringify(DN.toCsv([{NOTE}])))")
    assert out.startswith("﻿id,created,url,title,comment,selection,viewport,status,selector\r\n")
    assert out.endswith("\r\n")
    assert '"T, ""x"""' in out and '"linia 1\nlinia 2, cu ""ghilimele"" și ăâîșț"' in out


def test_round_trip_keeps_every_field():
    res = _js(f"const n={NOTE};console.log(JSON.stringify([n,DN.parseCsv(DN.toCsv([n]))[0]]))")
    assert res[0] == res[1]


def test_parse_accepts_lf_and_no_bom():
    res = _js("console.log(JSON.stringify(DN.parseCsv('id,comment\\nx,\"a\\r\\nb\"\\ny,c')))")
    assert res == [{"id": "x", "comment": "a\r\nb"}, {"id": "y", "comment": "c"}]


def test_merge_keeps_existing_and_counts_added():
    res = _js("const e=[{id:'a',comment:'mine',status:'done'}];"
              "const r=DN.merge(e,[{id:'a',comment:'theirs'},{id:'b',comment:'new',status:'weird'},{comment:'no id'}]);"
              "console.log(JSON.stringify(r))")
    assert res["added"] == 1
    assert res["notes"][0]["comment"] == "mine"
    assert res["notes"][1]["id"] == "b" and res["notes"][1]["status"] == "open"


def test_markdown_list():
    res = _js("console.log(JSON.stringify(DN.toMarkdown([{comment:'a\\nb',url:'u1',status:'open'},"
              "{comment:'c',url:'u2',status:'done'}])))")
    assert res == "- [ ] a b (u1)\n- [x] c (u2)"
