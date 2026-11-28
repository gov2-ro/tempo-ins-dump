"""Dashboard composition engine.

Arranges the chart_selector's ranked charts into a dashboard recipe: which
1-4 charts to render simultaneously, in which layout slots, each with a
declarative data-slice spec the frontend can fetch independently.

Selection stays in chart_selector (single source of ranking); this module
only *composes*. Charts are picked for information-axis diversity — at most
one chart per axis (temporal / spatial / ranking / structural) so each tile
answers a different question about the dataset.

Slices are grounded in the parquet's *actual* values (`actual_values`):
metadata routinely lists options the data lacks (Total rows, whole
categories), so pinning by metadata alone yields empty charts.
"""
import hashlib
import json
import logging
import re

from app.config import PARQUET_DIR
from app.services.chart_selector import TOTAL_RE
from app.services import dimension_structure as dstruct
from app.services import aggregation_policy as ap

log = logging.getLogger(__name__)

# "Taurine - total" style aggregate options inside hierarchical dims
_TOTAL_SUFFIX_RE = re.compile(r'-\s*total\s*$', re.I)


# Information axis per chart type. bar_vertical is resolved dynamically
# (temporal when its x-axis is the time dim, ranking otherwise).
CHART_AXIS = {
    'line': 'temporal',
    'area_stacked': 'temporal',
    'small_multiples': 'temporal',
    'choropleth': 'spatial',
    'horizontal_bar': 'ranking',
    'population_pyramid': 'structural',
    'grouped_bar': 'structural',
    'stacked_bar': 'structural',
    'heatmap': 'structural',
}

# Desired companion axes per hero axis, in priority order. Used to
# synthesize a missing companion when no ranked candidate qualified.
COMPANION_AXES = {
    'spatial': ['temporal', 'ranking'],
    'structural': ['temporal', 'ranking'],
    'ranking': ['temporal'],
    'temporal': ['ranking'],
}

# Non-additive policy lives in aggregation_policy (one shared verdict).

# A categorical dim needs at least this many real options to make a
# ranking bar worth a tile.
MIN_RANKING_OPTIONS = 6

LAYOUTS = {1: 'single_full', 2: 'hero_side', 3: 'hero_2side', 4: 'hero_2side_full'}
SLOTS = {
    1: ['full'],
    2: ['hero', 'side'],
    3: ['hero', 'side', 'side'],
    4: ['hero', 'side', 'side', 'full'],
}

# Dense overview charts: useful context, poor leads — never the hero, and
# they need horizontal room (a 68-column heatmap in a side tile is noise),
# so they're ordered last and given the full-width slot.
NON_HERO_CHARTS = {'heatmap'}

# Category × category heatmaps open as bars; the tile offers the other views
# of the same slice. Grouped bars stop being readable past a handful of
# series, stacked past a dozen.
MAX_GROUPED_SERIES = 6
MAX_STACKED_SERIES = 12
# Series dims whose options partition the population without a verified
# structure (totals are excluded before stacking).
PARTITION_DIM_TYPES = {'gender', 'residence'}
WIDE_CHARTS = {'heatmap'}
LAYOUTS_WIDE = {2: 'hero_full', 3: 'hero_side_full', 4: 'hero_2side_full'}
SLOTS_WIDE = {
    2: ['hero', 'full'],
    3: ['hero', 'side', 'full'],
    4: ['hero', 'side', 'side', 'full'],
}

MIN_SCORE = 0.5
MAX_CHARTS = 4

AXIS_TITLE_HINTS = {
    'temporal': 'evolution',
    'spatial': 'map',
    'ranking': 'ranking',
    'structural': 'structure',
}

# Single total-detection regex lives in chart_selector (mirrors filter-panel.js)
_TOTAL_RE = TOTAL_RE


def _col(dim):
    return dim['dim_column_name']


def primary_time_dim(dimensions):
    """The real time axis — with two time dims (reference + base year for
    indices), it's the one with the most periods. Mirrors assign_roles()."""
    time_dims = [d for d in dimensions if d.get('dim_type') == 'time']
    return max(time_dims, key=lambda d: d.get('option_count') or 0, default=None)


def _effective(dim, actual_values) -> list[tuple[dict, str | None]]:
    """(option, data_value) pairs for the options actually present in the
    parquet. data_value is the exact stored string — filters built from it
    always match. When data reality is unknown (no parquet / legacy schema)
    every metadata option is returned with data_value=None and filters fall
    back to label+trimmed variants.

    Legacy parquets store label strings with whitespace padding the metadata
    lacks (" Anul 2023" vs "Anul 2023") — a trimmed-spelling fallback covers
    those, but only when the trimmed form is unambiguous on BOTH sides
    (hierarchical dims encode depth in indentation, so " Masculi" and
    "  Masculi" can be different options).
    """
    opts = dim.get('options', [])
    vals = (actual_values or {}).get(_col(dim))
    if not vals:
        return [(o, None) for o in opts]

    trimmed_vals: dict = {}
    for v in vals:
        trimmed_vals.setdefault(str(v).strip(), set()).add(v)
    label_counts: dict = {}
    for o in opts:
        t = (o.get('label') or '').strip()
        label_counts[t] = label_counts.get(t, 0) + 1

    eff = []
    for o in opts:
        matched = None
        for cand in (o.get('sdmx_value'), o.get('label'),
                     (o.get('label') or '').strip()):
            if cand and cand in vals:
                matched = cand
                break
        if matched is None:
            t = (o.get('label') or '').strip()
            tv = trimmed_vals.get(t)
            if tv and len(tv) == 1 and label_counts.get(t, 0) == 1:
                matched = next(iter(tv))
        if matched is not None:
            eff.append((o, matched))
    # Metadata/parquet naming drift — better to trust metadata than to
    # silently treat the dim as absent.
    return eff or [(o, None) for o in opts]


def _total_entry(dim, effective, struct: dict | None = None
                 ) -> tuple[dict, str | None] | None:
    """The total/aggregate option of a dimension, restricted to options
    that exist in the data.

    The profiler's verified aggregate wins when there is one: it was checked
    against the level sum, so it excludes options that merely *read* like a
    total ("Total fructe", "Cheltuieli totale de consum"). Falls back to the
    label regex for unprofiled dimensions.
    """
    verified = dstruct.aggregate_value(struct, _col(dim)) if struct else None
    if verified is not None:
        for o, v in effective:
            if v == verified or (o.get('label') or '').strip() == str(verified).strip():
                return o, v

    if dim.get('dim_type') == 'geo':
        for o, v in effective:
            if (o.get('parsed') or {}).get('geo_level') == 'national':
                return o, v
    for o, v in effective:
        if _TOTAL_RE.match((o.get('label') or '').strip()):
            return o, v
    return None


def _level_filter(dim, effective, struct: dict | None,
                  level_id: str | None = None) -> list[str] | None:
    """Filter values restricting a dimension to one of its verified levels.

    A dimension whose options tile the same domain twice — POP107D's AGE
    carries both single years and five-year bands — cannot be summed whole
    and cannot be charted whole. Restricting to one level is the fix in both
    positions: off an axis it stops the double-count, on an axis it stops
    ART101C drawing the same 3 libraries as macroregion, region and city.

    None when the dimension has no verified multi-level structure.
    """
    if not struct:
        return None
    members = dstruct.level_members(struct, _col(dim), level_id)
    if not members:
        return None
    # Only values the parquet actually holds; a level that survives with
    # fewer than two members would narrow the chart to a single bar.
    present = {v for _, v in effective if v is not None}
    if present:
        members = [m for m in members if m in present]
    return members if len(members) >= 2 else None


# Bars stack or rank the options of a dimension, so overlapping options mislead.
# Line, area and small-multiple tiles draw each published series on its own.
BAND_SET_CHARTS = frozenset({
    'population_pyramid', 'bar_vertical', 'horizontal_bar', 'stacked_bar', 'grouped_bar'})
_GEO_FINEST_LAST = ('macroregion', 'region', 'county', 'locality')


def _disjoint_ages(effective) -> list | None:
    """The largest set of pairwise disjoint age ranges, the one covering more
    years on a tie. None when an option has no parsed range or none overlap."""
    if ap.age_ranges_overlap([o for o, _ in effective]) is not True:
        return None
    spans = []
    for entry in effective:
        p = entry[0].get('parsed') or {}
        lo, hi = p.get('age_min'), p.get('age_max')
        spans.append((lo if lo is not None else 0, hi if hi is not None else 10 ** 6, entry))
    spans.sort(key=lambda s: (s[1], s[0]))
    # best[i]: ((count, years), entries) over the first i ranges, by upper age.
    best = [((0, 0), [])]
    for i, (lo, hi, entry) in enumerate(spans):
        before = sum(1 for s in spans[:i] if s[1] < lo)
        (n, years), kept = best[before]
        take = ((n + 1, years + hi - lo + 1), kept + [entry])
        best.append(max(best[i], take, key=lambda b: b[0]))
    return best[-1][1]


def _finest_geo(effective) -> list | None:
    """The members of the finest geo level, when the options mix levels. A
    national Total is not a level. None when an option's level is unknown."""
    rest = [(o, v) for o, v in effective
            if (o.get('parsed') or {}).get('geo_level') != 'national']
    levels = {(o.get('parsed') or {}).get('geo_level') for o, _ in rest}
    if len(levels) < 2 or not levels <= set(_GEO_FINEST_LAST):
        return None
    finest = max(levels, key=_GEO_FINEST_LAST.index)
    return [(o, v) for o, v in rest if o['parsed']['geo_level'] == finest]


def _axis_band_filter(dim, effective) -> list[str] | None:
    """Filter values for one set of non-overlapping options of an age or geo
    dimension with no verified level (DP-10), or None (nothing to restrict).

    A disjoint set is not a verified partition: never sum over it.
    """
    pick = {'age': _disjoint_ages, 'geo': _finest_geo}.get(dim.get('dim_type'))
    kept = pick(effective) if pick else None
    if not kept or len(kept) < 2:
        return None
    return list(dict.fromkeys(
        x for o, v in kept for x in _pin_values(dim, o, v)))


def _band_set(dim, effective, values: list) -> dict:
    """What a band filter keeps and leaves out, as labels (for the tile badge)."""
    kept, omitted = [], []
    for o, v in effective:
        used = any(x in values for x in _pin_values(dim, o, v))
        (kept if used else omitted).append((o.get('label') or '').strip())
    return {'column': _col(dim), 'kept': kept, 'omitted': omitted}


def _pin_values(dim, opt, data_value) -> list[str]:
    """Filter values that pin a dimension to one option.

    With a known data value the filter is exact. Otherwise fall back to the
    metadata label plus its trimmed variant (labels may carry indentation
    whitespace the parquet lacks), unless trimming collides with a
    different option.
    """
    if data_value is not None:
        return [data_value]
    lbl = opt.get('label') or ''
    values = [lbl]
    trimmed = lbl.strip()
    all_labels = {(o.get('label') or '') for o in dim.get('options', [])}
    if trimmed != lbl and trimmed not in all_labels:
        values.append(trimmed)
    return values


def _latest_time_entry(time_dim, effective) -> tuple[dict, str | None] | None:
    """(option, data_value) of the most recent period present in the data."""
    best, best_key = None, None
    for o, v in effective:
        p = o.get('parsed') or {}
        year = p.get('year')
        if year is None:
            continue
        sub = p.get('month') or ((p.get('quarter') or 0) * 3) or 12
        key = (year, sub)
        if best_key is None or key > best_key:
            best, best_key = (o, v), key
    if best is None and effective:
        best = effective[-1]
    return best


# Period formats of SDMX TIME_PERIOD values (request_validation's period policy).
_ANNUAL_RE = re.compile(r'^\d{4}$')
_QUARTER_RE = re.compile(r'^\d{4}-Q[1-4]$')
_MONTH_RE = re.compile(r'^\d{4}-(0[1-9]|1[0-2])$')
GRANULARITY_FINEST_FIRST = ('monthly', 'quarterly', 'annual')
MIN_GRANULARITY_POINTS = 3


def _period_granularity(opt: dict, value) -> str | None:
    """annual | quarterly | monthly for one period, from its stored value
    ("2023", "2023-Q1", "2023-01") or, for legacy labels, the parsed option."""
    s = str(value if value is not None else (opt.get('sdmx_value') or '')).strip()
    if _ANNUAL_RE.match(s):
        return 'annual'
    if _QUARTER_RE.match(s):
        return 'quarterly'
    if _MONTH_RE.match(s):
        return 'monthly'
    p = opt.get('parsed') or {}
    if p.get('month'):
        return 'monthly'
    if p.get('quarter'):
        return 'quarterly'
    if p.get('year') is not None:
        return 'annual'
    return None


def pick_granularity(counts: dict) -> str | None:
    """The periodicity to show, from {periodicity: number of periods}. Annual
    wins with at least MIN_GRANULARITY_POINTS points, otherwise the finest
    periodicity that has that many. None when fewer than two periodicities.
    Shared with detect_trends.py."""
    if len(counts) < 2:
        return None
    if counts.get('annual', 0) >= MIN_GRANULARITY_POINTS:
        return 'annual'
    pick = next((g for g in GRANULARITY_FINEST_FIRST
                 if counts.get(g, 0) >= MIN_GRANULARITY_POINTS), None)
    return pick or max(counts, key=lambda g: (counts[g], -GRANULARITY_FINEST_FIRST.index(g)))


def time_granularity(time_dim, actual_values) -> dict | None:
    """The one periodicity a time axis shows when the data mixes several.

    113 parquets hold "2023" next to "2023-Q1" (or "2023-01") in one
    TIME_PERIOD; drawn on one axis, a flow jumps 4x between a year and its
    quarter (C04). Annual wins with at least MIN_GRANULARITY_POINTS points,
    otherwise the finest periodicity that has that many.

    Returns {column, granularity, entries, omitted}, or None when the data
    holds a single periodicity (nothing to restrict).
    """
    if time_dim is None:
        return None
    by: dict = {}
    for o, v in _effective(time_dim, actual_values):
        g = _period_granularity(o, v)
        if g:
            by.setdefault(g, []).append((o, v))
    pick = pick_granularity({g: len(entries) for g, entries in by.items()})
    if pick is None:
        return None
    return {'column': _col(time_dim), 'granularity': pick, 'entries': by[pick],
            'omitted': [g for g in GRANULARITY_FINEST_FIRST if g in by and g != pick]}


def _series_without_total(dim, effective, struct, level: list | None) -> list[str] | None:
    """Filter values for a series dim with its Total left out, or None.

    A Total drawn next to its parts doubles every stack and reads as one more
    category in lines and grouped bars (C01/E3: FOM104G stacked privata +
    publica + Total to twice the real total). The Total stays the off-axis
    pin elsewhere. None when the dim has no Total, or only the Total.
    """
    total = _total_entry(dim, effective, struct)
    if total is None:
        return None
    drop = set(_pin_values(dim, *total))
    if level:
        kept = [m for m in level if m not in drop]
        return kept if kept and len(kept) < len(level) else None
    kept: list = []
    for o, v in effective:
        if o is total[0]:
            continue
        kept.extend(x for x in _pin_values(dim, o, v) if x not in drop)
    return list(dict.fromkeys(kept)) or None


def _time_pin_values(entry) -> list[str]:
    """Filter values for a time pin. With a known data value the pin is
    exact; otherwise (legacy parquet, no actual_values) send every known
    spelling — SDMX value ("2023") AND label variants (" Anul 2023") — so
    the filter matches whichever format the file stores."""
    opt, v = entry
    if v is not None:
        return [v]
    vals = [x for x in (opt.get('sdmx_value'), opt.get('label'),
                        (opt.get('label') or '').strip()) if x]
    return list(dict.fromkeys(vals))


def _latest_time_value(time_dim, effective) -> str | None:
    """Single best filter value of the most recent period (for defaults).

    SDMX-canonical parquets store TIME_PERIOD as normalized values
    ("2023", "2023-Q1"), not the RO labels ("Anul 2023") — prefer the
    option's data/sdmx value for filter matching.
    """
    entry = _latest_time_entry(time_dim, effective)
    if entry is None:
        return None
    opt, v = entry
    return v or opt.get('sdmx_value') or opt['label']


def _non_total_options(dim, actual_values) -> list:
    eff = _effective(dim, actual_values)
    return [(o, v) for o, v in eff
            if not _TOTAL_RE.match((o.get('label') or '').strip())]


def _hierarchy_root_pin(dim, effective) -> tuple[dict, str | None] | None:
    """Top-level option to pin for dims that hide a hierarchy in their labels.

    INS dims like AGR201E's "Grupe de varsta si destinatie economica" carry
    no parent_id data — the tree lives in label indentation ("  Masculi")
    and "- total" suffixes ("Taurine - total"). Summing ALL options of such
    a dim double-counts every level (10.3M "bovines" vs the real 1.9M).
    Returns the first top-level aggregate to pin, or None for flat dims
    (where summing options genuinely equals the total).
    """
    labels = [(o.get('label') or '') for o, _ in effective]
    has_indent = any(l != l.lstrip() for l in labels)
    has_total_suffix = any(_TOTAL_SUFFIX_RE.search(l.strip()) for l in labels)
    if not (has_indent or has_total_suffix):
        return None
    top = [(o, v) for o, v in effective
           if (o.get('label') or '') == (o.get('label') or '').lstrip()]
    if not top:
        return None
    for o, v in top:
        if _TOTAL_SUFFIX_RE.search((o.get('label') or '').strip()):
            return o, v
    if has_indent:
        return top[0]
    return None


def _widest_pin(dim, effective, actual_values) -> tuple[dict, str | None]:
    """The option covering the most parquet rows.

    A forced pin (non-additive dim without a Total) should at least
    represent the dataset's densest slice, not whatever option happens to
    be listed first. actual_values may carry per-value row counts; without
    them, fall back to the first option (ties keep first-listed order).
    """
    counts = (actual_values or {}).get(_col(dim))
    if isinstance(counts, dict):
        return max(effective, key=lambda ov: counts.get(ov[1], 0))
    return effective[0]


def _arbitrary_pin_count(series_col: str, dimensions: list, time_col: str | None,
                         actual_values: dict | None, non_additive: bool) -> int:
    """How many dims a [time × series] slice would pin to an arbitrary
    non-total option (no Total in the data, values not summable)."""
    n = 0
    for d in dimensions:
        c = _col(d)
        if c in (series_col, time_col) or d.get('dim_type') in ('time', 'unit'):
            continue
        eff = _effective(d, actual_values)
        if len(eff) <= 1:
            continue
        if _total_entry(d, eff) is None and non_additive:
            n += 1
    return n


# Charts whose series is a free choice the composer can improve on.
SERIES_RETUNABLE = {'line', 'area_stacked', 'stacked_bar', 'bar_vertical'}


# A geo dim this small and without a national row is a series, not a pin.
MAX_GEO_SERIES = 6


# Below this coefficient of variation the split's series sit on top of each
# other and the legend costs more than it explains (POP107D's SEX: 0.02).
FLAT_SPLIT_CV = 0.05


def _best_temporal_series(dimensions: list, time_col: str | None,
                          actual_values: dict | None, non_additive: bool,
                          struct: dict | None = None):
    """Most informative series split for the evolution chart.

    assign_roles defaults to gender-first, but a substantive categorical dim
    (ownership, category, …) usually tells a richer story than the M/F split.
    Honesty beats richness though: a candidate that forces *other* dims onto
    arbitrary non-total pins loses to one whose slice stays complete.

    A split that does not actually separate loses last: two lines drawn on top
    of each other are a legend, not information.
    Returns a dimension or None (keep the selector's choice).
    """
    ranked = []
    for d in dimensions:
        if d.get('dim_type') in ('time', 'unit'):
            continue
        if d.get('dim_type') == 'geo':
            # A handful of areas with no national row (SAR102D's four
            # macroregions) fit as lines; otherwise geo is the map's job and
            # a pin would show one area as if it were the country (E10).
            eff = _effective(d, actual_values)
            if len(eff) > MAX_GEO_SERIES or _total_entry(d, eff, struct) is not None:
                continue
        n = len(_non_total_options(d, actual_values))
        if not (2 <= n <= 8):
            continue
        pins = _arbitrary_pin_count(_col(d), dimensions, time_col,
                                    actual_values, non_additive)
        substantive = d.get('dim_type') not in ('gender', 'residence', 'age', 'geo')
        cv = dstruct.discrimination(struct, _col(d)) if struct else None
        separates = cv is None or cv >= FLAT_SPLIT_CV
        ranked.append(((-pins, separates, substantive, n), d))
    if not ranked:
        return None
    ranked.sort(key=lambda t: t[0], reverse=True)
    return ranked[0][1]


def retune_ranked_series(ranked: list[dict], dimensions: list, sig: dict,
                         actual_values: dict | None,
                         struct: dict | None = None) -> None:
    """Align ranked_charts' evolution-series defaults with the composer.

    assign_roles defaults to gender-first; the composer overrides that with
    the most informative substantive split for its own tiles
    (_best_temporal_series). Frontends that read ranked_charts directly
    (v1 lens) must get the same default, or the two surfaces tell
    different stories about the same dataset. Mutates entries in place.
    """
    non_additive = _sig_non_additive(sig)
    time_dim = primary_time_dim(dimensions)
    if time_dim is None:
        return
    time_col = _col(time_dim)
    geo_dim = next((d for d in dimensions if d.get('dim_type') == 'geo'), None)
    geo_col = _col(geo_dim) if geo_dim else None
    best = _best_temporal_series(dimensions, time_col, actual_values,
                                 non_additive, struct)
    if best is None:
        return
    for entry in ranked:
        roles = entry.get('roles') or {}
        axis = _chart_axis(entry['chart_type'], roles, time_col, geo_col)
        if (entry['chart_type'] in SERIES_RETUNABLE and axis == 'temporal'
                and roles.get('x_axis') == time_col
                and roles.get('series') != _col(best)):
            entry['roles'] = {**roles, 'series': _col(best)}


def _stack_ok(s_dim: dict, actual_values: dict | None, struct: dict | None,
              non_additive: bool) -> bool:
    """Whether the series' parts add up to a whole: an additive measure, and a
    series dim that is a verified partition (or sex / residence) with no
    hierarchy. Rates or overlapping categories stack into a meaningless total,
    and a 'flat' profile only means no hierarchy was *detected*: AED103A's
    flat series nests "Formala" in "Formala sau non-formala" in "Formala,
    non-formala sau informala". A dim that mixes sex and residence options
    (Masculin, Feminin, Urban, Rural) counts everyone twice, whatever its type."""
    s_struct = (struct or {}).get(_col(s_dim)) or {}
    eff = _effective(s_dim, actual_values)
    partition = (s_struct.get('additive') is True
                 or s_dim.get('dim_type') in PARTITION_DIM_TYPES)
    return (not non_additive and partition
            and (s_struct.get('n_levels') or 0) <= 1
            and ap.partition_kind(o.get('label') or '' for o, _ in eff) != 'mixed'
            and _hierarchy_root_pin(s_dim, eff) is None)


# Time × category tiles: lines stay readable up to a handful of series; the
# stacked renderer keeps at most 8 (it used to drop the rest silently).
MAX_LINE_SERIES = 8
MAX_TIME_STACKED_SERIES = 8
TEMPORAL_VIEW_TYPES = {'lines': 'line', 'stacked': 'stacked_bar', 'heatmap': 'heatmap'}


def _temporal_views(chart_type: str, roles: dict, dimensions: list, time_col: str,
                    actual_values: dict | None, struct: dict | None, non_additive: bool):
    """(chart_type, roles, views, default_view) for a time × category tile
    (a heatmap, stacked bars or stacked areas with years on one axis).

    One category over time is a line. Otherwise the tile offers lines (up to
    MAX_LINE_SERIES series), stacked bars only when the parts add up to a
    whole (`_stack_ok`), and the heatmap; it opens on stacked bars when the
    selector chose them and they are honest, else on lines, else on the
    heatmap. 904 of 1,111 composed stacked tiles stacked rates or
    overlapping categories before this.
    """
    cat = roles.get('series') if roles.get('x_axis') == time_col else roles.get('x_axis')
    s_dim = next((d for d in dimensions if _col(d) == cat), None) if cat else None
    n_s = len(_non_total_options(s_dim, actual_values)) if s_dim else 0
    roles = {**roles, 'x_axis': time_col, 'series': cat if n_s >= 2 else None}
    if n_s < 2:
        return 'line', roles, None, None
    views = []
    if n_s <= MAX_LINE_SERIES:
        views.append('lines')
    if n_s <= MAX_TIME_STACKED_SERIES and _stack_ok(s_dim, actual_values, struct, non_additive):
        views.append('stacked')
    views.append('heatmap')
    default = ('stacked' if chart_type in ('stacked_bar', 'area_stacked') and 'stacked' in views
               else 'lines' if 'lines' in views else 'heatmap')
    if len(views) == 1:          # too many series for lines: the heatmap alone
        return 'heatmap', roles, None, 'heatmap'
    if default == 'stacked' and chart_type == 'area_stacked':
        return 'area_stacked', roles, views, default     # the selector's stacked areas, kept
    return TEMPORAL_VIEW_TYPES[default], roles, views, default


def _categorical_views(roles: dict, dimensions: list, actual_values: dict | None,
                       struct: dict | None, non_additive: bool):
    """(roles, views) for a category × category heatmap tile, or None when
    its series has fewer than two real values.

    The wider dim becomes the bar categories (x_axis); the other is the series
    the bars view picks one value of. Stacking is offered only when the parts
    add up to a whole: an additive measure, and a series dim that is a
    verified partition (or sex / residence) with no hierarchy. Rates or
    overlapping categories stack into a meaningless total, and a 'flat'
    profile only means no hierarchy was *detected*: AED103A's flat series
    nests "Formala" in "Formala sau non-formala" in "Formala, non-formala
    sau informala".
    """
    by_col = {_col(d): d for d in dimensions}
    x_dim, s_dim = by_col.get(roles.get('x_axis')), by_col.get(roles.get('series'))
    if x_dim is None or s_dim is None:
        return None
    n_x = len(_non_total_options(x_dim, actual_values))
    n_s = len(_non_total_options(s_dim, actual_values))
    if min(n_x, n_s) < 2:
        return None
    if n_s > n_x:
        x_dim, s_dim, n_s = s_dim, x_dim, n_x
        roles = {**roles, 'x_axis': _col(x_dim), 'series': _col(s_dim)}
    views = ['bars']
    if n_s <= MAX_GROUPED_SERIES:
        views.append('grouped')
    if n_s <= MAX_STACKED_SERIES and _stack_ok(s_dim, actual_values, struct, non_additive):
        views.append('stacked')
    views.append('heatmap')
    return roles, views


def _chart_axis(chart_type: str, roles: dict, time_col: str | None,
                geo_col: str | None = None) -> str:
    if chart_type == 'bar_vertical':
        return 'temporal' if time_col and roles.get('x_axis') == time_col else 'ranking'
    if chart_type == 'bubble':
        # Geo bubble is spatial; the no-geo variant is a multi-series time chart
        return 'spatial' if geo_col and roles.get('x_axis') == geo_col else 'temporal'
    return CHART_AXIS.get(chart_type, 'structural')


def _slice_id(group_by: list, filters: dict) -> str:
    key = json.dumps([group_by, filters], sort_keys=True, ensure_ascii=False)
    return hashlib.md5(key.encode('utf-8')).hexdigest()[:10]


def _sig_non_additive(sig: dict) -> bool:
    """Indicator-level additivity: the dataset's verified `_measure` (name,
    definition, structure) when the caller computed it, else the unit type."""
    m = sig.get('_measure')
    if m:
        return m == 'non_additive'
    return ap.classify_measure(sig.get('primary_unit_type')) == 'non_additive'


def spec_decision(spec: dict, dimensions: list, actual_values: dict | None,
                  struct: dict | None, non_additive: bool,
                  levels: dict | None = None) -> 'ap.AggregationDecision':
    """The shared aggregation verdict for one composed slice.

    Composer tiles, insights and headlines all go through aggregation_policy.decide
    with the same inputs, so they cannot disagree about the same slice.
    """
    effective = {_col(d): _effective(d, actual_values) for d in dimensions}
    return ap.decide(
        dimensions=dimensions, effective=effective,
        group_by=spec['group_by'], filters=spec['filters'], struct=struct,
        measure='non_additive' if non_additive else 'additive', levels=levels)


def _suppressed(chart_id: str, axis: str, decision) -> dict:
    return {'id': chart_id, 'axis': axis, 'outcome': decision.outcome,
            'reason': decision.reason, 'column': decision.blocking_dimension}


def _aggregation_block(decision) -> dict:
    """Compact decision payload attached to tile specs (data.aggregation)."""
    d = decision.to_dict()
    d.pop('filters', None)       # already spec.filters
    d.pop('agg_func', None)
    return d


class _SliceProbe:
    """Checks a composed slice against the parquet, the way `/data` will.

    Two failures the metadata cannot see: pins chosen per dimension that never
    co-occur (ASS118A: unit 'Milioane lei' only before 2004, time pinned to
    2023; E8), and slices the unique-grain gate refuses (A04/E7). The composer
    used to propose such tiles and the page rendered them empty.
    """

    def __init__(self, conn, code: str, dimensions: list):
        from app.services.query_builder import resolve_parquet_schema
        self.conn, self.code, self.dimensions = conn, code, dimensions
        self.schema = resolve_parquet_schema(conn, code)
        self.path = str(PARQUET_DIR / f'{code}.parquet')

    def _file_filters(self, filters: dict) -> dict:
        from app.services.query_builder import adapt_to_parquet
        _, _, ff = adapt_to_parquet(self.schema, self.dimensions, None,
                                    {k: list(v) for k, v in filters.items() if v})
        return ff

    def _where(self, file_filters: dict) -> tuple[str, list]:
        from app.services.query_builder import quote_ident
        cols = set(self.schema.get('columns') or [])
        where, params = [], []
        for c, vs in file_filters.items():
            if c not in cols:
                continue
            where.append(f"CAST({quote_ident(c)} AS VARCHAR) IN ({', '.join('?' for _ in vs)})")
            params.extend(str(v) for v in vs)
        return (f"WHERE {' AND '.join(where)}" if where else ''), params

    def has_rows(self, filters: dict) -> bool | None:
        where, params = self._where(self._file_filters(filters))
        try:
            return self.conn.execute(f"SELECT 1 FROM read_parquet(?) {where} LIMIT 1",
                                     [self.path, *params]).fetchone() is not None
        except Exception:
            log.exception('slice probe failed matrix=%s', self.code)
            return None

    def values_with(self, col: str, filters: dict) -> dict:
        """{value: rows} of `col` among the rows matching `filters`."""
        from app.services.query_builder import quote_ident
        fcol = self._file_filters({col: ['x']})
        fcol = next(iter(fcol), col)
        if fcol not in set(self.schema.get('columns') or []):
            return {}
        where, params = self._where(self._file_filters(filters))
        try:
            rows = self.conn.execute(
                f"SELECT CAST({quote_ident(fcol)} AS VARCHAR), count(*) FROM read_parquet(?) "
                f"{where} GROUP BY 1", [self.path, *params]).fetchall()
        except Exception:
            log.exception('slice probe failed matrix=%s', self.code)
            return {}
        return {r[0]: r[1] for r in rows if r[0] is not None}

    def drawn_values(self, col: str, filters: dict, time_dim, actual_values,
                     latest_only: bool) -> dict:
        """{value: rows} of `col` in what the tile draws. A time axis draws every
        period; a timeline (pyramid) opens on the latest one (`latest_only`); a
        pinned period is already in the filters."""
        if latest_only:
            time_col = _col(time_dim)
            present = self.values_with(time_col, filters)
            latest = _latest_time_entry(time_dim, [
                (o, v) for o, v in _effective(time_dim, actual_values)
                if any(x in present for x in _pin_values(time_dim, o, v))])
            if latest is None:
                return {}
            filters = {**filters, time_col: [
                x for x in _pin_values(time_dim, *latest) if x in present]}
        return self.values_with(col, filters)

    def empties_a_period(self, col: str, values: list, filters: dict, time_dim,
                         actual_values) -> bool:
        """Would restricting `col` to `values` leave a period of the tile's year
        control without rows? One query: the periods that do have rows."""
        time_col = _col(time_dim)
        others = {k: v for k, v in filters.items() if k != time_col}
        present = self.values_with(time_col, {**others, col: values})
        return any(v is not None and str(v) not in present
                   for _, v in _effective(time_dim, actual_values))

    def repin(self, spec: dict, actual_values, struct) -> dict:
        """Re-pick off-axis pins when their combination matches no row.

        Time keeps its latest-period pin; a unit (then any other pinned dim)
        is re-picked among the values present with the remaining pins. Only
        two or more constrained columns can fail to co-occur: each single pin
        exists in the data by construction.
        """
        filters = spec['filters']
        if sum(1 for v in filters.values() if v) < 2 or self.has_rows(filters) is not False:
            return spec
        cands = [d for d in self.dimensions
                 if _col(d) in filters and _col(d) not in spec['group_by']
                 and d.get('dim_type') != 'time']
        cands.sort(key=lambda d: d.get('dim_type') != 'unit')
        for d in cands:
            c = _col(d)
            others = {k: v for k, v in filters.items() if k != c}
            present = self.values_with(c, others)
            if not present:
                continue
            eff = [(o, v) for o, v in _effective(d, actual_values)
                   if any(x in present for x in _pin_values(d, o, v))]
            total = _total_entry(d, eff, struct) if eff else None
            if d.get('dim_type') == 'unit' and eff:
                pick = _pin_values(d, *eff[0])
            elif total:
                pick = _pin_values(d, *total)
            else:
                pick = [max(present, key=present.get)]
            new = {**filters, c: [x for x in pick if x in present] or pick}
            return {**spec, 'filters': new, 'slice_id': _slice_id(spec['group_by'], new)}
        return spec

    def refusal(self, spec: dict, decision) -> dict | None:
        """What `/data` would refuse this slice for: the grain gate on the rows
        the decision reads, then the headline series' source-total gate."""
        from app.services import grain_guard
        filters = self._file_filters(decision.effective_filters or spec['filters'])
        g = grain_guard.check_slice(self.conn, self.code, filters, None,
                                    self.schema.get('value_column') or 'OBS_VALUE',
                                    path=self.path)
        if not g.get('ok'):
            return {'reason': g.get('reason'), 'evidence': g.get('evidence')}
        time_cols = {_col(d) for d in self.dimensions if d.get('dim_type') == 'time'}
        gb = spec['group_by']
        if len(gb) == 1 and gb[0] in time_cols \
                and all(c in time_cols for c, v in spec['filters'].items() if v):
            from app.services.dataset_meta import source_total_gate, withholds_source_total
            reason, _ = source_total_gate(self.conn, self.code, decision)
            if withholds_source_total(reason):
                return {'reason': reason, 'evidence': 'source_total'}
        return None


def _settle(spec: dict, dimensions: list, actual_values, struct, non_additive: bool,
            probe: '_SliceProbe | None'):
    """(spec, decision, refusal) for one composed slice: co-occurring pins,
    the shared aggregation verdict, then what `/data` would refuse."""
    if probe is not None:
        spec = probe.repin(spec, actual_values, struct)
    decision = spec_decision(spec, dimensions, actual_values, struct, non_additive)
    refusal = probe.refusal(spec, decision) if (probe is not None and decision.available) \
        else None
    return spec, decision, refusal


def _band_slice(spec: dict, roles: dict, chart_type: str, dimensions: list, time_dim,
                actual_values, struct, probe: '_SliceProbe | None') -> tuple[dict, dict | None]:
    """(spec, band_set) for a settled tile (DP-10): a bar or pyramid axis with
    no verified level keeps non-overlapping options, chosen among those with
    rows in what the tile draws (for geo: the level is chosen there, and all its
    members are kept). Fewer than two such options, or a geo level that would
    empty a period of the year control: no band set, so the restriction never
    empties a tile. Never used to sum."""
    if probe is None or chart_type not in BAND_SET_CHARTS:
        return spec, None
    time_col = _col(time_dim) if time_dim else None
    # Time on the timeline role only: the tile opens on one period of it.
    latest_only = bool(time_col) and roles.get('timeline') == time_col and time_col not in (
        roles.get('x_axis'), roles.get('series'), roles.get('facet'))
    banded = []
    for col in dict.fromkeys(roles.get(r) for r in ('x_axis', 'series', 'facet')):
        dim = next((d for d in dimensions if _col(d) == col), None)
        if dim is None or col not in spec['group_by'] or dim.get('dim_type') not in ('age', 'geo'):
            continue
        eff = _effective(dim, actual_values)
        if _level_filter(dim, eff, struct) is not None:
            continue        # a verified level always wins
        present = probe.drawn_values(col, spec['filters'], time_dim, actual_values,
                                     latest_only)
        drawn = [(o, v) for o, v in eff
                 if any(x in present for x in _pin_values(dim, o, v))]
        band = _axis_band_filter(dim, drawn)
        if not band:
            continue
        if dim['dim_type'] == 'geo':
            # The drawn period picks the level; every member of it stays, so a
            # reader who picks another period keeps all its areas.
            level = next(o['parsed']['geo_level'] for o, v in drawn
                         if band[0] in _pin_values(dim, o, v))
            band = list(dict.fromkeys(
                x for o, v in eff if (o.get('parsed') or {}).get('geo_level') == level
                for x in _pin_values(dim, o, v)))
            drawn = eff
            if time_col in spec['filters'] and time_col not in spec['group_by'] \
                    and probe.empties_a_period(col, band, spec['filters'], time_dim,
                                               actual_values):
                continue
        filters = {**spec['filters'], col: band}
        spec = {**spec, 'filters': filters,
                'slice_id': _slice_id(spec['group_by'], filters)}
        banded.append(_band_set(dim, drawn, band))
    if not banded:
        return spec, None
    # One entry per tile; two restricted axes are listed together.
    return spec, {'column': banded[0]['column'],
                  'kept': [x for b in banded for x in b['kept']],
                  'omitted': [x for b in banded for x in b['omitted']]}


def _refused(chart_id: str, axis: str, refusal: dict) -> dict:
    return {'id': chart_id, 'axis': axis, 'outcome': 'unavailable',
            'reason': refusal['reason'], 'column': None,
            'evidence': refusal.get('evidence')}


# Chart modules with a built-in timeline browser; for any other chart a
# 'timeline' role is dropped from the slice so time gets pinned to the
# latest period instead (their renderers would otherwise sum across years).
TIMELINE_CAPABLE = {'choropleth', 'population_pyramid', 'grouped_bar'}


def _build_slice(roles: dict, dimensions: list, time_dim,
                 chart_type: str | None = None,
                 actual_values: dict | None = None,
                 non_additive: bool = False,
                 struct: dict | None = None,
                 levels: dict | None = None,
                 time_gran: dict | None = None,
                 drop_series_total: bool = False) -> dict:
    """Declarative data spec for one chart: GROUP BY its role dims, pin every
    other dim to its Total option (avoids double-count sums), pin time to the
    latest period when time is not an axis.

    `time_gran` (from time_granularity) keeps a mixed-periodicity time dim to
    one periodicity, on an axis and in the latest-period pin alike.
    `drop_series_total` leaves the Total out of the series dim (dashboard tiles;
    see _series_without_total).

    Pins only use values present in the parquet. When a dim has no Total in
    the data, additive values are left unfiltered (sum = total) while
    non-additive ones (means/rates) get pinned to the first real option —
    the tile chip discloses the pin.

    Dimensions the profiler found to carry several levels are restricted to
    one level whether or not they sit on an axis, because mixing grains
    double-counts in both positions. `levels` overrides the default level
    per column (the level switcher).
    """
    group_by = []
    slice_roles = ('x_axis', 'series', 'facet', 'timeline') \
        if (chart_type is None or chart_type in TIMELINE_CAPABLE) \
        else ('x_axis', 'series', 'facet')
    for role in slice_roles:
        c = roles.get(role)
        if c and c not in group_by:
            group_by.append(c)

    filters: dict = {}

    levels = levels or {}
    gran_col = time_gran['column'] if time_gran else None
    for dim in dimensions:
        c = _col(dim)
        eff = _effective(dim, actual_values)
        n_present = len(eff)
        if c == gran_col:
            eff = time_gran['entries']
        if c in group_by:
            if c == gran_col:
                filters[c] = list(dict.fromkeys(
                    x for e in eff for x in _time_pin_values(e)))
                continue
            # On an axis: keep every option of one level, drop the others.
            # exclude_total cannot reach this case — sibling levels are not
            # spelled "total", they are just a coarser grain of the same thing.
            lvl = _level_filter(dim, eff, struct, levels.get(c))
            if drop_series_total and c == roles.get('series') \
                    and dim.get('dim_type') != 'time':
                lvl = _series_without_total(dim, eff, struct, lvl) or lvl
            if lvl:
                filters[c] = lvl
            continue
        if n_present <= 1:
            continue  # singleton in the data — nothing to pin
        if dim.get('dim_type') == 'unit':
            # Multi-unit dataset: mixing units in one SUM is meaningless —
            # pin the first unit option.
            opt, val = eff[0]
            filters[c] = _pin_values(dim, opt, val)
            continue
        if dim.get('dim_type') == 'time':
            # Pin time to the latest period only when no time dim is on an
            # axis. With a time axis present, a *secondary* time dim (base
            # year of an index series) is left unfiltered — its coverage
            # windows don't overlap, and pinning would truncate the series.
            has_time_axis = any(
                d2.get('dim_type') == 'time' and _col(d2) in group_by
                for d2 in dimensions)
            if not has_time_axis:
                latest = _latest_time_entry(dim, eff)
                if latest:
                    filters[c] = _time_pin_values(latest)
            continue
        total = _total_entry(dim, eff, struct)
        if total:
            filters[c] = _pin_values(dim, *total)
            continue
        # No total to pin. A verified level still sums to the whole domain
        # exactly once, so restricting to it is both honest and complete —
        # this is what stops POP107D reporting 38.8M people instead of 19M.
        lvl = _level_filter(dim, eff, struct, levels.get(c))
        if lvl:
            filters[c] = lvl
        elif non_additive:
            opt, val = _widest_pin(dim, eff, actual_values)
            filters[c] = _pin_values(dim, opt, val)
        else:
            # Additive + no total: leaving the dim unfiltered (sum = total)
            # is only honest for flat partitions — label-encoded hierarchies
            # double-count, so pin their top-level aggregate instead.
            root = _hierarchy_root_pin(dim, eff)
            if root:
                filters[c] = _pin_values(dim, *root)

    return {
        'group_by': group_by,
        'filters': filters,
        'slice_id': _slice_id(group_by, filters),
    }


def _tile_controls(spec: dict, dimensions: list, actual_values: dict | None,
                   struct: dict | None = None,
                   probe: '_SliceProbe | None' = None) -> list:
    """One control per constrained dim of a tile — the constraint is a default
    the user can change, not a verdict. Options are data-grounded; values
    match the slice filter values exactly.

    With a `probe`, a period control also lists `empty_periods`: those with no
    rows under the tile's composed (default) filters. They stay in `options`,
    because another choice of another control may hold them.

    Two kinds of constraint, and they must not be rendered the same way:
      mode 'pin'   — the dim is held at one option; the control picks another.
      mode 'level' — the dim is shown at one grain (5-year bands, counties);
                     the control switches grain, it does not pick a value.
    """
    controls = []
    for dim in dimensions:
        c = _col(dim)
        if c not in spec['filters']:
            continue
        eff = _effective(dim, actual_values)
        if len(eff) <= 1:
            continue
        options = [{'label': (o.get('label') or '').strip(),
                    'value': v if v is not None else o.get('label')}
                   for o, v in eff]
        if dim.get('dim_type') == 'time':
            options = list(reversed(options))  # newest first

        applied = spec['filters'][c]
        # Grain is a property of the dimension, not of a tile: it lives in one
        # global switcher. A tile control that only re-picks a grain is either
        # a duplicate of it or — on tiles that aggregate the dim away — a
        # no-op (POP107D's county ranking is identical at either age grain).
        if len(applied) > 1:
            continue
        controls.append({
            'column': c,
            'label': (dim.get('dim_label') or '').strip(),
            'dim_type': dim.get('dim_type'),
            'options': options,
            'default': applied[0],
            'mode': 'pin',
        })
        if probe is not None and dim.get('dim_type') == 'time':
            others = {k: v for k, v in spec['filters'].items() if k != c}
            present = probe.values_with(c, others)
            # No answer from the probe: mark nothing.
            empty = [o['value'] for o in options if str(o['value']) not in present] \
                if present else []
            if empty:
                controls[-1]['empty_periods'] = empty
    return controls


def _applied_level_id(struct: dict, col: str, applied: list) -> str | None:
    """Which level the slice's filter values correspond to."""
    got = set(map(str, applied))
    for lvl in (struct.get(col, {}).get('levels') or []):
        if got == {str(m) for m in (lvl.get('members') or [])}:
            return lvl.get('level_id')
    return struct.get(col, {}).get('default_level')


def _annotations_for(axis: str, group_by: list, time_col: str | None, trend: dict) -> list:
    """Zero-cost annotations from precomputed dataset_trends signals."""
    anns = []
    if not trend:
        return anns

    def _json_list(key):
        raw = trend.get(key)
        if not raw:
            return []
        try:
            vals = json.loads(raw) if isinstance(raw, str) else raw
            return vals if isinstance(vals, list) else []
        except (json.JSONDecodeError, TypeError):
            return []

    if axis == 'temporal' and time_col in group_by:
        for y in _json_list('breakpoint_years')[:3]:
            anns.append({'type': 'breakpoint', 'year': y})
        peak, trough = trend.get('max_value_year'), trend.get('min_value_year')
        if peak and peak != trough:
            anns.append({'type': 'peak', 'year': peak})
        if trough and trough != peak:
            anns.append({'type': 'trough', 'year': trough})
    elif axis == 'spatial':
        outliers = _json_list('geo_outlier_counties')
        if outliers:
            anns.append({'type': 'outlier_regions', 'values': outliers})
    return anns


def compose_dashboard(sig: dict, ranked: list[dict], dimensions: list,
                      trend: dict | None = None,
                      actual_values: dict | None = None,
                      struct: dict | None = None, *,
                      conn=None, code: str | None = None) -> dict | None:
    """Compose the dashboard recipe from ranked charts (roles pre-assigned).

    actual_values maps dim column → set of values present in the parquet;
    slices and filters are restricted to them so tiles never pin on
    metadata-only options.

    With `conn` and `code`, every slice is also checked against the parquet
    (_SliceProbe): pins that match no row are re-picked, and a tile the
    unique-grain gate or the source-total gate refuses goes to `suppressed`
    with its reason instead of rendering empty.

    Returns the `composition` block for chart_config, or None when there is
    nothing rankable (frontend falls back to single-chart behaviour).
    """
    trend = trend or {}
    non_additive = _sig_non_additive(sig)
    time_dim = primary_time_dim(dimensions)
    geo_dim = next((d for d in dimensions if d.get('dim_type') == 'geo'), None)
    time_col = _col(time_dim) if time_dim else None
    geo_col = _col(geo_dim) if geo_dim else None
    # Mixed periodicity: every tile shows (and pins) one periodicity.
    time_gran = time_granularity(time_dim, actual_values)
    probe = None
    if conn is not None and code and (PARQUET_DIR / f'{code}.parquet').exists():
        probe = _SliceProbe(conn, code, dimensions)

    def settle(spec):
        return _settle(spec, dimensions, actual_values, struct, non_additive, probe)

    def settle_banded(spec, roles, chart_type):
        spec, decision, refusal = settle(spec)
        if decision.available and not refusal:
            narrow, band_set = _band_slice(spec, roles, chart_type, dimensions, time_dim,
                                           actual_values, struct, probe)
            if band_set:
                again = settle(narrow)
                if again[1].available and not again[2]:
                    return (*again, band_set)
        return spec, decision, refusal, None

    candidates = [r for r in ranked
                  if r['chart_type'] != 'table' and r.get('score', 0) >= MIN_SCORE]
    if not candidates:
        candidates = [r for r in ranked if r['chart_type'] != 'table'][:1]
    if not candidates:
        return None

    # Hero + axis-diverse sides. Dense overview charts (heatmap) may rank
    # first but never lead — the hero must be readable at a glance.
    hero = next((r for r in candidates
                 if r['chart_type'] not in NON_HERO_CHARTS), candidates[0])
    picked = [hero]
    hero_axis = _chart_axis(hero['chart_type'],
                            hero.get('roles', {}), time_col, geo_col)
    axes_used = {hero_axis}
    for r in candidates:
        if r is hero:
            continue
        if len(picked) >= MAX_CHARTS:
            break
        axis = _chart_axis(r['chart_type'], r.get('roles', {}), time_col, geo_col)
        if axis not in axes_used:
            picked.append(r)
            axes_used.add(axis)

    charts = []
    suppressed = []     # tiles whose aggregate the shared policy refused
    for entry in picked:
        chart_type = entry['chart_type']
        roles = entry.get('roles', {})
        # A small_multiples pick without a facet dim degrades to a single
        # panel — render it as the line it actually is (AMG101E case).
        if chart_type == 'small_multiples' and not roles.get('facet'):
            chart_type = 'line'
        # A heatmap needs two axes. With no second categorical, use time as
        # the x axis (cat × time grid — the renderer keeps all periods only
        # when time is x); without time either, the tile can't render.
        if chart_type == 'heatmap' and not roles.get('series'):
            if time_col and (sig.get('time_points') or 0) >= 2:
                roles = {**roles, 'x_axis': time_col, 'series': roles.get('x_axis')}
            else:
                continue
        views = None
        if chart_type == 'heatmap' and time_col not in (roles.get('x_axis'), roles.get('series')):
            got = _categorical_views(roles, dimensions, actual_values, struct, non_additive)
            if got is None:
                # One series value: a one-row heatmap is a bar chart drawn as
                # colour (AED313A). Show the bars, unless a tile already does.
                if any(c['roles'].get('x_axis') == roles.get('x_axis') for c in charts):
                    continue
                chart_type, roles = 'horizontal_bar', {**roles, 'series': None}
            else:
                roles, views = got
        axis = _chart_axis(chart_type, roles, time_col, geo_col)
        # Evolution charts: swap the selector's gender-first series for the
        # most informative real split (copy — ranked_charts keep their roles).
        if chart_type in SERIES_RETUNABLE and axis == 'temporal' \
                and roles.get('x_axis') == time_col:
            best = _best_temporal_series(dimensions, time_col,
                                         actual_values, non_additive, struct)
            if best is not None and _col(best) != roles.get('series'):
                roles = {**roles, 'series': _col(best)}
        default_view = None
        n_periods = len((actual_values or {}).get(time_col) or ()) if (time_col and actual_values) \
            else (sig.get('time_points') or 0)
        if time_col and n_periods < 2 and time_col in (roles.get('x_axis'), roles.get('series')):
            # One period is not an evolution (AED109A: "Evoluție în timp" of
            # 2022 alone). Show its categories as bars, unless a tile does.
            cat = roles.get('series') if roles.get('x_axis') == time_col else roles.get('x_axis')
            if not cat or any(c['roles'].get('x_axis') == cat for c in charts):
                continue
            chart_type, roles, views = 'horizontal_bar', {**roles, 'x_axis': cat, 'series': None}, None
            axis = _chart_axis(chart_type, roles, time_col, geo_col)
        elif chart_type in ('heatmap', 'stacked_bar', 'area_stacked') and time_col \
                and time_col in (roles.get('x_axis'), roles.get('series')):
            chart_type, roles, views, default_view = _temporal_views(
                chart_type, roles, dimensions, time_col, actual_values, struct, non_additive)
            if default_view is None and any(c['axis'] == 'temporal' for c in charts):
                continue        # one category over time: a line tile already shows it
            same = next((c for c in charts if c['roles'].get('x_axis') == roles.get('x_axis')
                         and c['roles'].get('series') == roles.get('series')), None)
            if same is not None:
                # A line tile already draws these series: give it the views.
                if views and not same.get('views') and same['chart_type'] == 'line':
                    same['views'] = views
                    same['default_view'] = 'lines'
                continue
            axis = _chart_axis(chart_type, roles, time_col, geo_col)
        spec = _build_slice(roles, dimensions, time_dim, chart_type,
                            actual_values, non_additive, struct,
                            time_gran=time_gran, drop_series_total=True)
        spec, decision, refusal, band_set = settle_banded(spec, roles, chart_type)
        if not decision.available:
            suppressed.append(_suppressed(entry['chart_type'], axis, decision))
            continue
        if refusal:
            suppressed.append(_refused(entry['chart_type'], axis, refusal))
            continue
        spec['aggregation'] = _aggregation_block(decision)
        charts.append({
            'id': entry['chart_type'],
            'chart_type': chart_type,
            'axis': axis,
            'title_hint': AXIS_TITLE_HINTS.get(axis, axis),
            'score': entry.get('score'),
            'roles': roles,
            'data': spec,
            'controls': _tile_controls(spec, dimensions, actual_values, struct, probe),
            'annotations': _annotations_for(axis, spec['group_by'], time_col, trend),
        })
        if band_set:
            charts[-1]['band_set'] = band_set
        if views and default_view:
            charts[-1]['views'] = views
            charts[-1]['default_view'] = default_view
        elif views:
            # When a ranking tile already draws these categories as bars,
            # open on the view it doesn't show.
            ranked_x = any(c['chart_type'] == 'horizontal_bar'
                           and c['roles'].get('x_axis') == roles.get('x_axis')
                           for c in charts[:-1])
            charts[-1]['views'] = views
            charts[-1]['default_view'] = (
                'bars' if not ranked_x else 'grouped' if 'grouped' in views else 'heatmap')

    # Synthesize missing companions the hero axis wants
    for want in COMPANION_AXES.get(hero_axis, []):
        if want in axes_used or len(charts) >= MAX_CHARTS:
            continue
        if want == 'temporal' and time_col and (sig.get('time_points') or 0) >= 3:
            roles = {'x_axis': time_col}
            best = _best_temporal_series(dimensions, time_col,
                                         actual_values, non_additive, struct)
            if best is not None:
                roles['series'] = _col(best)
            spec = _build_slice(roles, dimensions, time_dim,
                                actual_values=actual_values,
                                non_additive=non_additive, struct=struct,
                                time_gran=time_gran, drop_series_total=True)
            spec, decision, refusal = settle(spec)
            if not decision.available or refusal:
                suppressed.append(_refused('trend', 'temporal', refusal) if refusal
                                  else _suppressed('trend', 'temporal', decision))
                axes_used.add('temporal')
                continue
            spec['aggregation'] = _aggregation_block(decision)
            charts.append({
                'id': 'trend',
                'chart_type': 'line',
                'axis': 'temporal',
                'title_hint': AXIS_TITLE_HINTS['temporal'],
                'score': None,
                'synthesized': True,
                'roles': roles,
                'data': spec,
                'controls': _tile_controls(spec, dimensions, actual_values, struct, probe),
                'annotations': _annotations_for('temporal', spec['group_by'],
                                                time_col, trend),
            })
            axes_used.add('temporal')
        elif want == 'ranking':
            # Geo dim first; otherwise the widest real categorical dim —
            # a ranked bar is the readable view of a high-cardinality dim
            # (e.g. 68 CAEN activities) that heatmaps/lines can't show.
            rank_dim = None
            if geo_dim and (sig.get('geo_count') or 0) >= 5:
                rank_dim = geo_dim
            else:
                widest, widest_n = None, 0
                for d in dimensions:
                    if d.get('dim_type') in ('time', 'unit'):
                        continue
                    n = len(_effective(d, actual_values))
                    if n > widest_n:
                        widest, widest_n = d, n
                if widest_n >= MIN_RANKING_OPTIONS:
                    rank_dim = widest
            if rank_dim is None:
                continue
            roles = {'x_axis': _col(rank_dim)}
            spec = _build_slice(roles, dimensions, time_dim, 'horizontal_bar',
                                actual_values, non_additive, struct,
                                time_gran=time_gran, drop_series_total=True)
            spec, decision, refusal, band_set = settle_banded(spec, roles, 'horizontal_bar')
            if not decision.available or refusal:
                suppressed.append(_refused('ranking', 'ranking', refusal) if refusal
                                  else _suppressed('ranking', 'ranking', decision))
                axes_used.add('ranking')
                continue
            spec['aggregation'] = _aggregation_block(decision)
            charts.append({
                'id': 'ranking',
                'chart_type': 'horizontal_bar',
                'axis': 'ranking',
                'title_hint': AXIS_TITLE_HINTS['ranking'],
                'score': None,
                'synthesized': True,
                'roles': roles,
                'data': spec,
                'controls': _tile_controls(spec, dimensions, actual_values, struct, probe),
                'annotations': [],
                **({'band_set': band_set} if band_set else {}),
            })
            axes_used.add('ranking')

    n = min(len(charts), MAX_CHARTS)
    if n == 0:
        # Every tile would have shown an uncertain aggregate. Say so; the
        # frontend already falls back to its no-composition path on empty
        # `charts`, and raw table access is unaffected.
        return {'layout': None, 'charts': [], 'default_filters': {},
                'filter_dims': [], 'grain_dims': [], 'dim_levels': {},
                'suppressed': suppressed}
    charts = charts[:n]
    wide = [c for c in charts if c['chart_type'] in WIDE_CHARTS]
    if wide and n >= 2:
        charts = [c for c in charts if c not in wide] + wide
        layout, slots = LAYOUTS_WIDE[n], SLOTS_WIDE[n]
    else:
        layout, slots = LAYOUTS[n], SLOTS[n]
    for chart, slot in zip(charts, slots):
        chart['slot'] = slot
        if time_gran and time_gran['column'] in chart['data']['group_by']:
            # Disclosed, not silent: the other periodicities exist in the data.
            chart['granularity'] = time_gran['granularity']
            chart['granularity_omitted'] = time_gran['omitted']

    grain_dims = _grain_dims(dimensions, actual_values, struct)

    # Dims no chart consumes as an axis → compact filter row. Options are
    # restricted to values present in the data; dims that are singletons in
    # the parquet (whatever metadata claims) get no control at all.
    consumed = {c for ch in charts for c in ch['data']['group_by']}
    filter_dims = []
    for d in dimensions:
        c = _col(d)
        if c in consumed:
            continue
        # A dim that nests inside a charted one is already summed into it
        # correctly. Offering it as a filter only lets the reader collapse a
        # 41-county ranking to the single county holding the locality they
        # picked — see BACKLOG for the drill-down that should replace it.
        parent = dstruct.nests_in(struct, c) if struct else None
        if parent and parent in consumed:
            continue
        eff = _effective(d, actual_values)
        if len(eff) <= 1:
            continue
        options = [{'label': (o.get('label') or '').strip(),
                    'value': v if v is not None else o.get('label')}
                   for o, v in eff]
        total = _total_entry(d, eff, struct)
        is_time = d.get('dim_type') == 'time'
        lvl = None if (total or is_time) else _level_filter(d, eff, struct)
        root = None if (total or is_time or lvl) else _hierarchy_root_pin(d, eff)
        if total:
            default = total[1] if total[1] is not None else total[0].get('label')
        elif is_time:
            default = _latest_time_value(
                d, time_gran['entries'] if time_gran and time_gran['column'] == c else eff)
        elif lvl:
            # Several grains of the same thing in one dim: "Toate" would sum
            # them all and count the domain once per grain. Default to one
            # level; the control switches grain rather than picking a value.
            default = lvl
        elif root:
            # Label-encoded hierarchy: "Toate" would double-count levels —
            # default to the top-level aggregate instead.
            default = root[1] if root[1] is not None else root[0].get('label')
        else:
            default = None if not non_additive and d.get('dim_type') != 'unit' \
                else options[0]['value']
        # "Toate" (unfiltered sum) only makes sense for additive values
        # without an explicit total; units and time never sum meaningfully.
        allow_all = (default is None)
        if lvl and dstruct.level_choices(struct, c):
            continue  # driven by the global grain switcher
        widget = ('single_select' if len(eff) > 25
                  else 'multi_select' if len(eff) > 6 else 'pill_group')
        filter_dims.append(
            {'column': c, 'label': d.get('dim_label'),
             'dim_type': d.get('dim_type'), 'widget': widget,
             'options': options, 'default': default,
             'allow_all': allow_all, 'mode': 'pin'})

    # Dims in the global filter row already control every tile — a per-tile
    # select for them would be a duplicate.
    filter_cols = {fd['column'] for fd in filter_dims}
    if filter_cols:
        for ch in charts:
            ch['controls'] = [c for c in ch.get('controls', [])
                              if c['column'] not in filter_cols]

    return {
        'layout': layout,
        'charts': charts,
        'default_filters': {'exclude_total': True, 'time': 'latest'},
        'filter_dims': filter_dims,
        'grain_dims': grain_dims,
        'dim_levels': {g['column']: g.pop('_members') for g in grain_dims},
        'suppressed': suppressed,
    }


# A level the client can switch to has to ship its member values; beyond this
# many they are not worth the payload (and a 3,000-locality "level" is a
# drill-down, not a switch).
MAX_SWITCHABLE_LEVEL = 200


def _grain_dims(dimensions, actual_values, struct) -> list:
    """One switcher per dimension that has more than one grain.

    Grain is a property of the dimension, so it is chosen once for the whole
    dashboard rather than per tile: four independent toggles for one
    underlying choice is both confusing and, on tiles that aggregate the dim
    away, a no-op. Members ship once per dataset for the same reason.
    """
    if not struct:
        return []
    out = []
    for dim in dimensions:
        col = _col(dim)
        choices = dstruct.level_choices(struct, col)
        if len(choices) < 2:
            continue
        eff = _effective(dim, actual_values)
        entries = []
        for choice in choices:
            members = _level_filter(dim, eff, struct, choice['level_id'])
            if not members or len(members) > MAX_SWITCHABLE_LEVEL:
                continue
            entries.append({**choice, 'members': members})
        if len(entries) < 2:
            continue
        out.append({
            'column': col,
            'label': (dim.get('dim_label') or col).strip(),
            'dim_type': dim.get('dim_type'),
            'default': struct[col].get('default_level'),
            'levels': [{k: v for k, v in e.items() if k != 'members'}
                       for e in entries],
            '_members': entries,
        })
    return out
