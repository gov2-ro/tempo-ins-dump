"""DP-08: which tooltip periods carry the series-break note (chart-annotations.js), via Node."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node not installed")

LOAD = ("const fs=require('fs'),vm=require('vm');"
        "vm.runInThisContext(fs.readFileSync('app/static/js/chart-annotations.js','utf8'));")


def _js(expr):
    r = subprocess.run([NODE, "-e", LOAD + f"console.log(JSON.stringify({expr}))"], cwd=ROOT,
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    return json.loads(r.stdout)


def test_note_sits_on_the_two_periods_next_to_the_break():
    got = _js("[3,4,5,6].map(i=>breakNoteAt(i,[{x:4.5,note:'a'}]))")
    assert got == [[], ["a"], ["a"], []]


def test_two_breaks():
    pos = "[{x:1.5,note:'a'},{x:2.5,note:'b'}]"
    assert _js(f"[0,1,2,3].map(i=>breakNoteAt(i,{pos}))") == [[], ["a"], ["a", "b"], ["b"]]


def test_empty_list():
    assert _js("[breakNoteAt(0,[]),breakNoteAt(0,undefined)]") == [[], []]
