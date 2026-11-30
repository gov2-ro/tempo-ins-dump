"""UX round 1 (dataset page): placeholder text, slim header, line defaults, ranking top 10,
and the rule that the default selection is a Total whenever the data holds one."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node not installed")


def run_node(script, timeout=60):
    r = subprocess.run([NODE, "-e", script], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


# ---------------------------------------------------------------- UX-5

@needs_node
def test_table_placeholder_before_and_after_scroll():
    script = """
    const fs=require('fs');
    const wrap={innerHTML:''}, box={classList:{remove(){}}};
    global.document={addEventListener(){},
      getElementById:id=>id==='dbv2-table-wrap'?wrap:box};
    let cb=null;
    global.IntersectionObserver=function(f){cb=f;this.observe=()=>{};this.disconnect=()=>{};};
    const m=new Function(fs.readFileSync('app/static/js/dashboard-v2.js','utf8')
      +';return {DashboardV2,UI_STRINGS}')();
    const ctx={ui:m.UI_STRINGS.ro,renderTable(){this.rendered=true}};
    m.DashboardV2.prototype.showTable.call(ctx);
    const before={html:wrap.innerHTML,rendered:ctx.rendered===true};
    cb([{isIntersecting:false}]);
    const idle=ctx.rendered===true;
    cb([{isIntersecting:true}]);
    console.log(JSON.stringify({before,idle,after:ctx.rendered===true,
      deferred:m.UI_STRINGS.ro.tableDeferred,loading:m.UI_STRINGS.ro.loading,
      en:m.UI_STRINGS.en.tableDeferred}));
    """
    got = run_node(script)
    assert got["deferred"] in got["before"]["html"]
    assert got["loading"] not in got["before"]["html"]
    assert got["before"]["rendered"] is False and got["idle"] is False
    assert got["after"] is True
    assert got["en"] == "The data table loads when you scroll to it."


# ---------------------------------------------------------------- UX-3

def _details_case(client, monkeypatch, url, summary_bits, derived_key):
    import re
    from app.services import attribution as att, dataset_notes
    monkeypatch.setattr(dataset_notes, "for_code",
                        lambda code, lang="ro": [{"id": "X", "kind": "series_break", "text": "Ruptură test"}])
    h = client.get(url).text
    m = re.search(r'<details class="dbv2-ssr-details"><summary>(.*?)</summary>(.*?)</details>(.*?)</section>',
                  h, re.S)
    assert m, "disclosure missing"
    summary, inner, after = m.groups()
    for bit in summary_bits:
        assert bit in summary
    for cls in ("dbv2-ssr-notes", "Ruptură test", "dbv2-ssr-facts", "TEMPO Online"):
        assert cls in inner
    assert "dbv2-ssr-source" not in inner
    assert after.count('class="dbv2-ssr-source') == 2
    assert att.DERIVED_LINE[derived_key] in after


def test_ssr_details_hold_notes_and_facts_not_licence(tmp_path, monkeypatch):
    import sys
    sys.path.insert(0, str(ROOT / "tests"))
    from fix02b_corpus import make_client
    client = make_client(tmp_path, monkeypatch)
    _details_case(client, monkeypatch, "/dataset/INCX", ["Note (1)", "ruptură de serie"], "ro")
    _details_case(client, monkeypatch, "/dataset/INCX?lang=en",
                  ["Notes (1) and dataset details", "includes a series break"], "en")


def test_header_has_no_internal_pills():
    js = (ROOT / "app/static/js/dashboard-v2.js").read_text(encoding="utf-8")
    for gone in ("dashboard v2", "archetype", "renderTags"):
        assert gone not in js


# ---------------------------------------------------------------- UX-2

@needs_node
def test_long_series_default_to_lines():
    script = """
    const fs=require('fs'),vm=require('vm');
    vm.runInThisContext(fs.readFileSync('app/static/js/utils.js','utf8'));
    const dims=n=>[{dim_column_name:'TIME_PERIOD',dim_type:'time',option_count:n}];
    const mk=(type,views,def)=>({id:'t',chart_type:type,roles:{x_axis:'TIME_PERIOD',series:'S'},views,default_view:def});
    const run=(c,n)=>{const r=preferBarViews({charts:[c]},dims(n)).charts[0];return [r.default_view,r.views.join(',')]};
    console.log(JSON.stringify({
      long:run(mk('heatmap',['lines','heatmap'],'lines'),201),
      edge:run(mk('heatmap',['lines','heatmap'],'lines'),40),
      stackedLong:run(mk('heatmap',['lines','stacked','heatmap'],'stacked'),201),
      areaLong:run(mk('area_stacked',['lines','stacked','heatmap'],'stacked'),201),
      noLines:run(mk('heatmap',['heatmap'],'heatmap'),201)}));
    """
    got = run_node(script)
    assert got["long"] == ["lines", "bars,grouped,lines,heatmap"]
    assert got["edge"][0] == "grouped"
    assert got["stackedLong"][0] == "lines"
    assert got["areaLong"][0] == "stacked"
    assert got["noLines"][0] == "bars"


@needs_node
def test_line_axis_fits_data():
    script = """
    const fs=require('fs'),vm=require('vm');
    vm.runInThisContext(fs.readFileSync('app/static/js/utils.js','utf8'));
    vm.runInThisContext(fs.readFileSync('app/static/js/chart-factory.js','utf8'));
    let option; global.echarts={init:()=>({setOption:o=>{option=o;}})};
    const data={columns:['TIME_PERIOD','SEX','OBS_VALUE'],column_labels:{},rows:[
      ['2020','F',11.1e6],['2021','F',11.0e6],['2020','M',10.6e6],['2021','M',10.5e6]]};
    const y=(cfg,force)=>{createTimeSeriesChart({},{time_dim:'TIME_PERIOD',series_dim:'SEX',...cfg},data,{},force);
      return option.yAxis.scale===true};
    console.log(JSON.stringify({line:y({primary_chart:'line',_scaleY:true}),
      plain:y({primary_chart:'line'}),
      bar:y({primary_chart:'bar_vertical',_scaleY:true},'bar'),
      area:y({primary_chart:'area_stacked',_scaleY:true})}));
    """
    assert run_node(script) == {"line": True, "plain": False, "bar": False, "area": False}


# ---------------------------------------------------------------- UX-4

@needs_node
def test_ranking_top_n_cap():
    script = """
    const fs=require('fs'),vm=require('vm');
    for (const f of ['utils','chart-factory','chart-new-types']) vm.runInThisContext(fs.readFileSync('app/static/js/'+f+'.js','utf8'));
    let option, width=1000;
    global.echarts={init:()=>({setOption:o=>{option=o;},getDom:()=>({clientWidth:width})})};
    const mk=n=>({columns:['C','OBS_VALUE'],column_labels:{},
      rows:[...Array.from({length:n},(_,i)=>['Cat '+i,100+i]),['Total',99999]]});
    const run=(n,cfg,w=1000)=>{width=w;createHorizontalBarChart({},{x_axis_dim:'C',...cfg},mk(n),{});return option};
    const top=run(30,{_topN:10});
    console.log(JSON.stringify({
      topData:top.yAxis.data, topLabels:top.series[0].label.show,
      all:run(30,{_rankAll:true}).yAxis.data.length, plain:run(30,{}).yAxis.data.length,
      sixty:run(60,{}).yAxis.data.length, sixtyAll:run(160,{_rankAll:true}).yAxis.data.length,
      wide:run(30,{_topN:10},1000).grid.left, narrow:run(30,{_topN:10},200).grid.left,
      mid:run(30,{_topN:10},390).grid.left}));
    """
    got = run_node(script)
    assert len(got["topData"]) == 10 and "Total" not in got["topData"]
    assert got["topData"][-1] == "Cat 29" and got["topData"][0] == "Cat 20"
    assert got["topLabels"] is True
    assert (got["all"], got["plain"], got["sixty"], got["sixtyAll"]) == (30, 30, 40, 150)
    assert (got["wide"], got["narrow"], got["mid"]) == (280, 120, 156)


@needs_node
def test_ranking_state_round_trips():
    script = """
    const fs=require('fs');
    global.document={addEventListener(){}};
    global.window={location:new URL('http://x/dataset/A/?t='+encodeURIComponent('{"horizontal_bar":{"a":1}}'))};
    global.localStorage={getItem:()=>null};
    const D=new Function(fs.readFileSync('app/static/js/dashboard-v2.js','utf8')+';return DashboardV2')();
    const page=new D();
    const out={read:page.tileAll.horizontal_bar===true};
    global.window.history={replaceState(a,b,u){out.url=String(u)}};
    page.composition={charts:[{id:'horizontal_bar'},{id:'other'}]};
    page.syncURL();
    out.written=decodeURIComponent(out.url).includes('"a":1');
    console.log(JSON.stringify(out));
    """
    got = run_node(script)
    assert got["read"] is True and got["written"] is True


# ---------------------------------------------------------------- UX-1
# The default selection is a Total whenever the data holds one (no behaviour change here).

from app.services import dashboard_composer as dc  # noqa: E402

YEARS = ["2021", "2022", "2023"]
AREAS = [f"Judet {i}" for i in range(6)]


def _dim(col, dtype, labels):
    return {"dim_column_name": col, "dim_label": col, "dim_type": dtype, "option_count": len(labels),
            "options": [{"label": l, "sdmx_value": l} for l in labels]}


def _compose(act_options, struct=None):
    dims = [_dim("REF_AREA", "geo", AREAS), _dim("ACT", "indicator", act_options),
            _dim("TIME_PERIOD", "time", YEARS)]
    actual = {d["dim_column_name"]: {o["sdmx_value"]: 1 for o in d["options"]} for d in dims}
    ranked = [{"chart_type": "horizontal_bar", "score": 0.9, "roles": {"x_axis": "REF_AREA"}},
              {"chart_type": "line", "score": 0.8, "roles": {"x_axis": "TIME_PERIOD"}}]
    comp = dc.compose_dashboard({"_measure": "non_additive", "geo_count": 6}, ranked, dims,
                                actual_values=actual, struct=struct)
    assert comp and comp["charts"]
    return comp


def _act_pins(comp):
    """ACT filter of every tile that holds ACT fixed. The composer may pick ACT as the series of a
    line tile (then it is a grouped column, not pinned); that tile is not a "default selection"."""
    pins = [c["data"]["filters"].get("ACT") for c in comp["charts"]
            if "ACT" not in c["data"]["group_by"]]
    assert pins, "no tile pins ACT"
    return pins


def _act_defaults(comp):
    out = []
    for c in comp["charts"]:
        out += [k.get("default") for k in c.get("controls", []) if k.get("column") == "ACT"]
    out += [f.get("default") for f in comp.get("filter_dims", []) if f.get("column") == "ACT"]
    return out


def test_total_in_data_is_the_default():
    comp = _compose(["Total", "A", "B"])
    assert _act_pins(comp) == [["Total"]] * len(_act_pins(comp))
    assert all(d == "Total" for d in _act_defaults(comp))


def test_verified_aggregate_beats_label():
    comp = _compose(["Consum total de alcool", "Bere", "Vin"],
                    {"ACT": {"aggregate_value": "Consum total de alcool", "levels": [], "n_levels": 0}})
    assert _act_pins(comp) == [["Consum total de alcool"]] * len(_act_pins(comp))
    assert all(d == "Consum total de alcool" for d in _act_defaults(comp))


def test_no_total_non_additive_pins_a_real_option():
    comp = _compose(["A", "B"])
    pins = _act_pins(comp)
    assert all(p and p[0] in ("A", "B") for p in pins), pins
