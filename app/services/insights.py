"""Per-dataset insights: KPI headline values + template-based sentences.

Computed lazily (the metadata endpoint stays parquet-scan-free) and cached
with a TTL like headlines.py. All queries go through query_builder /
dashboard_composer slice rules, so totals pinning, whitespace variants and
SDMX time values behave exactly like the dashboard tiles.
"""
import json
import re
import time
import logging

from app.config import PARQUET_DIR
from app.db import get_conn
from app.services.chart_selector import TOTAL_RE as _TOTAL_RE
from app.services.dataset_meta import get_aggregation_context, get_dataset_meta, _parquet_dim_values
from app.services.dataset_meta import source_total_gate as _source_total_gate
from app.services.dataset_meta import withholds_source_total as _withholds_source_total
from app.services.dashboard_composer import (
    _build_slice, _effective, _total_entry, primary_time_dim, spec_decision,
    time_granularity)
from app.services import aggregation_policy as ap
from app.services import grain_guard
from app.services.query_builder import (
    build_data_query, resolve_parquet_schema, adapt_to_parquet)
from app.services import dimension_structure as dstruct
from app.services import dataset_notes

log = logging.getLogger(__name__)

_cache: dict = {}
CACHE_TTL = 3600
CACHE_MAX = 512

T = {
    'ro': {
        'latest': 'Ultima valoare',
        'latest_by': 'Ultima valoare, pe {dim}',
        'yoy': 'Față de perioada anterioară',
        'yoy_year': 'Față de anul anterior',
        'overall': 'Schimbare totală',
        'trend': 'Tendință',
        'coverage': 'Acoperire',
        'trend_badge': {'increasing': 'în creștere', 'decreasing': 'în scădere',
                        'flat': 'stabilă', 'volatile': 'volatilă'},
        's_up': 'A crescut cu {pct}% față de {prev}.',
        's_down': 'A scăzut cu {pct}% față de {prev}.',
        's_overall_up': 'Din {first} până în {last}, valoarea a crescut cu {pct}%.',
        's_overall_down': 'Din {first} până în {last}, valoarea a scăzut cu {pct}%.',
        's_geo': '{top} are cea mai ridicată valoare ({top_val}); {bottom} — cea mai scăzută ({bottom_val}).',
        's_break': 'Schimbare de tendință în {years}.',
        's_break_many': 'Schimbări de tendință în {years}.',
        's_top_cat': '„{top}" are cea mai mare valoare ({top_val}).',
        's_pinned': 'Pentru „{pins}": {sentence}',
        # DP-12: the short caveat of a sum INS has not confirmed (same text as the page badge)
        's_caveat': {'source_total_unchecked': 'sumă neverificată cu INS',
                     'no_source_total': 'INS nu publică un total'},
    },
    'en': {
        'latest': 'Latest value',
        'latest_by': 'Latest value, by {dim}',
        'yoy': 'vs. previous period',
        'yoy_year': 'vs. previous year',
        'overall': 'Overall change',
        'trend': 'Trend',
        'coverage': 'Coverage',
        'trend_badge': {'increasing': 'increasing', 'decreasing': 'decreasing',
                        'flat': 'flat', 'volatile': 'volatile'},
        's_up': 'Up {pct}% vs. {prev}.',
        's_down': 'Down {pct}% vs. {prev}.',
        's_overall_up': 'From {first} to {last}, the value grew by {pct}%.',
        's_overall_down': 'From {first} to {last}, the value fell by {pct}%.',
        's_geo': '{top} has the highest value ({top_val}); {bottom} the lowest ({bottom_val}).',
        's_break': 'Trend change in {years}.',
        's_break_many': 'Trend changes in {years}.',
        's_top_cat': '"{top}" has the largest value ({top_val}).',
        's_pinned': 'For "{pins}": {sentence}',
        's_caveat': {'source_total_unchecked': 'sum not checked with INS',
                     'no_source_total': 'INS publishes no total'},
    },
    'hu': {
        'latest': 'Legutóbbi érték',
        'latest_by': 'Legutóbbi érték, {dim} szerint',
        'yoy': 'Az előző időszakhoz képest',
        'yoy_year': 'Az előző évhez képest',
        'overall': 'Teljes változás',
        'trend': 'Tendencia',
        'coverage': 'Lefedettség',
        'trend_badge': {'increasing': 'növekvő', 'decreasing': 'csökkenő',
                        'flat': 'stabil', 'volatile': 'ingadozó'},
        's_up': '{pct}%-kal nőtt {prev} óta.',
        's_down': '{pct}%-kal csökkent {prev} óta.',
        's_overall_up': '{first} és {last} között az érték {pct}%-kal nőtt.',
        's_overall_down': '{first} és {last} között az érték {pct}%-kal csökkent.',
        's_geo': '{top} értéke a legmagasabb ({top_val}); {bottom} értéke a legalacsonyabb ({bottom_val}).',
        's_break': 'Tendenciaváltás: {years}.',
        's_break_many': 'Tendenciaváltások: {years}.',
        's_top_cat': '„{top}" értéke a legmagasabb ({top_val}).',
        's_pinned': '„{pins}" esetében: {sentence}',
        's_caveat': {'source_total_unchecked': 'az összeget az INS nem erősítette meg',
                     'no_source_total': 'az INS nem közöl végösszeget'},
    },
}


def _fmt(v, lang='ro'):
    """Compact human number: 1.234.567 (ro) / 1,234,567 (en)."""
    if v is None:
        return '—'
    if abs(v) >= 100 or v == int(v):
        s = f"{v:,.0f}"
    else:
        s = f"{v:,.1f}"
    if lang == 'ro':
        s = s.replace(',', '§').replace('.', ',').replace('§', '.')
    elif lang == 'hu':      # 1 234 567,8 (no-break space, decimal comma)
        s = s.replace(',', '\u00a0').replace('.', ',')
    return s


_PERIOD_PARTS = re.compile(r'(\d{4})(?:\D*?(?:Q\s*([1-4])|M?\s*(\d{1,2})))?', re.I)


def _break_side(period, lo, hi, first_month):
    """-1 old basis, 1 new basis, 0 unknown (same rule as NumberCore.sameSegment)."""
    m = _PERIOD_PARTS.search(str(period))
    if not m:
        return 0
    y = int(m.group(1))
    if y <= lo:
        return -1
    if y > hi:
        return 1
    if y < hi:
        return 0
    month = int(m.group(3)) if m.group(3) else (int(m.group(2)) * 3 if m.group(2) else None)
    return -1 if (first_month and month is not None and month < first_month) else 1


def breaks_between(code, p_from, p_to, notes=None):
    """Public series_break notes that lie between two periods of one series."""
    out = []
    for b in dataset_notes.series_breaks(code, notes=notes):
        if not b.get('between') or len(b['between']) != 2:
            continue
        try:
            lo, hi = int(b['between'][0]), int(b['between'][1])
            fm = int(b.get('first_month') or 0) or None
        except (TypeError, ValueError):
            continue
        sa, sb = _break_side(p_from, lo, hi, fm), _break_side(p_to, lo, hi, fm)
        if sa and sb and sa != sb:
            out.append({**b, 'lo': lo, 'hi': hi})
    return out


def _period_label(p):
    return str(p).replace('Anul ', '').strip() if p is not None else None


def _decided(spec, decision):
    """The slice with the filters the decision actually allows (pins, levels).

    The composer pins "Total" options itself, but some pins exist only in the
    decision (AS-01's spanning age band): fetching with the composer's filters
    would then sum every band. Composer tiles and data_query already read
    `effective_filters`; insights must too.
    """
    eff = getattr(decision, 'effective_filters', None)
    return {**spec, 'filters': eff} if eff else spec


def _fetch_slice(conn, matrix_code, dimensions, spec, agg_func, schema=None):
    """Run one composed slice (filters are data-grounded by the composer).

    The composer names dimensions in SDMX terms; 188 parquets are still v2
    and name them `*_nom_id` with a `value` column. Without this translation
    every one of those datasets logged a Binder Error here and fell back to a
    single coverage KPI with no headline and no sentences.

    Returns ``(rows, refusal)``: refusal is a grain_guard reason when the slice
    has repeated observation keys (PA-01b) and then rows is empty.
    """
    schema = schema or resolve_parquet_schema(conn, matrix_code)
    dims, group_by, filters = adapt_to_parquet(
        schema, dimensions, spec['group_by'], spec.get('filters', {}))
    rc = conn.execute("SELECT row_count FROM matrices WHERE matrix_code = ?",
                      [matrix_code]).fetchone()
    grain = grain_guard.check_slice(conn, matrix_code, filters, (rc or [0])[0] or 0,
                                    schema['value_column'])
    if not grain['ok']:
        return [], grain['reason']
    sql = build_data_query(matrix_code, dims, filters, 50000,
                           group_by=group_by, agg_func=agg_func,
                           value_column=schema['value_column'])
    try:
        return conn.execute(sql).fetchall(), None
    except Exception as e:
        log.warning("Insights slice failed for %s: %s", matrix_code, e)
        return [], None


def compute_insights(matrix_code: str, lang: str = 'ro') -> dict | None:
    now = time.time()
    key = f"{matrix_code}_{lang}"
    hit = _cache.get(key)
    if hit and now - hit['ts'] < CACHE_TTL:
        return hit['data']

    meta = get_dataset_meta(matrix_code, lang=lang)
    if meta is None:
        return None

    conn = get_conn()
    dimensions = meta['dimensions']
    profile = meta.get('profile') or {}
    cfg = meta.get('chart_config') or {}
    tr = T[lang if lang in T else 'ro']

    unit_type = cfg.get('primary_unit_type') or 'count'
    # One shared non-additive policy (aggregation_policy); the aggregate
    # function comes from the decision, never from a local unit list.
    non_additive = (meta.get('measure') or ap.classify_measure(unit_type)) == 'non_additive'
    actual_values = _parquet_dim_values(conn, matrix_code, dimensions)
    # Same level/aggregate rules the tiles use, or the headline number and
    # the hero chart disagree about the same dataset.
    struct = dstruct.load(conn, matrix_code)
    schema = resolve_parquet_schema(conn, matrix_code)

    time_dim = primary_time_dim(dimensions)
    # Mixed periodicity: every number shows the one the tiles show (DP-10).
    time_gran = time_granularity(time_dim, actual_values)
    geo_dim = next((d for d in dimensions if d['dim_type'] == 'geo'), None)
    unit_dim = next((d for d in dimensions if d['dim_type'] == 'unit'), None)
    unit_label = (unit_dim['options'][0]['label']
                  if unit_dim and unit_dim.get('options') else '')

    trend_row = _fetch_row(conn, 'dataset_trends', matrix_code)
    coverage_row = _fetch_row(conn, 'dataset_coverage', matrix_code)

    kpis = []
    # Sentence slots, assembled in priority order at the end. The overall
    # change is a KPI card only — repeating it as a sentence wastes a slot.
    s_yoy = s_geo = s_break = None

    # ---- national/total series over time -----------------------------------
    # Every number below goes through the shared aggregation decision (the
    # same one the composer tiles use). When it refuses, the KPIs are
    # withheld and the reason is reported under `suppressed`, never replaced
    # by an unverified sum.
    suppressed = []
    period_totals = []
    pinned_context = []
    pinned_cols = []
    decision = None
    if time_dim:
        spec = _build_slice({'x_axis': time_dim['dim_column_name']},
                            dimensions, time_dim,
                            actual_values=actual_values,
                            non_additive=non_additive, struct=struct,
                            time_gran=time_gran)
        decision = spec_decision(spec, dimensions, actual_values, struct,
                                 non_additive)
        if decision.available:
            rows, refusal = _fetch_slice(conn, matrix_code, dimensions,
                                         _decided(spec, decision),
                                         decision.agg_func or 'SUM', schema)
            if refusal:
                suppressed.append({'key': 'latest', 'outcome': ap.UNAVAILABLE,
                                   'reason': refusal, 'column': None})
            period_totals = sorted(
                [(str(r[0]), r[1]) for r in rows
                 if r[0] is not None and r[1] is not None])
            # An arbitrary pin is not a headline. When some dimension has no
            # total and no verified partition the composer holds it at one
            # option, so the series is *a* slice, not the dataset — CON111D
            # would otherwise headline "02 Silvicultura" on two dims at once.
            # The number and both of its changes inherit that pin, so all go.
            # (A level restriction is not a pin: it keeps every option of one
            # grain, so the value is complete.)
            pinned_context = [
                str(spec['filters'][a['column']][0]).strip()
                for a in decision.dimensions if a['treatment'] == 'pinned_value']
            pinned_cols = [a['column'] for a in decision.dimensions
                           if a['treatment'] == 'pinned_value']
            if pinned_context and not refusal:
                suppressed.append({'key': 'latest', 'outcome': ap.UNAVAILABLE,
                                   'reason': 'arbitrary_pin', 'column': None})
                period_totals = []
        else:
            suppressed.append({'key': 'latest', 'outcome': decision.outcome,
                               'reason': decision.reason,
                               'column': decision.blocking_dimension})

    # DP-06: exactly one pinned dimension and no total for it -> show the
    # latest value of each of its options instead of one number.
    if time_dim and len(pinned_cols) == 1 and not period_totals:
        by_option = _latest_by_option(
            conn, matrix_code, dimensions, time_dim, pinned_cols[0],
            actual_values, non_additive, struct, schema, unit_label,
            tr['latest_by'], time_gran)
        if by_option:
            kpis.append(by_option)

    # A summed total that INS contradicts is withheld (FIX-03 repair:
    # scripts/check-kpi-totals.py asked INS for the same cell). A sum INS was never
    # compared with, or that has no INS Total, is published with that reason as a
    # caveat (DP-12, owner decision 2026-11-28).
    source_check = None
    if period_totals:
        reason, source_check = _source_total_gate(conn, matrix_code, decision,
                                                  latest_period=period_totals[-1][0],
                                                  latest_value=period_totals[-1][1])
        if _withholds_source_total(reason):
            suppressed.append({'key': 'latest', 'outcome': ap.UNAVAILABLE,
                               'reason': reason, 'column': None})
            period_totals = []
        elif reason:
            source_check = {'source': 'INS', 'checked': False, 'reason': reason}

    if period_totals:
        latest_p, latest_v = period_totals[-1]
        first = period_totals[0]
        period = _period_label(latest_p)

        # Which part of the domain the headline covers (AT-01b): the same
        # disclosure /data reports, e.g. single-age children hold ages 0-84 only.
        scope_block = _kpi_scope(conn, matrix_code, decision, time_dim)

        def _prov(comparison=None):
            p = ap.provenance(decision, source_code=matrix_code, period=period,
                              unit=unit_label, comparison=comparison)
            if source_check:
                p['source_check'] = source_check
            p['scope'] = scope_block
            return p

        latest_prov = _prov()
        if time_gran:
            latest_prov['granularity'] = time_gran['granularity']
            latest_prov['granularity_omitted'] = time_gran['omitted']

        kpis.append({
            'key': 'latest', 'label': tr['latest'],
            'value': latest_v, 'period': period,
            'unit': unit_label, 'format': 'number',
            'context': pinned_context,
            'sparkline': [v for _, v in period_totals[-12:]],
            'sparkline_periods': [str(p) for p, _ in period_totals[-12:]],
            'provenance': latest_prov,
        })

        # Headline change: same period last year for sub-annual data, else the
        # previous point. Zero/missing comparators are reported, not divided.
        def _broken(key, frm, to):
            """A change across a recorded series break is not computed."""
            cb = breaks_between(matrix_code, frm, to)
            if cb:
                suppressed.append({'key': key, 'outcome': ap.UNAVAILABLE,
                                   'reason': 'series_break', 'column': cb[0]['id'],
                                   'between': [str(cb[0]['lo']), str(cb[0]['hi'])]})
            return bool(cb)

        change = ap.compute_change(period_totals)
        sub_annual = change['status'] == 'ok' and change['basis'] == 'yoy' and \
            period_totals[-2][0] != change['from_period']
        if change['status'] == 'ok' and not _broken('yoy', change['from_period'],
                                                    change['to_period']):
            pct = change['value']
            kpis.append({'key': 'yoy',
                         'label': tr['yoy_year'] if change['basis'] == 'yoy' else tr['yoy'],
                         'value': pct, 'format': 'pct',
                         'direction': 'up' if pct >= 0 else 'down',
                         'provenance': _prov(ap.comparison_of(change))})
            tmpl = tr['s_up'] if pct >= 0 else tr['s_down']
            s_yoy = tmpl.format(pct=_fmt(abs(pct), lang),
                                prev=_period_label(change['from_period']))
        elif change['status'] != 'ok':
            suppressed.append({'key': 'yoy', 'outcome': ap.UNAVAILABLE,
                               'reason': change['reason'], 'column': None})
        if sub_annual:
            # Secondary card: previous period (MoM/QoQ).
            step = ap.compute_change(period_totals, prefer_yoy=False)
            if step['status'] != 'ok':
                suppressed.append({'key': 'prev', 'outcome': ap.UNAVAILABLE,
                                   'reason': step['reason'], 'column': None})
            elif not _broken('prev', step['from_period'], step['to_period']):
                kpis.append({'key': 'prev', 'label': tr['yoy'],
                             'value': step['value'], 'format': 'pct',
                             'direction': 'up' if step['value'] >= 0 else 'down',
                             'provenance': _prov(ap.comparison_of(step))})

        if len(period_totals) >= 3:
            overall = ap.compute_change_against(
                latest_p, latest_v, first[0], first[1], 'since_first')
            if overall['status'] == 'ok' and _broken('overall', first[0], latest_p):
                pass
            elif overall['status'] == 'ok':
                pct = overall['value']
                kpis.append({'key': 'overall', 'label': tr['overall'], 'value': pct,
                             'format': 'pct',
                             'direction': 'up' if pct >= 0 else 'down',
                             'since': _period_label(first[0]),
                             'provenance': _prov(ap.comparison_of(overall))})
            else:
                suppressed.append({'key': 'overall', 'outcome': ap.UNAVAILABLE,
                                   'reason': overall['reason'], 'column': None})

    # ---- trend badge --------------------------------------------------------
    # Only when it adds signal beyond the overall-change card: volatile/flat
    # always, increasing/decreasing only if they contradict the overall % (a
    # "în creștere" badge next to "+865%" is noise).
    direction = (trend_row or {}).get('trend_direction')
    overall_dir = next((k['direction'] for k in kpis if k['key'] == 'overall'), None)
    redundant = (direction == 'increasing' and overall_dir == 'up') or \
                (direction == 'decreasing' and overall_dir == 'down')
    if direction and direction in tr['trend_badge'] and not redundant:
        kpis.append({'key': 'trend', 'label': tr['trend'],
                     'badge': direction, 'badge_label': tr['trend_badge'][direction]})

    # ---- coverage -----------------------------------------------------------
    y0, y1 = profile.get('time_year_min'), profile.get('time_year_max')
    if y0 and y1:
        parts = [f"{y0}–{y1}"]
        geo_n = (coverage_row or {}).get('geo_county_count')
        if geo_n:
            parts.append(f"{geo_n} {({'ro': 'județe', 'hu': 'megye'}).get(lang, 'counties')}")
        kpis.append({'key': 'coverage', 'label': tr['coverage'],
                     'value': ' · '.join(parts),
                     'fill_rate': (coverage_row or {}).get('fill_rate')})

    # ---- breakpoints ---------------------------------------------------------
    breaks = (trend_row or {}).get('breakpoint_years')
    try:
        breaks = json.loads(breaks) if isinstance(breaks, str) else (breaks or [])
    except (json.JSONDecodeError, TypeError):
        breaks = []
    # A break the notes already record is not a trend change: drop its first new year.
    if breaks:
        known = {int(b['between'][1]) for b in dataset_notes.series_breaks(matrix_code)
                 if b.get('between') and str(b['between'][1]).isdigit()}
        breaks = [y for y in breaks if str(y)[:4] not in {str(k) for k in known}]
    if breaks:
        years = ', '.join(str(y) for y in breaks[:3])
        s_break = (tr['s_break'] if len(breaks) == 1
                   else tr['s_break_many']).format(years=years)

    # ---- top/bottom geo (or top category) -----------------------------------
    # Also emitted as structured `notables` — actionable slices the frontend
    # renders as clickable chips (values are exact data strings, so applying
    # them as filters always matches).
    notables = []
    rank_dim = geo_dim or _largest_cat_dim(dimensions)
    if rank_dim:
        spec = _build_slice({'x_axis': rank_dim['dim_column_name']},
                            dimensions, time_dim, 'horizontal_bar',
                            actual_values, non_additive, struct,
                            time_gran=time_gran)
        rank_decision = spec_decision(spec, dimensions, actual_values, struct,
                                      non_additive)
        # The same rule as the 'latest' KPI (E4): a ranking of an arbitrary
        # pinned slice must say which slice it is. One pin is named in the
        # sentence; two or more pins make the ranking too narrow to headline.
        rank_pins = (_pinned_labels(spec, rank_decision, dimensions, actual_values)
                     if rank_decision.available else [])
        if len(rank_pins) >= 2:
            suppressed.append({'key': 'ranking', 'outcome': ap.UNAVAILABLE,
                               'reason': 'arbitrary_pin', 'column': None})
            rows = []
        elif rank_decision.available:
            rows, refusal = _fetch_slice(conn, matrix_code, dimensions,
                                         _decided(spec, rank_decision),
                                         rank_decision.agg_func or 'SUM', schema)
            if refusal:
                suppressed.append({'key': 'ranking', 'outcome': ap.UNAVAILABLE,
                                   'reason': refusal, 'column': None})
        else:
            rows = []
            suppressed.append({'key': 'ranking', 'outcome': rank_decision.outcome,
                               'reason': rank_decision.reason,
                               'column': rank_decision.blocking_dimension})
        exclude = _aggregate_labels(rank_dim)
        ranked = sorted(
            [(str(r[0]), r[1]) for r in rows
             if r[0] is not None and r[1] is not None
             and str(r[0]).strip() not in exclude],
            key=lambda x: x[1], reverse=True)
        if len(ranked) >= 3:
            top, bottom = ranked[0], ranked[-1]
            col = rank_dim['dim_column_name']
            notables.append({'type': 'top', 'column': col, 'value': top[0],
                             'label': top[0].strip(),
                             'amount': _fmt(top[1], lang)})
            if geo_dim:
                notables.append({'type': 'bottom', 'column': col,
                                 'value': bottom[0], 'label': bottom[0].strip(),
                                 'amount': _fmt(bottom[1], lang)})
                s_geo = tr['s_geo'].format(
                    top=top[0], top_val=_fmt(top[1], lang),
                    bottom=bottom[0], bottom_val=_fmt(bottom[1], lang))
            else:
                s_geo = tr['s_top_cat'].format(
                    top=top[0].strip(), top_val=_fmt(top[1], lang))
            if rank_pins:
                s_geo = tr['s_pinned'].format(pins=rank_pins[0], sentence=s_geo)

    # DP-12: the change sentence quotes the summed series, so it carries the sum's caveat.
    caveat = tr['s_caveat'].get((source_check or {}).get('reason')) \
        if source_check and source_check.get('checked') is False else None
    if s_yoy and caveat:
        s_yoy = f"{s_yoy.rstrip('.')} ({caveat})."
    sentences = [s for s in (s_yoy, s_geo, s_break) if s]
    data = {'kpis': kpis, 'sentences': sentences[:3], 'notables': notables,
            'suppressed': suppressed}

    if len(_cache) > CACHE_MAX:
        _cache.clear()
    _cache[key] = {'data': data, 'ts': now}
    return data


LATEST_BY_OPTION_MIN, LATEST_BY_OPTION_MAX, LATEST_BY_OPTION_TOP = 2, 40, 10


def _latest_by_option(conn, matrix_code, dimensions, time_dim, col,
                      actual_values, non_additive, struct, schema,
                      unit_label, label_tmpl, time_gran=None) -> dict | None:
    """Latest value per option of the one dimension that has no total (DP-06).

    The dimension becomes an axis, so nothing is summed across its options;
    every other dimension follows the same policy decision as the headline.
    Returns None when the policy refuses or any pin remains.
    """
    dim = next((d for d in dimensions if d['dim_column_name'] == col), None)
    if not dim:
        return None
    eff = _effective(dim, actual_values)
    if not LATEST_BY_OPTION_MIN <= len(eff) <= LATEST_BY_OPTION_MAX:
        return None
    time_col = time_dim['dim_column_name']
    spec = _build_slice({'x_axis': time_col, 'series': col}, dimensions,
                        time_dim, None, actual_values, non_additive, struct,
                        time_gran=time_gran)
    decision = spec_decision(spec, dimensions, actual_values, struct,
                             non_additive)
    if not decision.available or any(
            a['treatment'] == 'pinned_value' for a in decision.dimensions):
        return None
    rows, refusal = _fetch_slice(conn, matrix_code, dimensions,
                                 _decided(spec, decision),
                                 decision.agg_func or 'SUM', schema)
    if refusal:
        return None
    rows = [(str(r[0]), r[1], r[2]) for r in rows
            if r[0] is not None and r[1] is not None and r[2] is not None]
    if not rows:
        return None
    latest = max(r[0] for r in rows)
    labels = {str(dv): (o.get('label') or str(dv)) for o, dv in eff if dv is not None}
    items = {}
    for _, code, v in (r for r in rows if r[0] == latest):
        items[str(code)] = {'value_code': str(code),
                            'label': labels.get(str(code), str(code)).strip(),
                            'value': v}
    ordered = sorted(items.values(), key=lambda i: i['value'], reverse=True)
    if len(ordered) < 2:
        return None
    period = _period_label(latest)
    prov = ap.provenance(decision, source_code=matrix_code, period=period,
                         unit=unit_label)
    prov['scope'] = _kpi_scope(conn, matrix_code, decision, time_dim)
    return {'key': 'latest_by_option',
            'label': label_tmpl.format(dim=dim.get('dim_label') or col),
            'dimension': col, 'dimension_label': dim.get('dim_label') or col,
            'period': period, 'unit': unit_label,
            'items': ordered[:LATEST_BY_OPTION_TOP],
            'more': max(0, len(ordered) - LATEST_BY_OPTION_TOP),
            'provenance': prov}


def _pinned_labels(spec, decision, dimensions, actual_values) -> list[str]:
    """Display labels of the options a decision holds at one non-aggregate
    value (treatment 'pinned_value'), in dimension order."""
    by_col = {d['dim_column_name']: d for d in dimensions}
    out = []
    for a in decision.dimensions:
        if a['treatment'] != 'pinned_value':
            continue
        col = a['column']
        value = (spec.get('filters') or {}).get(col, [None])[0]
        label = next((o.get('label') for o, dv in _effective(by_col[col], actual_values)
                      if dv is not None and str(dv) == str(value)), None) \
            if col in by_col else None
        out.append(str(label or value or '').strip())
    return out


def _kpi_scope(conn, matrix_code, decision, time_dim) -> dict:
    """scope.result_scope for the headline series (no caller filters, grouped by
    time). A failure reports an unknown scope, never a missing one."""
    from app.services import scope
    try:
        ctx = get_aggregation_context(conn, matrix_code)
        found = scope.result_scope(ctx, decision.to_dict(), {},
                                   [time_dim['dim_column_name']]) if ctx else None
    except Exception:
        log.exception("insights scope failed for %s", matrix_code)
        found = None
    return found or {'domain_complete': None, 'restrictions': []}


def _fetch_row(conn, table, matrix_code):
    row = conn.execute(f"SELECT * FROM {table} WHERE matrix_code = ?",
                       [matrix_code]).fetchone()
    if not row:
        return {}
    cols = [d[0] for d in conn.execute(f"DESCRIBE {table}").fetchall()]
    return dict(zip(cols, row))


def _largest_cat_dim(dimensions):
    cats = [d for d in dimensions if d['dim_type'] == 'indicator'
            and 3 <= (d.get('option_count') or 0) <= 60]
    return max(cats, key=lambda d: d.get('option_count') or 0, default=None)


def _aggregate_labels(dim) -> set:
    """Trimmed labels of total/aggregate options to drop from rankings.

    For geo dims, only the most granular level present is ranked — mixing
    counties with their region/macroregion aggregates would be misleading.
    """
    out = set()
    total = _total_entry(dim, _effective(dim, None))
    if total:
        out.add((total[0].get('label') or '').strip())

    levels = {}
    for o in dim.get('options', []):
        lvl = (o.get('parsed') or {}).get('geo_level')
        if lvl:
            levels.setdefault(lvl, []).append((o.get('label') or '').strip())

    keep = next((lvl for lvl in ('county', 'region', 'macroregion')
                 if lvl in levels), None)
    for lvl, labels in levels.items():
        if lvl != keep:
            out.update(labels)

    for o in dim.get('options', []):
        lbl = (o.get('label') or '').strip()
        if _TOTAL_RE.match(lbl):
            out.add(lbl)
    return out
