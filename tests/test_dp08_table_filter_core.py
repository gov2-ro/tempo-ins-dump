"""DP-08: table filter and sort rules (app/static/js/table-filter-core.js), run through Node."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node not installed")

# Columns: 0 = period, 1 = a dimension, 2 = value.
SETUP = ("const F=require('./app/static/js/table-filter-core.js');const C={timeCol:0,valCol:2};"
         "const R=[['2023','a',0],['2024','b',null],['2025','c',10]];const V=['a','b','c'];"
         "const run=tf=>F.applyFilter(R,tf,C).map(r=>r[1]);"
         "const nf=o=>Object.assign(F.newFilter(),o);")


def _js(body):
    r = subprocess.run([NODE, "-e", SETUP + f"console.log(JSON.stringify((()=>{{{body}}})()))"],
                       cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    return json.loads(r.stdout)


def test_null_value_fails_any_bound():
    got = _js("return [run(nf({min:'-5'})),run(nf({max:'50'})),run(nf({min:'-5',max:'50'})),run(nf({}))];")
    assert got == [["a", "c"], ["a", "c"], ["a", "c"], ["a", "b", "c"]]


def test_empty_bound_is_no_bound_and_zero_is_a_bound():
    got = _js("return [run(nf({min:'',max:''})),F.isActive(nf({min:''})),run(nf({max:'0'})),"
              "run(nf({min:'0'})),F.isActive(nf({min:'0'}))];")
    assert got == [["a", "b", "c"], False, ["a"], ["a", "c"], True]


def test_excel_model_untick_then_tick_again():
    got = _js("const tf=F.newFilter();F.toggle(tf,1,'b',V,false);const one=[run(tf),F.colActive(tf,1,0,2)];"
              "F.toggle(tf,1,'b',V,true);return [one,Object.keys(tf.cols),F.isActive(tf)];")
    assert got == [[["a", "c"], True], [], False]


def test_select_none_and_all():
    got = _js("const tf=F.newFilter();F.selectNone(tf,1);const none=[run(tf),F.isActive(tf)];"
              "F.selectAll(tf,1);return [none,Object.keys(tf.cols),run(tf).length];")
    assert got == [[[], True], [], 3]


def test_period_range_is_inclusive():
    got = _js("return [run(nf({from:'2024'})),run(nf({to:'2024'})),run(nf({from:'2024',to:'2024'})),"
              "F.colActive(nf({to:'2024'}),0,0,2)];")
    assert got == [["b", "c"], ["a", "b"], ["b"], True]


def test_sort_nulls_last_and_numbers_by_value():
    rows = "[['x',10],['y',null],['z',9],['w',100]]"
    got = _js(f"return [1,-1].map(dir=>F.sortRows({rows},{{col:1,dir}}).map(r=>r[1]));")
    assert got == [[9, 10, 100, None], [100, 10, 9, None]]


def test_sort_text_and_unsorted():
    got = _js("return [F.sortRows([['b'],['a']],{col:0,dir:1}),F.sortRows([['b'],['a']],null)];")
    assert got == [[["a"], ["b"]], [["b"], ["a"]]]


def test_filter_change_keeps_the_sort():
    got = _js("const tf=F.newFilter(),sort={col:2,dir:-1};F.toggle(tf,1,'b',V,false);"
              "const rows=F.sortRows(F.applyFilter(R,tf,C),sort).map(r=>r[1]);"
              "tf.min='5';return [rows,F.sortRows(F.applyFilter(R,tf,C),sort).map(r=>r[1]),sort];")
    assert got == [["c", "a"], ["c"], {"col": 2, "dir": -1}]


def test_constant_cols_need_one_non_null_value_in_all_rows():
    got = _js("return [F.constantCols([['u','a',1],['u','b',2]],[0,1]),"
              "F.constantCols([[null,'a'],[null,'b']],[0]),F.constantCols([],[0]),"
              "F.constantCols([['u'],[null]],[0])];")
    assert got == [[0], [], [], []]
