"""Category tree and corpus summary API endpoints."""
from fastapi import APIRouter, Query
from app import langs
from app.db import get_conn
from app.config import PARQUET_DIR
from app.services.headlines import compute_headlines

router = APIRouter()

RECENT_DAYS = 30            # landing "recently updated": the days before the corpus's newest update
RECENT_PER_SECTION = 3      # and how many each landing section lists
LATEST_UPDATES = 2          # home "latest updates" line: no age window


@router.get("/categories")
def get_categories(lang: str = Query("ro", pattern=langs.LANG_PATTERN)):
    """Return the full category tree with dataset counts per leaf node."""
    conn = get_conn()

    name_col = langs.sql_text(conn, "contexts", "context_name", lang)

    # Fetch all contexts
    contexts = conn.execute(f"""
        SELECT context_code, parent_code, level, {name_col} AS context_name
        FROM contexts
        ORDER BY level, context_code
    """).fetchall()

    # Count datasets per context_code
    counts = {}
    for code, cnt in conn.execute("""
        SELECT context_code, COUNT(*) as cnt
        FROM matrices
        WHERE context_code IS NOT NULL
        GROUP BY context_code
    """).fetchall():
        counts[str(code)] = cnt

    # Build tree
    nodes = {}
    for code, parent, level, name in contexts:
        code_s = str(code)
        nodes[code_s] = {
            'code': code_s,
            'name': _clean_context_name(name),
            'level': level,
            'parent': str(parent),
            'dataset_count': counts.get(code_s, 0),
            'children': [],
        }

    # Wire up children
    roots = []
    for code_s, node in nodes.items():
        parent = node.pop('parent')
        if parent in nodes:
            nodes[parent]['children'].append(node)
        else:
            roots.append(node)

    # Propagate dataset counts upward
    def _sum_counts(node):
        total = node['dataset_count']
        for child in node['children']:
            total += _sum_counts(child)
        node['total_datasets'] = total
        return total

    for root in roots:
        _sum_counts(root)

    return {'tree': roots}


@router.get("/categories/trends")
def get_category_trends():
    """Return trend direction aggregates per context code (all levels)."""
    conn = get_conn()
    rows = conn.execute("""
        SELECT a.ancestor_code AS context_code,
               COUNT(*) AS total,
               COUNT(*) FILTER (WHERE t.trend_direction = 'increasing') AS up,
               COUNT(*) FILTER (WHERE t.trend_direction = 'decreasing') AS down,
               COUNT(*) FILTER (WHERE t.trend_direction = 'flat') AS flat,
               COUNT(*) FILTER (WHERE t.trend_direction = 'volatile') AS volatile,
               ROUND(AVG(t.yoy_growth_latest), 2) AS avg_yoy
        FROM matrices m,
             UNNEST(m.ancestor_codes) AS a(ancestor_code)
        JOIN dataset_trends t ON m.matrix_code = t.matrix_code
        GROUP BY a.ancestor_code
    """).fetchall()

    trends = {}
    for code, total, up, down, flat, volatile, avg_yoy in rows:
        trends[str(code)] = {
            'total': total, 'up': up, 'down': down,
            'flat': flat, 'volatile': volatile,
            'avg_yoy': float(avg_yoy) if avg_yoy is not None else None,
        }
    return {'trends': trends}


@router.get("/corpus/summary")
def get_corpus_summary(lang: str = Query("ro", pattern=langs.LANG_PATTERN)):
    """Return corpus-level stats, headline indicators, and recently updated datasets."""
    conn = get_conn()

    # Corpus stats
    stats = conn.execute("""
        SELECT
            COUNT(*) AS datasets,
            SUM(row_count) AS observations,
            COUNT(DISTINCT context_code) AS categories,
            MIN(p.time_year_min) AS year_min,
            MAX(p.time_year_max) AS year_max,
            COUNT(*) FILTER (WHERE p.has_geo) AS geo_datasets
        FROM matrices m
        LEFT JOIN matrix_profiles p ON m.matrix_code = p.matrix_code
        WHERE m.is_canonical = TRUE
    """).fetchone()

    corpus = {
        'datasets': stats[0],
        'observations': stats[1],
        'categories': stats[2],
        'time_span': {'min': stats[3], 'max': stats[4]},
        'geo_datasets': stats[5],
    }

    # Headline indicators from parquet files
    headlines = compute_headlines(conn, PARQUET_DIR, lang)

    # Recently updated datasets: updated in the RECENT_DAYS before the newest update of
    # the corpus, at most RECENT_PER_SECTION per second-level category (A.1, B.18, ...).
    # Every landing section is a union of such categories, so its own top 3 is always here.
    # The window ends at the corpus's newest update, not today: the answer depends only on
    # the generation. The static build records it once; with today's date the API drifted
    # from that record (a release run that crossed midnight failed its parity check).
    name_col = langs.sql_text(conn, "matrices", "matrix_name", lang, "m")
    def_col = langs.sql_text(conn, "matrices", "definitie", lang, "m")
    recent_rows = conn.execute(f"""
        SELECT m.matrix_code, {name_col} AS matrix_name,
               m.ultima_actualizare,
               t.trend_direction, t.yoy_growth_latest,
               p.time_year_min, p.time_year_max,
               {def_col} AS definitie, m.context_code
        FROM matrices m
        LEFT JOIN dataset_trends t ON m.matrix_code = t.matrix_code
        LEFT JOIN matrix_profiles p ON m.matrix_code = p.matrix_code
        LEFT JOIN contexts c ON c.context_code = m.context_code
        WHERE m.is_canonical = TRUE
          AND TRY_CAST(m.ultima_actualizare AS DATE) >= (
              SELECT max(TRY_CAST(ultima_actualizare AS DATE)) FROM matrices WHERE is_canonical = TRUE
          ) - INTERVAL {RECENT_DAYS} DAY
        QUALIFY row_number() OVER (
            PARTITION BY CASE WHEN c.level >= 2 THEN c.parent_code ELSE m.context_code END
            ORDER BY TRY_CAST(m.ultima_actualizare AS DATE) DESC, m.matrix_code) <= {RECENT_PER_SECTION}
        ORDER BY TRY_CAST(m.ultima_actualizare AS DATE) DESC, m.matrix_code
    """).fetchall()

    recently_updated = []
    for r in recent_rows:
        time_range = f"{r[5]}-{r[6]}" if r[5] and r[6] else None
        definitie = r[7] or ''
        words = definitie.split()
        excerpt = ' '.join(words[:15]) + ('…' if len(words) > 15 else '')
        recently_updated.append({
            'matrix_code': r[0],
            'matrix_name': r[1],
            'ultima_actualizare': str(r[2]) if r[2] else None,
            'trend_direction': r[3],
            'yoy_growth_latest': float(r[4]) if r[4] is not None else None,
            'time_range': time_range,
            'excerpt': excerpt,
            # Lets the landing list an update under its theme or category.
            'context_code': r[8],
        })

    # The home's "latest updates" line: the newest updates whatever their age, so
    # the line is never empty between INS refreshes. A split dataset counts once:
    # its parent when that is canonical, otherwise its first canonical child.
    latest_updates = [
        {'matrix_code': r[0], 'matrix_name': r[1], 'ultima_actualizare': str(r[2])}
        for r in conn.execute(f"""
            SELECT m.matrix_code, {name_col} AS matrix_name, m.ultima_actualizare
            FROM matrices m
            WHERE m.is_canonical = TRUE AND TRY_CAST(m.ultima_actualizare AS DATE) IS NOT NULL
            QUALIFY row_number() OVER (
                PARTITION BY COALESCE(m.parent_matrix_code, m.matrix_code)
                ORDER BY m.parent_matrix_code IS NOT NULL, m.matrix_code) = 1
            ORDER BY TRY_CAST(m.ultima_actualizare AS DATE) DESC, m.matrix_code
            LIMIT {LATEST_UPDATES}
        """).fetchall()]

    return {
        'corpus': corpus,
        'headlines': headlines,
        'recently_updated': recently_updated,
        'latest_updates': latest_updates,
    }


@router.get("/categories/{code}/summary")
def get_category_summary(code: str, lang: str = Query("ro", pattern=langs.LANG_PATTERN)):
    """Return summary stats for a specific category (context code)."""
    conn = get_conn()

    stats = conn.execute("""
        SELECT
            COUNT(*) AS datasets,
            SUM(m.row_count) AS observations,
            MIN(p.time_year_min) AS year_min,
            MAX(p.time_year_max) AS year_max,
            COUNT(*) FILTER (WHERE t.trend_direction = 'increasing') AS up,
            COUNT(*) FILTER (WHERE t.trend_direction = 'decreasing') AS down,
            COUNT(*) FILTER (WHERE t.trend_direction = 'flat') AS flat,
            COUNT(*) FILTER (WHERE t.trend_direction = 'volatile') AS volatile
        FROM matrices m
        LEFT JOIN matrix_profiles p ON m.matrix_code = p.matrix_code
        LEFT JOIN dataset_trends t ON m.matrix_code = t.matrix_code
        WHERE m.is_canonical = TRUE AND ? = ANY(m.ancestor_codes)
    """, [code]).fetchone()

    return {
        'code': code,
        'datasets': stats[0],
        'observations': stats[1],
        'time_span': {'min': stats[2], 'max': stats[3]} if stats[2] else None,
        'trends': {
            'up': stats[4], 'down': stats[5],
            'flat': stats[6], 'volatile': stats[7],
        },
    }


@router.get("/dimensions")
def list_dimensions(limit: int = Query(100, le=500)):
    """Return dimension labels ranked by number of datasets that have them."""
    conn = get_conn()
    rows = conn.execute("""
        SELECT dim_label,
               COUNT(DISTINCT matrix_code) AS dataset_count,
               SUM(option_count)           AS total_options
        FROM dimensions
        GROUP BY dim_label
        ORDER BY dataset_count DESC, dim_label ASC
        LIMIT ?
    """, [limit]).fetchall()
    return [
        {'label': r[0], 'dataset_count': r[1], 'total_options': r[2] or 0}
        for r in rows
    ]


def _clean_context_name(name: str) -> str:
    """Remove leading numbering/prefixes like 'A. ', '1. ' from context names."""
    if not name:
        return name
    # Keep the full name for now — the frontend can format it
    return name.strip()
