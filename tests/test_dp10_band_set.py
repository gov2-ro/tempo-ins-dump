"""DP-10: bar and pyramid tiles over overlapping options keep one disjoint set."""
import itertools
import re

import duckdb
import pytest

from app.services import aggregation_policy as ap
from app.services import dashboard_composer as dc
from app.services.dashboard_composer import compose_dashboard

AMG130M = ['15 - 24 ani', '15 - 74 ani', '25 - 74 ani']
AMG155F = ['15 - 24 ani', '25 - 34 ani', '35 - 54 ani', '25 - 54 ani', '55 - 64 ani',
           '15 - 64 ani', '15 ani si peste']


def _age(label):
    nums = [int(n) for n in re.findall(r'\d+', label)]
    if not nums:
        return {}
    return {'age_min': nums[0], 'age_max': nums[1] if len(nums) > 1 else None}


def _geo(label):
    word = label.split()[0]
    return {'geo_level': {'TOTAL': 'national', 'MACRO': 'macroregion', 'Regiunea': 'region'}.get(word)}


def _dim(col, dtype, labels, parsed=None):
    return {'dim_column_name': col, 'dim_label': col, 'dim_type': dtype,
            'option_count': len(labels),
            'options': [{'label': l, 'sdmx_value': l,
                         **({'parsed': parsed(l)} if parsed else {})} for l in labels]}


def _actual(*dims):
    return {d['dim_column_name']: {o['sdmx_value']: 1 for o in d['options']} for d in dims}


def _filter(dim, actual=None):
    return dc._axis_band_filter(dim, dc._effective(dim, actual or _actual(dim)))


GEO = ['TOTAL', 'MACRO UNU', 'MACRO DOI', 'Regiunea Vest', 'Regiunea Centru', 'Regiunea Est']
REGIONS = GEO[3:]


def test_age_sets_of_the_two_datasets():
    assert _filter(_dim('AGE', 'age', AMG130M, _age)) == ['15 - 24 ani', '25 - 74 ani']
    assert _filter(_dim('AGE', 'age', AMG155F, _age)) == [
        '15 - 24 ani', '25 - 34 ani', '35 - 54 ani', '55 - 64 ani']


def test_age_tie_prefers_more_years():
    assert _filter(_dim('AGE', 'age', ['0 - 9', '10 - 19', '10 - 39'], _age)) == ['0 - 9', '10 - 39']


def test_age_nothing_to_restrict():
    assert _filter(_dim('AGE', 'age', ['0 - 9', '10 - 19'], _age)) is None
    assert _filter(_dim('AGE', 'age', AMG130M + ['Total'], _age)) is None


def test_geo_keeps_the_finest_level_without_the_total():
    assert _filter(_dim('REF_AREA', 'geo', GEO, _geo)) == REGIONS
    assert _filter(_dim('REF_AREA', 'geo', ['TOTAL'] + REGIONS, _geo)) is None
    assert _filter(_dim('REF_AREA', 'geo', GEO + ['Altele'], _geo)) is None


def test_value_missing_from_the_parquet_is_dropped():
    dim = _dim('REF_AREA', 'geo', GEO, _geo)
    actual = {'REF_AREA': {v: 1 for v in GEO if v != 'Regiunea Est'}}
    assert _filter(dim, actual) == REGIONS[:2]


AGE = _dim('AGE', 'age', AMG130M, _age)
AREA = _dim('REF_AREA', 'geo', GEO, _geo)
SEX = _dim('SEX', 'gender', ['Masculin', 'Feminin'])
YEARS = _dim('TIME_PERIOD', 'time', ['2022', '2023', '2024'],
             lambda l: {'year': int(l)})
DIMS = [AGE, AREA, SEX, YEARS]
SIG = {'primary_unit_type': 'percentage', '_measure': 'non_additive', 'time_points': 3}
PYRAMID = ('population_pyramid', {'x_axis': 'AGE', 'series': 'SEX', 'timeline': 'TIME_PERIOD'})
BAR = ('horizontal_bar', {'x_axis': 'AGE'})


@pytest.fixture
def parquet(tmp_path, monkeypatch):
    """Write BANDS.parquet: every combination, less the (age, year) pairs given."""
    from app.services import grain_guard, query_builder
    for module in (dc, query_builder, grain_guard):
        monkeypatch.setattr(module, 'PARQUET_DIR', tmp_path)
    con = duckdb.connect()
    con.execute('CREATE TABLE matrices (matrix_code VARCHAR, parent_matrix_code VARCHAR)')
    con.execute('CREATE TABLE sdmx_column_map (matrix_code VARCHAR, '
                'sdmx_column_name VARCHAR, old_column_name VARCHAR)')
    grain_guard._cache.clear()

    def write(missing=(), missing_areas=()):
        con.execute('CREATE OR REPLACE TABLE t (AGE VARCHAR, REF_AREA VARCHAR, SEX VARCHAR, '
                    'TIME_PERIOD VARCHAR, OBS_VALUE DOUBLE)')
        rows = [(a, g, s, y, 1.0) for a, g, s, y in itertools.product(
            AMG130M, GEO, ['Masculin', 'Feminin'], ['2022', '2023', '2024'])
            if (a, y) not in missing and (g, y) not in missing_areas]
        con.executemany('INSERT INTO t VALUES (?, ?, ?, ?, ?)', rows)
        con.execute(f"COPY t TO '{tmp_path / 'BANDS.parquet'}' (FORMAT parquet)")
        return con
    return write


def _compose(con, chart_type, roles, struct=None):
    ranked = [{'chart_type': chart_type, 'score': 0.9, 'roles': roles}]
    comp = compose_dashboard(SIG, ranked, DIMS, actual_values=_actual(*DIMS), struct=struct,
                             conn=con, code='BANDS')
    return next(c for c in comp['charts'] if c['id'] == chart_type)


def _rows(con, tile):
    filters = tile['data']['filters']
    where = ' AND '.join(f"{c} IN ({', '.join('?' * len(v))})" for c, v in filters.items())
    return con.execute(f"SELECT count(*) FROM t WHERE {where or 'true'}",
                       [x for v in filters.values() for x in v]).fetchone()[0]


def test_pyramid_and_bar_tiles_get_the_band_set(parquet):
    con = parquet()
    pyramid = _compose(con, *PYRAMID)
    assert pyramid['data']['filters']['AGE'] == ['15 - 24 ani', '25 - 74 ani']
    assert pyramid['band_set'] == {'column': 'AGE', 'kept': ['15 - 24 ani', '25 - 74 ani'],
                                   'omitted': ['15 - 74 ani']}
    assert 'band_set' not in pyramid['data']
    assert pyramid['data']['aggregation']['warnings'] == []
    bar = _compose(con, 'horizontal_bar', {'x_axis': 'REF_AREA'})
    assert bar['data']['filters']['REF_AREA'] == REGIONS
    assert bar['band_set']['omitted'] == GEO[:3]


@pytest.mark.parametrize('tile', [PYRAMID, BAR])
def test_option_missing_in_the_drawn_period_is_not_chosen(parquet, tile):
    # 15 - 24 stops before the latest year, so one disjoint band is left: no set.
    con = parquet(missing={('15 - 24 ani', '2024')})
    got = _compose(con, *tile)
    assert 'AGE' not in got['data']['filters'] and 'band_set' not in got
    assert 'mixed_grain_on_axis' in [w['code'] for w in got['data']['aggregation']['warnings']]
    assert _rows(con, got) > 0


def test_set_comes_from_the_options_of_the_drawn_period(parquet):
    # Only the total-like band is missing in 2024: the two others do not overlap.
    con = parquet(missing={('15 - 74 ani', '2024')})
    got = _compose(con, *BAR)
    assert 'band_set' not in got and _rows(con, got) > 0


@pytest.mark.parametrize('present', AMG130M)
def test_ranking_tile_never_loses_all_its_rows(parquet, present):
    con = parquet(missing={(a, '2024') for a in AMG130M if a != present})
    got = _compose(con, *BAR)
    assert 'band_set' not in got and _rows(con, got) > 0


def test_area_missing_in_the_drawn_period_stays_in_the_filter(parquet):
    con = parquet(missing_areas={('Regiunea Est', '2024')})
    got = _compose(con, 'horizontal_bar', {'x_axis': 'REF_AREA'})
    assert got['data']['filters']['TIME_PERIOD'] == ['2024']
    assert got['data']['filters']['REF_AREA'] == REGIONS
    assert got['band_set']['kept'] == REGIONS and got['band_set']['omitted'] == GEO[:3]


def test_no_geo_set_when_a_selectable_period_lacks_the_level(parquet):
    # 2022 holds macroregions only: a region filter would empty that year.
    con = parquet(missing_areas={(g, '2022') for g in REGIONS})
    got = _compose(con, 'horizontal_bar', {'x_axis': 'REF_AREA'})
    assert any(c['column'] == 'TIME_PERIOD' for c in got['controls'])
    assert 'REF_AREA' not in got['data']['filters'] and 'band_set' not in got
    assert 'mixed_grain_on_axis' in [w['code'] for w in got['data']['aggregation']['warnings']]


def test_line_tile_keeps_every_option(parquet):
    line = _compose(parquet(), 'line', {'x_axis': 'TIME_PERIOD', 'series': 'AGE'})
    assert 'AGE' not in line['data']['filters']
    assert 'band_set' not in line


def test_verified_level_wins_over_the_band_set(parquet):
    members = ['15 - 74 ani', '25 - 74 ani']
    struct = {'AGE': {'default_level': 'a', 'confidence': 'verified', 'levels': [
        {'level_id': 'a', 'members': members, 'verified': True, 'kind': 'level'},
        {'level_id': 'b', 'members': ['15 - 24 ani', '25 - 74 ani'], 'verified': True,
         'kind': 'level'}]}}
    assert dc._level_filter(AGE, dc._effective(AGE, _actual(AGE)), struct) == members
    tile = _compose(parquet(), *PYRAMID, struct=struct)
    assert tile['data']['filters']['AGE'] == members
    assert 'band_set' not in tile


def test_insights_slices_do_not_use_the_band_set():
    spec = dc._build_slice({'x_axis': 'REF_AREA'}, DIMS, YEARS, 'horizontal_bar',
                           _actual(*DIMS), True)
    assert 'REF_AREA' not in spec['filters'] and 'band_set' not in spec


def test_policy_warning_goes_with_the_restriction():
    effective = {d['dim_column_name']: dc._effective(d, _actual(*DIMS)) for d in DIMS}
    pins = {'REF_AREA': ['TOTAL'], 'TIME_PERIOD': ['2024']}

    def codes(filters):
        decision = ap.decide(dimensions=DIMS, effective=effective, group_by=['AGE', 'SEX'],
                             filters=filters, struct=None, measure='non_additive', levels=None)
        return [w['code'] for w in decision.to_dict()['warnings']]

    assert 'mixed_grain_on_axis' in codes(pins)
    assert 'mixed_grain_on_axis' not in codes({**pins, 'AGE': ['15 - 24 ani', '25 - 74 ani']})
