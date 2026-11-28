"""DP-11: the page year bar shows one grain of a mixed period list, a tile without that
grain draws the period of the same year, and a spatial tile ignores the page filter on its
own geo dimension (JS rules, via Node; synthetic metadata)."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")

LOAD = r"""
const fs=require('fs');global.document={addEventListener(){}};
const D=new Function(fs.readFileSync('app/static/js/dashboard-v2.js','utf8')+';return DashboardV2')();
const opt=(v,parsed,label)=>({sdmx_value:v,label:label||v,parsed});
const periods=[opt('2020',{year:2020},'Anul 2020'),opt('2020-11',{year:2020,month:11}),opt('2020-12',{year:2020,month:12}),
  opt('2021',{year:2021},'Anul 2021'),opt('2021-01',{year:2021,month:1}),opt('2021-09',{year:2021,month:9}),
  opt('2022-01',{year:2022,month:1})];
const page=Object.assign(Object.create(D.prototype),{
  metadata:{dimensions:[{dim_column_name:'TIME_PERIOD',dim_type:'time',options:periods},
    {dim_column_name:'REF_AREA',dim_type:'geo',options:[opt('Alba',{}),opt('Cluj',{})]}]},
  ui:{showsYear:y=>'year '+y,showsPeriod:l=>'shows '+l},
  tileFilters:{}, userFilters:{}, userLevels:{}, composition:{}});
"""


def _run(expr):
    r = subprocess.run([NODE, "-e", LOAD + f"console.log(JSON.stringify({expr}))"], cwd=ROOT,
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_period_for_maps_a_month_to_its_year_and_back():
    annual = ['2020', '2021']
    monthly = ['2020-11', '2020-12', '2021-01', '2021-09', '2022-01']
    got = _run(f"""[page.periodFor('2021-09',{annual}), page.periodFor('2021',{annual}),
        page.periodFor('2021',{monthly}), page.periodFor('2020',{monthly}),
        page.periodFor('2022-01',{annual}), page.periodFor('2023',{monthly})]""")
    # A month draws its year; a year draws the latest month of that year; nothing in that year: null.
    assert got == ['2021', '2021', '2021-09', '2020-12', None, None]


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_bar_keeps_one_grain_and_moves_to_the_same_year():
    got = _run("""(() => {
        const all=['2020','2020-11','2020-12','2021','2021-01','2021-09','2022-01'];
        page._yearFollow={all:{labels:all,shown:all},current:'2021',maps:new Map([['map',['2020','2021']]])};
        page.setYearGrain('annual');
        const a=[page._yearFollow.labels, page._yearFollow.current, page.periodNoteText('map')];
        page.setYearGrain('monthly');
        const m=[page._yearFollow.labels, page._yearFollow.current, page.periodNoteText('map')];
        page.setYearGrain('annual');
        return [a, m, page._yearFollow.current];
    })()""")
    assert got[0] == [['2020', '2021'], '2021', '']
    assert got[1] == [['2020-11', '2020-12', '2021-01', '2021-09', '2022-01'], '2021-09', 'year 2021']
    assert got[2] == '2021'


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_spatial_tile_ignores_the_page_filter_on_its_geo_dimension():
    got = _run("""(() => {
        page.userFilters={REF_AREA:'Cluj', SEX:'Feminin'};
        page.expandedUserFilters=()=>({REF_AREA:['Cluj'], SEX:['Feminin']});
        const spatial={id:'map',axis:'spatial',roles:{x_axis:'REF_AREA'},data:{filters:{REF_AREA:['Alba','Cluj']}}};
        const line={id:'line',axis:'temporal',roles:{x_axis:'TIME_PERIOD'},data:{filters:{}}};
        return [page.tileEffectiveFilters(spatial), page.tileEffectiveFilters(line),
                !!page.ownGeoPicks(spatial), !!page.ownGeoPicks(line)];
    })()""")
    assert got[0] == {'REF_AREA': ['Alba', 'Cluj'], 'SEX': ['Feminin']}
    assert got[1] == {'REF_AREA': ['Cluj'], 'SEX': ['Feminin']}
    assert got[2:] == [True, False]
