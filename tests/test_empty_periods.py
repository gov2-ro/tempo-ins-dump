"""A period control lists the periods its tile cannot draw by default (composer),
and the page marks them only while the other controls keep their defaults (JS, via Node)."""
import json
import shutil
import subprocess
from pathlib import Path

import duckdb
import pytest

from app.services import dashboard_composer as dc

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
YEARS = ['2021', '2022', '2023']
AREAS = [f'Judet {i}' for i in range(6)]


def _dim(col, dtype, labels):
    return {'dim_column_name': col, 'dim_label': col, 'dim_type': dtype,
            'option_count': len(labels),
            'options': [{'label': l, 'sdmx_value': l} for l in labels]}


DIMS = [_dim('REF_AREA', 'geo', AREAS), _dim('UNIT', 'unit', ['Procente', 'Raport']),
        _dim('TIME_PERIOD', 'time', YEARS)]
ACTUAL = {d['dim_column_name']: {o['sdmx_value']: 1 for o in d['options']} for d in DIMS}


@pytest.fixture
def parquet(tmp_path, monkeypatch):
    from app.services import grain_guard, query_builder
    for module in (dc, query_builder, grain_guard):
        monkeypatch.setattr(module, 'PARQUET_DIR', tmp_path)
    con = duckdb.connect()
    con.execute('CREATE TABLE matrices (matrix_code VARCHAR, parent_matrix_code VARCHAR)')
    con.execute('CREATE TABLE sdmx_column_map (matrix_code VARCHAR, '
                'sdmx_column_name VARCHAR, old_column_name VARCHAR)')
    grain_guard._cache.clear()

    def write(percent_years):
        con.execute('CREATE OR REPLACE TABLE t (REF_AREA VARCHAR, UNIT VARCHAR, '
                    'TIME_PERIOD VARCHAR, OBS_VALUE DOUBLE)')
        rows = [(a, u, y, 1.0 + i) for i, a in enumerate(AREAS) for y in YEARS
                for u in ('Procente', 'Raport') if u == 'Raport' or y in percent_years]
        con.executemany('INSERT INTO t VALUES (?, ?, ?, ?)', rows)
        con.execute(f"COPY t TO '{tmp_path / 'EMPTY.parquet'}' (FORMAT parquet)")
        return con
    return write


def _time_control(con):
    # The line tile puts time on an axis, so the bar keeps its own period control.
    ranked = [{'chart_type': 'horizontal_bar', 'score': 0.9, 'roles': {'x_axis': 'REF_AREA'}},
              {'chart_type': 'line', 'score': 0.8, 'roles': {'x_axis': 'TIME_PERIOD'}}]
    sig = {'primary_unit_type': 'percentage', '_measure': 'non_additive', 'geo_count': 6}
    comp = dc.compose_dashboard(sig, ranked, DIMS, actual_values=ACTUAL, conn=con, code='EMPTY')
    tile = next(c for c in comp['charts'] if c['id'] == 'horizontal_bar')
    assert tile['data']['filters']['UNIT'] == ['Procente']
    return next(c for c in tile['controls'] if c['column'] == 'TIME_PERIOD')


def test_periods_without_default_rows_are_listed_and_kept(parquet):
    ctrl = _time_control(parquet(['2023']))
    assert [o['value'] for o in ctrl['options']] == ['2023', '2022', '2021']
    assert ctrl['empty_periods'] == ['2022', '2021']


def test_no_key_when_every_period_has_rows(parquet):
    assert 'empty_periods' not in _time_control(parquet(YEARS))


LOAD = ("const fs=require('fs');global.document={addEventListener(){}};"
        "const D=new Function(fs.readFileSync('app/static/js/dashboard-v2.js','utf8')"
        "+';return DashboardV2')();"
        "const chart={id:'bar',data:{filters:{UNIT:['Procente'],TIME_PERIOD:['2023']}}};"
        "const ctrl={column:'TIME_PERIOD',empty_periods:['2022','2021']};"
        "const got=(tile,global={})=>[...D.prototype.emptyPeriods.call("
        "{tileFilters:{bar:tile},expandedUserFilters:()=>global},chart,ctrl)];")


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_marks_hold_only_under_the_default_selection():
    expr = ("[got({}), got({TIME_PERIOD:'2021'}), got({UNIT:'Procente'}), got({UNIT:'Raport'}),"
            " got({}, {REF_AREA:['Judet 1']}), got({}, {TIME_PERIOD:['2021']}),"
            " got({}, {UNIT:['Procente']}), got({}, {UNIT:['Raport']})]")
    r = subprocess.run([NODE, "-e", LOAD + f"console.log(JSON.stringify({expr}))"], cwd=ROOT,
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-2000:]
    marked = ['2022', '2021']
    assert json.loads(r.stdout) == [marked, marked, marked, [], [], marked, marked, []]


def test_tile_slider_marks_the_shown_period():
    pw = pytest.importorskip("playwright.sync_api")
    with pw.sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception as e:
            pytest.skip(f"chromium unavailable: {type(e).__name__}")
        page = browser.new_page()
        page.set_content("<html><body></body></html>")
        for name in ("utils.js", "dashboard-v2.js"):
            page.add_script_tag(content=(ROOT / "app/static/js" / name).read_text(encoding="utf-8"))
        got = page.evaluate("""() => {
            const page = Object.assign(Object.create(DashboardV2.prototype), {
                tileFilters: {}, _players: {}, expandedUserFilters: () => ({}),
                ui: { noPeriodData: 'no data', noPeriodDataTip: 'tip', play: 'play' } });
            const ctrl = { column: 'TIME_PERIOD', default: '2023', empty_periods: ['2021'],
                           options: ['2023', '2022', '2021'].map(v => ({ value: v, label: v })) };
            const wrap = page.timeSlider({ id: 'bar', data: { filters: { TIME_PERIOD: ['2023'] } } }, ctrl);
            const range = wrap.querySelector('input'), out = wrap.querySelector('output');
            return [0, 2].map(i => { range.value = i; range.dispatchEvent(new Event('input'));
                return [out.textContent, out.className, out.title, range.disabled]; });
        }""")
        browser.close()
    assert got == [["2021 · no data", "dbv2-empty-period", "tip", False],
                   ["2023", "", "", False]]
