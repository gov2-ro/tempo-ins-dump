"""One validated data query for every consumer (PA-01a).

REST `/api/datasets/{code}/data`, the Ask `query_dataset_data` tool and the dev
MCP `tempo_query` all call `run_query`, so the same request gets the same
validation, aggregation decision, effective filters and values everywhere.
Adapters only translate transport: HTTP status codes, tool error objects.

Callers must not choose SUM/AVG, drop a filter, broaden an empty selection or
override a refusal; those decisions live here and in aggregation_policy.
"""
import logging
import re

from app.config import MAX_DATA_ROWS, LARGE_DATASET_THRESHOLD, PARQUET_DIR
from app.services.query_builder import (
    build_data_query_params, resolve_parquet_schema, adapt_to_parquet,
    quote_ident, to_sdmx_name)
from app.services import generation, grain_guard
from app.services.request_validation import (
    MISSING, InvalidRequest, validate_filters, validate_group_by)

log = logging.getLogger(__name__)

# Version of the result shape below. Bump when a field changes meaning; adding a
# field does not. PA-02/03 lock the serialized schema against this.
CONTRACT = "tempo-query/1"


class QueryError(Exception):
    """A request the shared query refuses to run. `status` follows HTTP
    (400 invalid, 404 not found, 500 failed); adapters map it to transport."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


class TooManyGroups(QueryError):
    """A grouped request whose result would not fit the query memory budget.

    DuckDB does not spill a hash aggregate over millions of groups at the 512 MB
    machine's budget; it fails. `groups` is the estimate, `widest` the unfiltered
    grouped columns (SDMX names), the one with the most distinct values first.
    """

    def __init__(self, groups: int, limit: int, widest: list):
        super().__init__(413, f"Too many groups: about {groups:,} (at most {limit:,} per query). "
                              f"Filter a grouped column or group by fewer columns.")
        self.groups, self.limit, self.widest = groups, limit, widest


# Legacy period labels that sort chronologically as plain strings. Annual
# labels do ("Anul 1990" < "Anul 2024"); month names do not ("Aprilie" sorts
# before "Ianuarie"), so those datasets keep the old unordered behaviour
# rather than being given a confident but wrong idea of "newest".
_ANNUAL_LABEL_RE = re.compile(r"^\s*Anul\s+\d{4}\s*$")


def _resolve_time_column(conn, dimensions, schema, matrix_code: str) -> str | None:
    """The parquet column holding time, or None if there isn't a usable one.

    SDMX parquets name it TIME_PERIOD. The legacy ones carry a *_nom_id whose
    SDMX counterpart is TIME_PERIOD, and store label strings rather than
    dates — usable only while those labels sort chronologically.
    """
    cols = {d['dim_column_name'] for d in dimensions}
    if 'TIME_PERIOD' in cols:
        return 'TIME_PERIOD'
    legacy = next((c for c in cols
                   if schema['to_sdmx'].get(c) == 'TIME_PERIOD'), None)
    if not legacy:
        return None
    path = PARQUET_DIR / f"{matrix_code}.parquet"
    try:
        vals = [r[0] for r in conn.execute(
            f'SELECT DISTINCT {quote_ident(legacy)} FROM read_parquet(?) LIMIT 500',
            [str(path)]
        ).fetchall()]
    except Exception:
        return None
    if vals and all(_ANNUAL_LABEL_RE.match(str(v or '')) for v in vals):
        return legacy
    return None


def _unrecorded_group_cols(dimensions, group_by_cols, filter_dict, time_dim) -> list[str]:
    """Grouped, unfiltered columns whose `option_count` is not recorded (0 or 1).

    Split children's locality columns (REF_AREA_2) store 0, so the metadata
    bound would count 3,000 localities as one. Their cardinality must come from
    the data. The static engine applies the same rule (engine/query.js)."""
    declared: dict[str, int] = {}
    for d in dimensions:
        col = d['dim_column_name']
        declared[col] = max(declared.get(col, 0), d.get('option_count') or 0)
    return [c for c in group_by_cols
            if c != time_dim and not filter_dict.get(c) and declared.get(c, 0) <= 1]


def _distinct_counts(conn, matrix_code, cols) -> dict:
    """Exact distinct non-NULL values per column in the whole file (one scan)."""
    if not cols:
        return {}
    row = conn.execute(
        "SELECT " + ", ".join(f"count(DISTINCT {quote_ident(c)})" for c in cols)
        + " FROM read_parquet(?)", [str(PARQUET_DIR / f"{matrix_code}.parquet")]).fetchone()
    return {c: int(n or 0) for c, n in zip(cols, row)}


def _rows_per_period(dimensions, group_by_cols, filter_dict, time_dim,
                     row_count: int, n_periods: int, distinct: dict | None = None) -> float:
    """How many result rows one time period is expected to contribute.

    Ungrouped, that is just the parquet's rows spread over its periods.
    Grouped, the result is one row per surviving combination of the grouped
    dimensions, so the estimate is the product of their cardinalities — a
    filtered dimension contributes only the values the caller asked for.

    Cardinalities come from `dimensions.option_count`, which is metadata and
    therefore an upper bound: it counts every option the dataset declares,
    including combinations that never occur in the data. Over-estimating is
    the safe direction here — it windows a period or two more than strictly
    needed rather than letting the query blow past the cap. A column with no
    recorded count (0 or 1) takes its distinct count in the data (`distinct`,
    from `_distinct_counts`) instead of 1.
    """
    if not group_by_cols:
        return row_count / max(n_periods, 1)

    # A handful of datasets (INT109C) declare several dimensions under the
    # same column name; take the widest, which is the bound that matters.
    declared: dict[str, int] = {}
    for d in dimensions:
        col = d['dim_column_name']
        declared[col] = max(declared.get(col, 1), d.get('option_count') or 1)

    cells = 1
    for col in group_by_cols:
        if col == time_dim:
            continue
        picked = filter_dict.get(col)
        n = len(picked) if picked else declared.get(col, 1)
        if not picked and n <= 1 and distinct and col in distinct:
            n = distinct[col]
        cells *= max(n, 1)
    return float(cells)


def _group_estimate(conn, matrix_code, dimensions, filter_dict, group_by_cols,
                    row_count: int, max_groups: int) -> tuple[int, dict]:
    """How many groups the grouped query will produce, and the distinct values
    each grouped column contributes, under the filters that will run.

    Cheap bounds first: a result never has more groups than the file has rows,
    and a filtered column contributes at most its listed values. Declared option
    counts bound the rest when every column declares more than one (0 or 1 is
    "not recorded" for split children's locality columns). Otherwise one
    HyperLogLog scan (constant memory, about 2% error) counts them.
    """
    if row_count <= max_groups:
        return row_count, {}
    declared: dict[str, int] = {}
    for d in dimensions:
        col = d['dim_column_name']
        declared[col] = max(declared.get(col, 0), d.get('declared_options') or 0)
    per = {c: len(filter_dict[c]) if filter_dict.get(c) else declared.get(c, 0)
           for c in group_by_cols}
    if all(n > 1 or filter_dict.get(c) for c, n in per.items()):
        bound = 1
        for n in per.values():
            bound *= max(n, 1)
        if bound <= max_groups:
            return bound, per
    where, params = [], [str(PARQUET_DIR / f"{matrix_code}.parquet")]
    for col, values in filter_dict.items():
        vals = [str(v) for v in values or [] if v is not None]
        if vals:
            params.extend(vals)
            where.append(f'CAST({quote_ident(col)} AS VARCHAR) IN ({", ".join("?" for _ in vals)})')
    cols = [quote_ident(c) for c in group_by_cols]
    row = conn.execute(
        f"SELECT approx_count_distinct(hash({', '.join(cols)})), "
        + ", ".join(f"approx_count_distinct({c})" for c in cols)
        + f" FROM read_parquet(?) {'WHERE ' + ' AND '.join(where) if where else ''}",
        params).fetchone()
    return int(row[0] or 0), dict(zip(group_by_cols, (int(n or 0) for n in row[1:])))


def _allowed_columns(dimensions, schema) -> set:
    """Every column name a request may legitimately mention for this dataset:
    the recorded dimension names plus both spellings from the schema maps
    (SDMX and legacy file names). The value column is excluded."""
    cols = {d['dim_column_name'] for d in dimensions}
    for m in (schema.get("to_file") or {}, schema.get("to_sdmx") or {}):
        cols.update(m.keys())
        cols.update(m.values())
    cols.discard(schema.get("value_column"))
    cols.discard("OBS_VALUE")
    return cols


def schema_mismatch(schema, dimensions) -> str | None:
    """The first recorded dimension that does not resolve to a file column."""
    cols = set(schema.get("columns") or [])
    if not cols:
        return None
    dims, _, _ = adapt_to_parquet(schema, dimensions)
    return next((d['dim_column_name'] for d in dims if d['dim_column_name'] not in cols), None)


def run_query(conn, matrix_code: str, filters=MISSING, group_by=MISSING,
              limit: int = MAX_DATA_ROWS, approximate: bool = False,
              max_groups: int | None = None) -> dict:
    """Validate, decide and execute one data query; the REST, Ask and MCP shape.

    `filters` / `group_by` are decoded JSON values (`MISSING` when absent).
    Raises QueryError (400 invalid request, 404 unknown dataset or no data
    file, 500 execution failure). A refused aggregation is not an error: the
    result has `unavailable: true`, no rows and the decision under
    `aggregation`. Approximations happen only with `approximate=True`.
    `max_groups` (the analytical tools set it) refuses, before execution, a
    grouping estimated above it with TooManyGroups; REST is time-windowed instead.
    """
    if not isinstance(limit, int) or isinstance(limit, bool) \
            or not 1 <= limit <= MAX_DATA_ROWS:
        raise QueryError(400, f"Invalid limit: must be an integer in 1..{MAX_DATA_ROWS}")
    # Get matrix info
    matrix = conn.execute(
        "SELECT row_count FROM matrices WHERE matrix_code = ?", [matrix_code]
    ).fetchone()
    if not matrix:
        raise QueryError(404, f"Dataset {matrix_code} not found")

    row_count = matrix[0] or 0

    if not (PARQUET_DIR / f"{matrix_code}.parquet").exists():
        # Split parents keep a `matrices` row but publish data only through
        # their children. A large one used to be masked by the row-count gate
        # and a small one leaked an absolute server path in a 500.
        raise QueryError(
            404, f"Dataset {matrix_code} has no data file — it may be "
                 f"published as sub-datasets."
        )

    # Get dimensions for this matrix
    dims = conn.execute("""
        SELECT dim_code, dim_label, dim_column_name, option_count
        FROM dimensions
        WHERE matrix_code = ?
        ORDER BY dim_code
    """, [matrix_code]).fetchall()

    dimensions = [
        {'dim_code': d[0], 'dim_label': d[1], 'dim_column_name': d[2],
         'option_count': d[3] or 1, 'declared_options': d[3]}
        for d in dims
    ]

    # Reconcile dim_column_name with the parquet's actual column names.
    # The recorded name is sometimes SDMX-canonical, sometimes legacy v2
    # (*_nom_id), depending on which pipeline phase last touched the row, and
    # the file can be in either format too. resolve_parquet_schema owns that
    # translation for every consumer — it used to be reimplemented here, in
    # dataset_meta and in agent, and omitted in insights, which is why 188
    # datasets published a single KPI.
    schema = resolve_parquet_schema(conn, matrix_code)
    legacy_to_sdmx = schema["to_sdmx"]
    allowed = _allowed_columns(dimensions, schema)
    try:
        filter_dict = validate_filters(filters, allowed)
        group_by_cols = validate_group_by(group_by, allowed)
    except InvalidRequest as e:
        raise QueryError(400, str(e))
    requested = {to_sdmx_name(schema, c) for c, v in filter_dict.items() if v}

    # A recorded dimension the file does not carry (stale mapping, e.g. ART124A)
    # used to surface as a 500 from the SQL binder: refuse it instead.
    unresolved = schema_mismatch(schema, dimensions)
    if unresolved:
        aggregation = {'outcome': 'unavailable', 'reason': 'schema_mismatch',
                       'blocking_dimension': unresolved, 'method': 'none'}
        return _unavailable(matrix_code, [to_sdmx_name(schema, c) for c in group_by_cols or []],
                            row_count, aggregation)

    # FIX-02: a grouped request collapses every dim it does not group by, so the
    # shared policy decides whether (and how) that is allowed. The decision's
    # filters (aggregate pins, verified levels) are applied to the query.
    aggregation = None
    agg_func = "SUM"
    scope_args = None
    if group_by_cols:
        from app.services.dataset_meta import get_aggregation_context, decide_grouped
        ctx = get_aggregation_context(conn, matrix_code)
        if ctx is not None:
            to_sdmx = lambda c: to_sdmx_name(schema, c)
            sd_group = [to_sdmx(c) for c in group_by_cols]
            sd_filters = {to_sdmx(k): v for k, v in filter_dict.items()}
            decision = decide_grouped(ctx, sd_group, sd_filters,
                                      allow_approximation=approximate)
            aggregation = decision.to_dict()
            # The headline series (every non-time dim collapsed; the caller may
            # only pick periods) is the insights KPI's query: same source-total
            # gate, so no page or tool shows a sum INS contradicts. A sum INS was
            # never compared with is served with a warning (DP-12, owner 2026-11-28).
            time_cols = {d['dim_column_name'] for d in ctx['dimensions']
                         if d.get('dim_type') == 'time'}
            if decision.available and len(sd_group) == 1 and sd_group[0] in time_cols \
                    and all(c in time_cols for c in sd_filters):
                from app.services.dataset_meta import source_total_gate, withholds_source_total
                reason, _ = source_total_gate(conn, matrix_code, decision)
                if withholds_source_total(reason):
                    aggregation.update(outcome='unavailable', reason=reason)
                    return _unavailable(matrix_code, sd_group, row_count, aggregation)
                if reason:
                    aggregation['warnings'] = [*(aggregation.get('warnings') or []),
                                               {'column': None, 'code': reason}]
            if not decision.available:
                return _unavailable(matrix_code, sd_group, row_count, aggregation)
            group_by_cols = sd_group
            filter_dict = {k: list(v) for k, v in decision.effective_filters.items()}
            agg_func = decision.agg_func or "SUM"
            # AT-01b: what part of the population/domain the executed total covers
            scope_args = (ctx, aggregation, {k: v for k, v in sd_filters.items() if v},
                          sd_group)
        else:
            # No context means no decision; an unguarded SUM is not a fallback.
            aggregation = {'outcome': 'unavailable', 'reason': 'no_aggregation_context',
                           'blocking_dimension': None, 'method': 'none'}
            return _unavailable(matrix_code, [to_sdmx_name(schema, c) for c in group_by_cols],
                                row_count, aggregation)
    dimensions, group_by_cols, filter_dict = adapt_to_parquet(
        schema, dimensions, group_by_cols, filter_dict)

    # Auto time-window when the projected result would exceed MAX_DATA_ROWS and
    # the user hasn't already constrained time. Threshold matches the row cap
    # so we limit periods *before* the result gets silently truncated; the
    # frontend can still page through earlier periods via the period browser.
    #
    # This used to skip grouped queries on the theory that GROUP BY already
    # shrinks the output. It does not always: the output is the product of the
    # grouped dimensions' cardinalities, which for POP107D grouped by
    # (TIME_PERIOD, REF_AREA_2) is 34 x 3,182 = 108k rows — over the cap. And
    # since every v2 chart query sets group_by, the guard never fired for the
    # queries that need it most, leaving four concurrent full scans of a
    # 21.6M-row parquet to race a 400MB memory limit.
    TIME_WINDOW_THRESHOLD = MAX_DATA_ROWS
    time_windowed = False
    # The time column is TIME_PERIOD on SDMX parquets and a *_nom_id on the
    # 67 legacy ones. Everything downstream — windowing, newest-first
    # ordering, the partial-period drop — keys off this one name.
    time_col = _resolve_time_column(conn, dimensions, schema, matrix_code)
    if row_count > TIME_WINDOW_THRESHOLD and time_col:
        time_dim = time_col if time_col not in filter_dict else None
        if time_dim:
            # Try parquet scan first (fast for moderate files), fall back to metadata
            parquet_path = PARQUET_DIR / f"{matrix_code}.parquet"
            time_vals = []
            try:
                time_vals = [r[0] for r in conn.execute(f"""
                    SELECT DISTINCT {quote_ident(time_dim)}
                    FROM read_parquet(?)
                    ORDER BY {quote_ident(time_dim)} DESC
                """, [str(parquet_path)]).fetchall()]
            except Exception:
                pass
            # Fallback: generate year strings from metadata year range
            if not time_vals:
                yr_row = conn.execute(
                    "SELECT time_year_min, time_year_max FROM matrix_profiles WHERE matrix_code = ?",
                    [matrix_code]
                ).fetchone()
                if yr_row and yr_row[0] and yr_row[1]:
                    time_vals = [str(y) for y in range(yr_row[1], yr_row[0] - 1, -1)]
            if time_vals:
                n_periods = len(time_vals)
                distinct = {}
                unrecorded = _unrecorded_group_cols(dimensions, group_by_cols or [], filter_dict, time_dim)
                if unrecorded:
                    try:
                        distinct = _distinct_counts(conn, matrix_code, unrecorded)
                    except Exception:
                        log.warning("distinct count failed for %s %s", matrix_code, unrecorded)
                rows_per_period = _rows_per_period(
                    dimensions, group_by_cols, filter_dict, time_dim,
                    row_count, n_periods, distinct)
                # For extremely large datasets, allow a smaller minimum to avoid OOM
                min_periods = 2 if row_count > 5_000_000 else 5
                safe_periods = max(min_periods, int(MAX_DATA_ROWS / max(rows_per_period, 1)))
                safe_periods = min(safe_periods, n_periods)
                if safe_periods < n_periods:
                    filter_dict[time_dim] = time_vals[:safe_periods]
                    time_windowed = True

    # Refuse only what is genuinely unbounded. This used to reject every
    # unfiltered raw-row request on a large dataset, which also broke the
    # dataset page's own table view: it asks for 1,000 rows and got a 400 on
    # all 127 datasets above the threshold. A bounded request is safe now —
    # the window above cuts to the newest periods, the query takes the newest
    # rows, and DuckDB answers it with a streaming top-N. What remains
    # unbounded is a big dataset with no filters, no grouping and no time
    # dimension to window on.
    if (row_count > LARGE_DATASET_THRESHOLD and not filter_dict
            and not group_by_cols and not time_windowed):
        raise QueryError(
            400,
            f"Dataset has {row_count:,} rows. Please apply at least one filter "
            f"to narrow results (max {MAX_DATA_ROWS:,} rows returned)."
        )

    # PA-01b: an aggregation needs a unique grain on the rows it reads (after
    # pins and windowing). Raw rows are returned with the file's status instead.
    grain = None
    if group_by_cols:
        grain = grain_guard.check_slice(conn, matrix_code, filter_dict, row_count,
                                        schema["value_column"])
        if not grain['ok']:
            aggregation = {**(aggregation or {}), 'outcome': 'unavailable',
                           'reason': grain['reason'], 'blocking_dimension': None,
                           'method': 'none'}
            return _unavailable(matrix_code, [legacy_to_sdmx.get(c, c) for c in group_by_cols],
                                row_count, aggregation, grain)

    if group_by_cols and max_groups:
        groups, per = _group_estimate(conn, matrix_code, dimensions, filter_dict,
                                      group_by_cols, row_count, max_groups)
        if groups > max_groups:
            widest = sorted((c for c in group_by_cols if not filter_dict.get(c)),
                            key=lambda c: -per.get(c, 0))
            raise TooManyGroups(groups, max_groups, [legacy_to_sdmx.get(c, c) for c in widest])

    # Build and execute query
    sql, params = build_data_query_params(
        matrix_code, dimensions, filter_dict, limit + 1,
        group_by=group_by_cols, agg_func=agg_func,
        value_column=schema["value_column"], time_column=time_col)

    try:
        result = conn.execute(sql, params).fetchall()
    except Exception:
        log.exception("data query failed matrix=%s", matrix_code)
        raise QueryError(500, "Query failed")

    truncated = len(result) > limit
    rows = result[:limit]

    # Determine which dimension columns are in the result
    if group_by_cols:
        # Order must match SQL output: group_by order, filtered to valid cols
        dim_by_col = {d['dim_column_name']: d for d in dimensions}
        result_dims = [dim_by_col[c] for c in group_by_cols if c in dim_by_col]
        if not result_dims:
            result_dims = dimensions  # fallback
    else:
        result_dims = dimensions

    # A truncated result is cut mid-period. The query now takes the NEWEST
    # rows, so the incomplete one is the oldest period present — charting it
    # draws a first point that dips for no reason, and any total computed over
    # it is simply wrong. Drop it: a shorter honest series beats a longer one
    # that lies at the edge. Keep it when it is the only period, where there
    # is nothing better to show.
    partial_period = None
    if truncated:
        tidx = next((i for i, d in enumerate(result_dims)
                     if d['dim_column_name'] == time_col), None) if time_col else None
        if tidx is not None:
            periods = {r[tidx] for r in rows if r[tidx] is not None}
            if len(periods) > 1:
                partial_period = min(periods)
                rows = [r for r in rows if r[tidx] != partial_period]

    # Build column_labels: map data values to display labels.
    column_labels = {}
    for i, dim in enumerate(result_dims):
        col = dim['dim_column_name']
        values = set()
        for row in rows:
            if row[i] is not None:
                values.add(row[i])

        if not values:
            continue

        # Check if values are strings (v3 SDMX) or integers (v2 nomItemIds)
        has_string_values = any(isinstance(v, str) for v in values)

        if has_string_values:
            # v3: values are human-readable labels — identity mapping
            column_labels[col] = {str(v): str(v) for v in values}
        else:
            # v2 fallback: values are integer nomItemIds — resolve via DB
            int_values = [int(v) for v in values if v is not None]
            if int_values:
                id_list = ",".join(str(x) for x in int_values)
                labels = conn.execute(f"""
                    SELECT nom_item_id, option_label
                    FROM dimension_options
                    WHERE nom_item_id IN ({id_list})
                """).fetchall()
                column_labels[col] = {str(nom_id): label for nom_id, label in labels}

    # Format column names — legacy parquet columns are translated back to
    # SDMX-canonical names so every client sees one schema.
    def _out_col(c):
        return legacy_to_sdmx.get(c, c)
    columns = [_out_col(d['dim_column_name']) for d in result_dims] + ['OBS_VALUE']
    if legacy_to_sdmx:
        column_labels = {_out_col(c): v for c, v in column_labels.items()}

    # Convert rows to plain lists
    data_rows = [list(r) for r in rows]

    resp = {
        'columns': columns,
        'column_labels': column_labels,
        'rows': data_rows,
        'total_rows': row_count,
        'returned_rows': len(data_rows),
        'truncated': truncated,
        'aggregation': aggregation,
        **_envelope(matrix_code, grain),
    }
    if scope_args is not None:
        from app.services import scope
        try:
            resp['scope'] = scope.result_scope(*scope_args)
        except Exception:
            # a disclosure bug must not turn a computed total into a 500, nor
            # into silence: report the scope as unknown
            log.exception("scope disclosure failed matrix=%s", matrix_code)
            resp['scope'] = {'domain_complete': None, 'restrictions': []}
    if time_windowed:
        resp['time_windowed'] = True
    if partial_period is not None:
        resp['partial_period_dropped'] = str(partial_period)
    if not data_rows and requested and not resp.get('unavailable'):
        # An empty result is reported as such, with the requested values that
        # do not exist — never broadened into a different question.
        resp['selection'] = {'empty': True, 'missing_values': _missing_values(
            conn, matrix_code, filter_dict, requested, legacy_to_sdmx)}
    return resp


def _envelope(matrix_code: str, grain: dict | None = None) -> dict:
    """Contract version, generation and grain status carried by every result."""
    quality = {'grain': grain_guard.file_status(matrix_code)}
    if grain is not None:
        quality['slice'] = {k: grain.get(k) for k in
                            ('ok', 'reason', 'evidence', 'duplicate_keys', 'conflicting_keys')}
    return {'contract': CONTRACT, 'generation': generation.summary(), 'quality': quality}


def _unavailable(matrix_code, columns, row_count, aggregation, grain=None) -> dict:
    return {'columns': list(columns) + ['OBS_VALUE'], 'column_labels': {}, 'rows': [],
            'total_rows': row_count, 'returned_rows': 0, 'truncated': False,
            'unavailable': True, 'aggregation': aggregation,
            **_envelope(matrix_code, grain)}


def _missing_values(conn, matrix_code, filter_dict, requested, legacy_to_sdmx) -> dict:
    """{column: [requested values absent from the file]} for the caller's filters."""
    path = str(PARQUET_DIR / f"{matrix_code}.parquet")
    out = {}
    for col, vals in filter_dict.items():
        name = legacy_to_sdmx.get(col, col)
        if name not in requested or not vals:
            continue
        want = [str(v) for v in vals]
        try:
            found = {r[0] for r in conn.execute(
                f"SELECT DISTINCT CAST({quote_ident(col)} AS VARCHAR) FROM read_parquet(?) "
                f"WHERE CAST({quote_ident(col)} AS VARCHAR) IN ({', '.join('?' for _ in want)})",
                [path, *want]).fetchall()}
        except Exception:
            log.exception("missing-value probe failed matrix=%s col=%s", matrix_code, col)
            continue
        miss = [v for v in want if v not in found]
        if miss:
            out[name] = miss
    return out


def _value_column_has_no_nulls(conn, path: str, value_column: str) -> bool:
    """True when the parquet footer proves `value_column` holds no NULL (no scan).

    Needs null_count statistics in every row group; anything else returns False.
    """
    try:
        n_groups, n_stats, nulls = conn.execute(
            "SELECT count(*), count(stats_null_count), coalesce(sum(stats_null_count), 0) "
            "FROM parquet_metadata(?) WHERE path_in_schema = ?",
            [path, value_column]).fetchone()
    except Exception:
        return False
    return n_groups > 0 and n_stats == n_groups and nulls == 0


def _footer_period_bounds(conn, path: str, time_file_col: str, value_column: str):
    """(first, last) of the non-NULL periods read from the parquet footer, or None.

    Valid only when the footer proves the file holds no NULL value (so the "has a value"
    filter keeps every row) and the period column is text (footer min/max compare as text,
    as the scan's CAST AS VARCHAR does). Anything else returns None: the caller scans.
    """
    if not _value_column_has_no_nulls(conn, path, value_column):
        return None
    try:
        n_groups, n_stats, lo, hi, kinds, widest = conn.execute(
            "SELECT count(*), count(stats_min_value), min(stats_min_value), max(stats_max_value), "
            "count(DISTINCT type), max(length(stats_max_value)) "
            "FROM parquet_metadata(?) WHERE path_in_schema = ?",
            [path, time_file_col]).fetchone()
        kind = conn.execute("SELECT min(type) FROM parquet_metadata(?) WHERE path_in_schema = ?",
                            [path, time_file_col]).fetchone()[0]
    except Exception:
        return None
    if kind != "BYTE_ARRAY" or kinds != 1 or n_groups == 0 or lo is None or hi is None \
            or (widest or 0) > 32:
        return None
    # A row group with no periods at all has no statistics; the others give the bounds.
    return str(lo), str(hi)


def period_bounds(conn, matrix_code: str, column: str = "TIME_PERIOD") -> dict:
    """First and last period with a value, and how many periods have one (AQ-09 E).

    `first` and `last` come from the parquet footer when it proves no NULL value, else from a
    scan. The count comes from `dataset_coverage` when its year range agrees with the bounds
    (annual series), else from one read of the period column. The answer equals the scan's:
    `dimension_values(...)["period_bounds"]` (a corpus test compares them).
    Raises QueryError like `dimension_values` for an unknown dataset, file or column.
    """
    if not conn.execute("SELECT 1 FROM matrices WHERE matrix_code = ?", [matrix_code]).fetchone():
        raise QueryError(404, f"Dataset {matrix_code} not found")
    path = PARQUET_DIR / f"{matrix_code}.parquet"
    if not path.exists():
        raise QueryError(404, f"Dataset {matrix_code} has no data file — it may be "
                              f"published as sub-datasets.")
    schema = resolve_parquet_schema(conn, matrix_code)
    file_col = (schema.get("to_file") or {}).get(column, column)
    if file_col not in (schema.get("columns") or [file_col]) or file_col in (schema["value_column"], "OBS_VALUE"):
        raise QueryError(400, f"Invalid column: unknown column {column!r}")
    if (schema.get("to_sdmx") or {}).get(file_col, file_col) != "TIME_PERIOD":
        return dimension_values(conn, matrix_code, column, limit=1)["period_bounds"]
    bounds = _footer_period_bounds(conn, str(path), file_col, schema["value_column"])
    if bounds is None:
        return dimension_values(conn, matrix_code, column, limit=1)["period_bounds"]
    first, last = bounds
    n = _coverage_period_count(conn, matrix_code, first, last)
    if n is None:
        col = quote_ident(file_col)
        n = conn.execute(f"SELECT count(DISTINCT {col}) FROM read_parquet(?)", [str(path)]).fetchone()[0]
    return {"first": first, "last": last, "periods_with_data": n}


def _coverage_period_count(conn, code: str, first: str, last: str):
    """Number of periods from `dataset_coverage` for an annual series whose years match the bounds."""
    if not (re.fullmatch(r"\d{4}", first) and re.fullmatch(r"\d{4}", last)):
        return None
    try:
        row = conn.execute("SELECT time_min_year, time_max_year, time_year_count, time_granularity "
                           "FROM dataset_coverage WHERE matrix_code = ?", [code]).fetchone()
    except Exception:
        return None
    if row and row[3] == "annual" and row[0] == int(first) and row[1] == int(last) and row[2]:
        return int(row[2])
    return None


def dimension_values(conn, matrix_code: str, column: str, q: str | None = None,
                     limit: int = 50, offset: int = 0) -> dict:
    """Searchable, paginated actual values of one dimension (PA-02a, audit A07).

    Values come from the data file (what can actually be selected), not from
    metadata option lists. Time is newest first, everything else alphabetical.
    `q` matches accent- and case-insensitively anywhere in the value. The
    response says how many values match and whether more follow; time columns
    also get the actual first/last period with an observation.
    """
    if not isinstance(limit, int) or not 1 <= limit <= 500:
        raise QueryError(400, "Invalid limit: must be an integer in 1..500")
    if not isinstance(offset, int) or offset < 0:
        raise QueryError(400, "Invalid offset: must be a non-negative integer")
    if q is not None and len(q) > 200:
        raise QueryError(400, "Invalid q: at most 200 characters")
    if not conn.execute("SELECT 1 FROM matrices WHERE matrix_code = ?", [matrix_code]).fetchone():
        raise QueryError(404, f"Dataset {matrix_code} not found")
    path = PARQUET_DIR / f"{matrix_code}.parquet"
    if not path.exists():
        raise QueryError(404, f"Dataset {matrix_code} has no data file — it may be "
                              f"published as sub-datasets.")
    schema = resolve_parquet_schema(conn, matrix_code)
    file_cols = [r[0] for r in conn.execute(
        "DESCRIBE SELECT * FROM read_parquet(?)", [str(path)]).fetchall()]
    file_col = (schema.get("to_file") or {}).get(column, column)
    if file_col not in file_cols or file_col in (schema["value_column"], "OBS_VALUE"):
        raise QueryError(400, f"Invalid column: unknown column {column!r}")
    col = quote_ident(file_col)
    is_time = (schema.get("to_sdmx") or {}).get(file_col, file_col) == "TIME_PERIOD"
    from app.services.concept_search import fold
    rows = conn.execute(
        f"SELECT DISTINCT CAST({col} AS VARCHAR) AS v FROM read_parquet(?) "
        f"WHERE {col} IS NOT NULL", [str(path)]).fetchall()
    values = [r[0] for r in rows]
    if q:
        fq = fold(q)
        values = [v for v in values if fq in fold(v)]
    values.sort(key=(lambda v: v) if is_time else (lambda v: (fold(v), v)), reverse=is_time)
    page = values[offset:offset + limit]
    out = {"matrix_code": matrix_code, "column": column, "q": q, "total": len(values),
           "offset": offset, "limit": limit, "values": page,
           "next_offset": offset + limit if offset + limit < len(values) else None,
           "truncated": offset + limit < len(values)}
    if is_time:
        all_values = [r[0] for r in rows]
        if _value_column_has_no_nulls(conn, str(path), schema["value_column"]):
            # No NULL value anywhere: the value filter keeps every row, so the bounds
            # equal min/max/count of the distinct non-NULL periods already read.
            first, last, n = ((min(all_values), max(all_values), len(all_values))
                              if all_values else (None, None, 0))
        else:
            first, last, n = conn.execute(
                f"SELECT min(CAST({col} AS VARCHAR)), max(CAST({col} AS VARCHAR)), "
                f"count(DISTINCT {col}) FROM read_parquet(?) "
                f"WHERE {quote_ident(schema['value_column'])} IS NOT NULL",
                [str(path)]).fetchone()
        out["period_bounds"] = {"first": first, "last": last, "periods_with_data": n}
    return out
