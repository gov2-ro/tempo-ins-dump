"""Dataset listing and search service.

Reusable across the FastAPI route (`app/routers/datasets.py`), the
`tempo-dev` MCP server, and the LLM agent (Step 2 of the LLM tooling plan).
The route handler is a thin wrapper around `search_datasets()`.

Search strategy:
  1. Try DuckDB FTS sidecar (`data/corpus/search.duckdb`) for bilingual
     full-text search across names, tags, definitions, and categories.
  2. Fallback to LIKE-based search if sidecar is missing or FTS returns nothing.
"""
import logging
import os
import threading

from app import langs
from app.db import get_conn
from app.config import DEFAULT_PAGE_SIZE, CORPUS_DIR, DEBUG

log = logging.getLogger(__name__)

SEARCH_DB_PATH = CORPUS_DIR / "search.duckdb"

# Totals semantics: when FTS is used, `total` counts every canonical dataset
# that matches the query (any term, BM25 score not NULL) AND all filters. There
# is no ranked cutoff. Pagination (limit/offset) is applied after ranking.
TOTAL_BASIS = "all_matches"

# One read-only base connection; every search uses its own cursor() so threads
# never share a statement/result state.
_search_conn = None
_search_lock = threading.Lock()
_status = {"mode": "unknown", "reason": None}


def _set_status(mode: str, reason: str | None):
    """Record FTS availability. Production fallback is logged once per change."""
    changed = _status["mode"] != mode or _status["reason"] != reason
    _status["mode"], _status["reason"] = mode, reason
    if mode == "fallback" and changed:
        if DEBUG:
            log.warning("FTS unavailable (dev fallback to name matching): %s", reason)
        else:
            log.error("FTS UNAVAILABLE IN PRODUCTION, falling back to name "
                      "matching: %s", reason)


def search_status() -> dict:
    """Observable FTS state: {'mode': 'fts'|'fallback'|'unknown', 'reason', 'production'}.

    Probes the sidecar if no search has run yet.
    """
    if _status["mode"] == "unknown":
        _get_search_conn()
    return {**_status, "production": not DEBUG, "path": str(SEARCH_DB_PATH),
            "total_basis": TOTAL_BASIS}


def _reset_for_tests():
    global _search_conn
    with _search_lock:
        if _search_conn is not None:
            try:
                _search_conn.close()
            except Exception:
                pass
        _search_conn = None
        _status.update(mode="unknown", reason=None)


def _get_search_conn():
    """Lazy singleton for the base FTS sidecar connection (use .cursor())."""
    global _search_conn
    if _search_conn is not None:
        return _search_conn
    with _search_lock:
        if _search_conn is not None:
            return _search_conn
        if not SEARCH_DB_PATH.exists():
            _set_status("fallback", f"{SEARCH_DB_PATH} missing")
            return None
        try:
            import duckdb
            from app.db import duckdb_config
            conn = duckdb.connect(str(SEARCH_DB_PATH), read_only=True,
                                   config=duckdb_config(memory_limit=os.environ.get("TEMPO_SEARCH_MEMORY", "192MB"),
                                                        threads=2))
            conn.execute("LOAD fts;")
            _search_conn = conn
            _set_status("fts", None)
            return conn
        except Exception as e:
            _set_status("fallback", f"open/LOAD fts failed: {e}")
            return None


def _fts_search(query: str, max_results: int | None = None) -> list[str] | None:
    """Return relevance-ranked matrix_codes from the FTS sidecar, or None if unavailable.

    All matches are returned unless `max_results` is given. BM25 scores are
    higher for more relevant docs, so we sort DESC; the secondary sort on
    matrix_code breaks ties deterministically. Scores are compared rounded to
    1e-8: equal documents (split siblings) otherwise differ in the last bit by
    summation order, and the static site (engine/search.js) must rank the same.
    """
    base = _get_search_conn()
    if base is None:
        return None
    sconn = base.cursor()  # per-request cursor
    try:
        sql = """
            SELECT matrix_code, score FROM (
                SELECT sd.matrix_code,
                       fts_main_search_docs.match_bm25(sd.matrix_code, ?) AS score
                FROM search_docs sd)
            WHERE score IS NOT NULL
            ORDER BY round(score, 8) DESC, matrix_code ASC
        """
        params: list = [query]
        if max_results is not None:
            sql += " LIMIT ?"
            params.append(max_results)
        return [r[0] for r in sconn.execute(sql, params).fetchall()]
    except Exception as e:
        _set_status("fallback", f"FTS query failed: {e}")
        return None
    finally:
        try:
            sconn.close()
        except Exception:
            pass


def search_datasets(
    q: str | None = None,
    *,
    context: str | None = None,
    ancestor: str | None = None,
    archetype: str | None = None,
    has_geo: bool | None = None,
    granularity: str | None = None,
    has_gender: bool | None = None,
    has_age: bool | None = None,
    has_residence: bool | None = None,
    dim: str | None = None,
    lang: str = "ro",
    sort: str = "updated",
    limit: int = DEFAULT_PAGE_SIZE,
    offset: int = 0,
    conn=None,
) -> dict:
    """Search the canonical dataset catalog with optional filters.

    Args:
        q:         Free-text match against matrix_name (lang-aware) and matrix_code
        context:   Exact context_code match
        ancestor:  Match a code anywhere in m.ancestor_codes
        archetype: matrix_profiles.archetype filter
        has_geo:   matrix_profiles.has_geo filter
        lang:      'ro' or 'en' — affects display_name + search column
        sort:      'updated' | 'name' | 'rows'
        limit:     Page size
        offset:    Page offset
        conn:      Optional DuckDB cursor; defaults to `get_conn()`

    Returns:
        {'total': int, 'datasets': [...], 'total_basis': 'all_matches',
         'search_mode': 'fts'|'name_like'|None}. `total` is the full match count
         (query + filters), not a ranked-candidate cutoff.
    """
    if conn is None:
        conn = get_conn()

    where = ["m.is_canonical = TRUE"]
    params: list = []

    name_col = langs.sql_text(conn, "matrices", "matrix_name", lang, "m") if lang == "hu" else ("m.matrix_name_en" if lang == "en" else "m.matrix_name")

    # FTS-first search: try sidecar, fallback to LIKE
    _used_fts = False
    fts_codes: list[str] = []
    order_params: list = []
    if q:
        fts_codes = _fts_search(q) or []
        if fts_codes:
            _used_fts = True
            where.append("list_contains(?, m.matrix_code)")
            params.append(fts_codes)
        else:
            # Fallback: LIKE on name + code
            where.append(f"(LOWER({name_col}) LIKE LOWER(?) OR LOWER(m.matrix_code) LIKE LOWER(?))")
            params.extend([f"%{q}%", f"%{q}%"])

    if context:
        where.append("m.context_code = ?")
        params.append(context)

    if ancestor:
        where.append("? = ANY(m.ancestor_codes)")
        params.append(ancestor)

    if archetype:
        where.append("p.archetype = ?")
        params.append(archetype)

    if has_geo is not None:
        where.append(f"p.has_geo = {has_geo}")

    if granularity:
        where.append("p.time_granularity = ?")
        params.append(granularity)

    if has_gender is not None:
        where.append(f"p.has_gender = {has_gender}")

    if has_age is not None:
        where.append(f"p.has_age = {has_age}")

    if has_residence is not None:
        where.append(f"p.has_residence = {has_residence}")

    if dim:
        where.append("m.matrix_code IN (SELECT matrix_code FROM dimensions WHERE dim_label = ?)")
        params.append(dim)

    # Secondary sort on matrix_code ensures deterministic ordering when the
    # primary sort key ties (many rows share the same ultima_actualizare,
    # especially NULL). Without this, identical queries produce different
    # result orders across runs, breaking regression evals downstream.
    sort_map = {
        'updated': 'm.ultima_actualizare DESC NULLS LAST, m.matrix_code ASC',
        'name':    'm.matrix_name, m.matrix_code ASC',
        'rows':    'm.row_count DESC NULLS LAST, m.matrix_code ASC',
        'dims':    'm.mat_max_dim DESC NULLS LAST, m.matrix_code ASC',
        'options': 'opt_totals.total_options DESC NULLS LAST, m.matrix_code ASC',
    }
    order_by = sort_map.get(sort, sort_map['updated'])

    # When FTS is active and no explicit sort requested, preserve BM25 relevance
    # order. The fts_codes list is already ranked by score DESC; list_position()
    # maps each code to its 1-based rank so the SQL ORDER BY mirrors it exactly.
    if _used_fts and sort == 'updated':
        order_by = "list_position(?, m.matrix_code) ASC, m.matrix_code ASC"
        order_params = [fts_codes]

    where_sql = " AND ".join(where)

    count_sql = f"""
        SELECT COUNT(DISTINCT m.matrix_code)
        FROM matrices m
        LEFT JOIN matrix_profiles p ON m.matrix_code = p.matrix_code
        WHERE {where_sql}
    """
    total = conn.execute(count_sql, params).fetchone()[0]

    display_name = langs.sql_text(conn, "matrices", "matrix_name", lang, "m")
    data_sql = f"""
        SELECT
            m.matrix_code,
            {display_name} as display_name,
            m.context_code,
            m.ultima_actualizare,
            m.row_count,
            m.mat_max_dim as dim_count,
            p.archetype,
            p.has_time,
            p.has_geo,
            p.time_year_min,
            p.time_year_max,
            p.primary_unit_type,
            p.time_granularity,
            m.is_split,
            m.parent_matrix_code,
            COUNT(ds.sub_matrix_code) as split_count,
            opt_totals.total_options
        FROM matrices m
        LEFT JOIN matrix_profiles p ON m.matrix_code = p.matrix_code
        LEFT JOIN dataset_splits ds ON ds.parent_matrix_code = m.matrix_code
        LEFT JOIN (
            SELECT matrix_code, SUM(option_count) AS total_options
            FROM dimensions GROUP BY matrix_code
        ) opt_totals ON m.matrix_code = opt_totals.matrix_code
        WHERE {where_sql}
        GROUP BY m.matrix_code, m.matrix_name, m.matrix_name_en, {display_name}, m.context_code,
                 m.ultima_actualizare, m.row_count, m.mat_max_dim, p.archetype,
                 p.has_time, p.has_geo, p.time_year_min, p.time_year_max,
                 p.primary_unit_type, p.time_granularity, m.is_split, m.parent_matrix_code,
                 opt_totals.total_options
        ORDER BY {order_by}
        LIMIT ? OFFSET ?
    """
    rows = conn.execute(data_sql, params + order_params + [limit, offset]).fetchall()

    datasets = []
    for r in rows:
        time_range = None
        if r[9] and r[10]:
            time_range = f"{r[9]}-{r[10]}"
        datasets.append({
            'matrix_code': r[0],
            'matrix_name': r[1],
            'context_code': r[2],
            'ultima_actualizare': str(r[3]) if r[3] else None,
            'row_count': r[4],
            'dim_count': r[5],
            'archetype': r[6],
            'has_time': r[7],
            'has_geo': r[8],
            'time_range': time_range,
            'primary_unit_type': r[11],
            'time_granularity': r[12],
            'is_split': bool(r[13]),
            'parent_matrix_code': r[14],
            'split_count': r[15] or 0,
            'option_count': r[16] or 0,
        })

    return {'total': total, 'datasets': datasets,
            'total_basis': TOTAL_BASIS,
            'search_mode': ('fts' if _used_fts else 'name_like') if q else None}


# ------------------------------------------------------------------ related

# Tokenized tag soup contains structural/geo words that make useless search
# chips — filter them out, keep topic words.
_TAG_STOPLIST = {
    'date', 'data', 'anul', 'anii', 'grupe', 'grupa', 'groups', 'group',
    'regiuni', 'regions', 'regiunea', 'judete', 'judetul', 'counties',
    'county', 'localitati', 'macroregiuni', 'macroregions', 'dezvoltare',
    'development', 'total', 'nivel', 'level', 'numar', 'number', 'pentru',
    'dupa', 'statistica', 'statistici', 'statistics', 'comparabile',
    'comparable', 'rezidenta', 'residence', 'medii', 'tempo', 'sfarsitul',
    'categorii', 'categories', 'forme', 'tipuri', 'types', 'existente',
    'baza', 'cifrei', 'nivelul', 'sectiunii', 'anului', 'cursul', 'rata',
    'indicii', 'indicele',
}


def get_related(matrix_code: str, lang: str = 'ro', limit: int = 5,
                conn=None) -> dict:
    """Related datasets + tag chips for one dataset.

    `dataset_relationships` is symmetric-ish (rows in both directions) and
    was computed before dataset splits — split children fall back to their
    parent's rows, with sibling splits prepended as the strongest links.
    Tags likewise live under the parent code.
    """
    import json as _json
    if conn is None:
        conn = get_conn()

    row = conn.execute(
        "SELECT parent_matrix_code FROM dataset_splits WHERE sub_matrix_code = ?",
        [matrix_code]).fetchone()
    parent_code = row[0] if row else None

    related: list[dict] = []
    seen = {matrix_code}
    if parent_code:
        seen.add(parent_code)
        for code, label, name in conn.execute("""
            SELECT sub_matrix_code, suffix_label, display_name
            FROM dataset_splits
            WHERE parent_matrix_code = ? AND sub_matrix_code != ?
            ORDER BY sub_matrix_code
        """, [parent_code, matrix_code]).fetchall():
            seen.add(code)
            related.append({
                'matrix_code': code,
                'name': name or code,
                'similarity': 1.0,
                'relationship_type': 'sibling',
                'shared_dims': [],
                'time_range': None,
                'archetype': None,
                'can_compare': True,
            })

    lookup = parent_code or matrix_code
    name_col = langs.sql_text(conn, "matrices", "matrix_name", lang, "m")
    rows = conn.execute(f"""
        WITH rel AS (
            SELECT matrix_b AS other, similarity_score, relationship_type,
                   shared_dim_types
            FROM dataset_relationships WHERE matrix_a = ?
            UNION ALL
            SELECT matrix_a, similarity_score, relationship_type,
                   shared_dim_types
            FROM dataset_relationships WHERE matrix_b = ?
        ), best AS (
            SELECT other,
                   MAX(similarity_score) AS sim,
                   arg_max(relationship_type, similarity_score) AS rtype,
                   arg_max(shared_dim_types, similarity_score) AS sdims
            FROM rel GROUP BY other
        )
        SELECT b.other, {name_col}, b.sim, b.rtype, b.sdims,
               p.time_year_min, p.time_year_max, p.archetype
        FROM best b
        JOIN matrices m ON m.matrix_code = b.other
        LEFT JOIN matrix_profiles p ON p.matrix_code = b.other
        ORDER BY b.sim DESC, b.other
        LIMIT ?
    """, [lookup, lookup, limit + len(seen)]).fetchall()

    for code, name, sim, rtype, sdims, ymin, ymax, archetype in rows:
        if code in seen or len(related) >= limit:
            continue
        seen.add(code)
        try:
            shared = _json.loads(sdims) if sdims else []
        except (ValueError, TypeError):
            shared = []
        related.append({
            'matrix_code': code,
            'name': name,
            'similarity': round(sim, 2) if sim is not None else None,
            'relationship_type': rtype,
            'shared_dims': shared,
            'time_range': f"{ymin}–{ymax}" if ymin and ymax else None,
            'archetype': archetype,
            'can_compare': 'time' in shared,
        })

    # Romanian tags are complete; English is partial — only en falls back.
    tag_col = "COALESCE(tag_en, tag_ro)" if lang == 'en' else "tag_ro"   # hu: Romanian tags
    tag_rows = conn.execute(f"""
        SELECT {tag_col} AS tag, MAX(weight) AS w
        FROM dataset_tags
        WHERE matrix_code = ? AND source IN ('context', 'matrix_name')
          AND {tag_col} IS NOT NULL AND length({tag_col}) >= 4
        GROUP BY tag ORDER BY w DESC, tag
        LIMIT 30
    """, [lookup]).fetchall()
    cleaned = []
    for t, _w in tag_rows:
        t = t.strip(' ;,.-')
        if len(t) >= 4 and t.lower() not in _TAG_STOPLIST \
                and not t[0].isdigit() and t not in cleaned:
            cleaned.append(t)
    # Drop tokens subsumed by a longer kept phrase ("munca" ⊂ "forta de munca")
    tags = [t for t in cleaned
            if not any(o != t and t.lower() in o.lower() for o in cleaned)][:8]

    names = {matrix_code: None}
    codes = [r['matrix_code'] for r in related[:limit]] + [matrix_code]
    for code, name in conn.execute(
            "SELECT matrix_code, matrix_name FROM matrices WHERE list_contains(?, matrix_code)",
            [codes]).fetchall():
        names[code] = name
    for r in related[:limit]:
        r['relation'] = relation_between(matrix_code, names.get(matrix_code), r['matrix_code'],
                                         names.get(r['matrix_code']), r['relationship_type'])

    return {'matrix_code': matrix_code, 'related': related[:limit],
            'tags': tags}


# How two related datasets differ, in words (PA-02a, audit A11). A shared set of
# dimensions ("100%") says nothing about whether two population counts measure
# the same thing; these name the difference that matters before comparing.
_REL_CUES = [
    # (pattern in one name, pattern in the other, relation id)
    (r'domiciliu', r'rezident', 'different_population_definition'),
    (r'\b1 ianuarie\b', r'\b1 iulie\b', 'same_concept_different_date'),
    (r'\bbrut\b', r'\bnet\b', 'gross_vs_net'),
    (r'\bbim\b', r'somaj', 'survey_vs_registered'),
    (r'\blunar', r'\banual', 'different_frequency'),
]
RELATION_LABELS = {
    'alternate_breakdown': ('alt nivel sau altă defalcare', 'other level or breakdown'),
    'different_population_definition': ('altă definiție a populației', 'different population definition'),
    'same_concept_different_date': ('același indicator, altă dată de referință', 'same concept, different reference date'),
    'gross_vs_net': ('brut față de net', 'gross vs net'),
    'survey_vs_registered': ('anchetă (BIM) față de înregistrat', 'survey (ILO) vs registered'),
    'different_frequency': ('altă frecvență', 'different frequency'),
    'same_theme': ('aceeași temă', 'same theme'),
}


def relation_between(code_a, name_a, code_b, name_b, rtype=None) -> dict:
    """{id, ro, en}: the difference a user must know before comparing."""
    import re as _re
    import unicodedata as _ud
    fold = lambda t: ''.join(c for c in _ud.normalize('NFKD', t or '')
                             if not _ud.combining(c)).lower()
    a, b = fold(name_a), fold(name_b)
    rid = None
    if rtype == 'sibling':
        rid = 'alternate_breakdown'
    else:
        for pa, pb, r in _REL_CUES:
            if (_re.search(pa, a) and _re.search(pb, b) and not _re.search(pa, b)) or \
               (_re.search(pa, b) and _re.search(pb, a) and not _re.search(pa, a)):
                rid = r
                break
    rid = rid or 'same_theme'
    ro, en = RELATION_LABELS[rid]
    return {'id': rid, 'ro': ro, 'en': en}
