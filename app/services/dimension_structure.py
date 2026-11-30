"""Access layer for the `dimension_structure` table (13-dimension-structure.py).

What a dimension's options *mean*, as opposed to how many there are:

  levels           mutually-exclusive option sets that tile the domain.
                   POP107D's AGE has two — 85 single years and 17 five-year
                   bands — so summing the whole dim double-counts everybody.
  aggregate_value  the roll-up option, but only when its value was verified
                   against the level sum. "Total fructe" is an indicator name,
                   not a total, and does not survive that check.
  nests_in         REF_AREA_2 (3,179 localities) sits inside REF_AREA (41
                   counties), so it is a drill-down, not a filter dropdown.
  additive         whether options can be SUMmed, decided per dataset rather
                   than guessed from the unit type.
  source_mismatch  INS's own options of this dimension do not add up to INS's
                   Total (kpi_dimension_checks, scripts/check-kpi-totals.py dims):
                   it must not be collapsed by summing, whatever the profiler says.

Every accessor returns None/empty when the profiler has no verified answer, so
callers fall back to their existing behaviour and an unprofiled dataset renders
exactly as it does today.
"""
import json
import logging
from pathlib import Path

log = logging.getLogger(__name__)

_cache: dict = {}
CACHE_MAX = 512

_TABLE_OK: bool | None = None


def _table_exists(conn) -> bool:
    """Cached probe — the table is absent until the profiler has been run."""
    global _TABLE_OK
    if _TABLE_OK is None:
        try:
            _TABLE_OK = bool(conn.execute(
                "SELECT 1 FROM information_schema.tables "
                "WHERE table_name = 'dimension_structure'").fetchone())
        except Exception:
            _TABLE_OK = False
    return _TABLE_OK


CURATED_TOTALS_FILE = Path(__file__).resolve().parent.parent / 'data' / 'curated_totals.json'
_curated: dict | None = None


def curated_totals() -> dict:
    """{(code, column): option} from app/data/curated_totals.json, read once.
    Hand-checked totals the label rule (TOTAL_RE) cannot recognise."""
    global _curated
    if _curated is None:
        try:
            doc = json.loads(CURATED_TOTALS_FILE.read_text(encoding='utf-8'))
            _curated = {(e['code'], e['column']): e['option'] for e in doc.get('totals', [])}
        except (OSError, ValueError, KeyError) as e:
            log.warning("curated_totals read failed: %s", e)
            _curated = {}
    return _curated


_additive: dict | None = None


def additive_sums() -> dict:
    """{(code, column): reason} from the `additive` list of app/data/curated_totals.json, read once.
    KS-1: hand-checked sums over a dimension that INS publishes no total for. An entry
    without a code, a column or a reason is ignored."""
    global _additive
    if _additive is None:
        try:
            doc = json.loads(CURATED_TOTALS_FILE.read_text(encoding='utf-8'))
            _additive = {(e['code'], e['column']): e['reason'] for e in doc.get('additive', [])
                         if e.get('code') and e.get('column') and e.get('reason')}
        except (OSError, ValueError, KeyError) as e:
            log.warning("additive sums read failed: %s", e)
            _additive = {}
    return _additive


def additive_columns(matrix_code: str) -> list:
    return sorted(c for (code, c) in additive_sums() if code == matrix_code)


SOURCE_TOTAL_KEY = '__source_total__'   # same literal as aggregation_policy.SOURCE_TOTAL_KEY


def load(conn, matrix_code: str) -> dict:
    """{dim_column: structure} for one dataset. Empty dict when unprofiled."""
    hit = _cache.get(matrix_code)
    if hit is not None:
        return hit

    out: dict = {}
    if _table_exists(conn):
        try:
            rows = conn.execute("""
                SELECT dim_column, levels, default_level, n_levels,
                       aggregate_value, aggregate_verified, additive, nests_in,
                       discrimination, dominance, confidence, source
                FROM dimension_structure WHERE matrix_code = ?
            """, [matrix_code]).fetchall()
        except Exception as e:            # table dropped mid-flight, bad JSON…
            log.warning("dimension_structure read failed for %s: %s", matrix_code, e)
            rows = []
        for (col, levels_json, default_level, n_levels, agg, agg_ok, additive,
             nests_in, disc, dom, confidence, source) in rows:
            try:
                levels = json.loads(levels_json) if levels_json else []
            except (TypeError, json.JSONDecodeError):
                levels = []
            out[col] = {
                'levels': levels,
                'default_level': default_level,
                'n_levels': n_levels or 0,
                'aggregate_value': agg if agg_ok else None,
                'additive': additive,
                'nests_in': nests_in,
                'discrimination': disc,
                'dominance': dom,
                'confidence': confidence,
                'source': source,
            }

    for (code, col), option in curated_totals().items():
        if code != matrix_code:
            continue
        ent = out.setdefault(col, {'levels': [], 'default_level': None, 'n_levels': 0,
                                   'aggregate_value': None, 'additive': None, 'nests_in': None,
                                   'discrimination': None, 'dominance': None,
                                   'confidence': None, 'source': None})
        ent['aggregate_value'] = option
        ent['additive'] = False
        ent['source'] = 'curated'

    for col, info in _source_mismatches(conn, matrix_code).items():
        out.setdefault(col, {'levels': [], 'default_level': None, 'n_levels': 0,
                             'aggregate_value': None, 'additive': None, 'nests_in': None,
                             'discrimination': None, 'dominance': None, 'confidence': None,
                             'source': None})['source_mismatch'] = info

    chk = _source_total(conn, matrix_code)
    if chk:
        out[SOURCE_TOTAL_KEY] = chk      # read by aggregation_policy._source_total_mismatch

    if len(_cache) > CACHE_MAX:
        _cache.clear()
    _cache[matrix_code] = out
    return out


def _source_mismatches(conn, matrix_code: str) -> dict:
    """{dim_column: {period, parts_sum, total}} where INS's parts miss INS's total."""
    try:
        rows = conn.execute(
            "SELECT dim_column, period, parts_sum, total FROM kpi_dimension_checks "
            "WHERE matrix_code = ? AND status = 'mismatch'", [matrix_code]).fetchall()
    except Exception:                    # older generations have no such table
        return {}
    return {c: {'period': p, 'parts_sum': s, 'total': tot} for c, p, s, tot in rows}


def _source_total(conn, matrix_code: str) -> dict | None:
    """The dataset's kpi_total_checks row, plus `dims_match`: the columns whose
    INS parts add up to the INS total (kpi_dimension_checks status 'match')."""
    try:
        row = conn.execute(
            "SELECT status, period, ours, ins, rel FROM kpi_total_checks "
            "WHERE matrix_code = ?", [matrix_code]).fetchone()
    except Exception:                    # older generations have no such table
        return None
    if not row:
        return None
    status, period, ours, ins, rel = row
    try:
        dims_match = sorted(r[0] for r in conn.execute(
            "SELECT dim_column FROM kpi_dimension_checks "
            "WHERE matrix_code = ? AND status = 'match'", [matrix_code]).fetchall())
    except Exception:
        dims_match = []
    return {'status': status, 'period': period, 'ours': ours, 'ins': ins,
            'rel': rel, 'dims_match': dims_match}


def source_mismatch(struct: dict, col: str) -> dict | None:
    return ((struct or {}).get(col) or {}).get('source_mismatch')


def _verified_levels(struct: dict, col: str) -> list:
    """Levels only when the data confirmed them — a 'proposed' partition must
    never change what a chart shows."""
    s = (struct or {}).get(col)
    if not s or s.get('confidence') != 'verified':
        return []
    return [l for l in s.get('levels', []) if l.get('verified')]


def is_multi_level(struct: dict, col: str) -> bool:
    return len(_verified_levels(struct, col)) >= 2


def level_members(struct: dict, col: str, level_id: str | None = None) -> list | None:
    """Data values of one level — the default level unless another is named.

    A single verified level is still a restriction worth applying: ART101C's
    category dim has one honest partition (5 top-level types) plus three
    options that drill into just one of them, and summing all eight
    overcounts by 22%.

    None means "no verified partition": the caller should leave the dimension
    alone rather than inventing a restriction.
    """
    levels = _verified_levels(struct, col)
    if not levels:
        return None
    wanted = level_id or (struct[col].get('default_level'))
    lvl = next((l for l in levels if l.get('level_id') == wanted), None)
    if lvl is None:
        lvl = min(levels, key=lambda l: len(l.get('members') or []))
    members = [str(m) for m in (lvl.get('members') or [])]
    return members or None


def level_choices(struct: dict, col: str) -> list:
    """Level switcher options: [{level_id, name, n}], coarsest first.
    Empty when the dimension has nothing to switch between."""
    levels = _verified_levels(struct, col)
    if len(levels) < 2:
        return []
    ordered = sorted(levels, key=lambda l: len(l.get('members') or []))
    return [{'level_id': l['level_id'], 'name': l.get('name') or l['level_id'],
             'n': len(l.get('members') or [])} for l in ordered]


def aggregate_value(struct: dict, col: str) -> str | None:
    """The verified roll-up option's data value, or None."""
    s = (struct or {}).get(col)
    return s.get('aggregate_value') if s else None


def additive(struct: dict, col: str) -> bool | None:
    """True/False when verified, None when undecidable (caller keeps its
    unit-type heuristic)."""
    s = (struct or {}).get(col)
    return s.get('additive') if s else None


def nests_in(struct: dict, col: str) -> str | None:
    s = (struct or {}).get(col)
    return s.get('nests_in') if s else None


def discrimination(struct: dict, col: str) -> float | None:
    """Coefficient of variation across the default level's options.

    Near zero means splitting by this dimension draws lines on top of each
    other — POP107D's SEX sits at 0.02.
    """
    s = (struct or {}).get(col)
    return s.get('discrimination') if s else None
