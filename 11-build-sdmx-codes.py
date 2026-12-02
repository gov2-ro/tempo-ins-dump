#!/usr/bin/env python3
"""
11-build-sdmx-codes.py — Build SDMX code mapping tables in DuckDB.

Creates two tables:
  1. sdmx_codes: nom_item_id → sdmx_value (human-readable string for parquet-v3)
  2. sdmx_column_map: (matrix_code, old_column_name) → sdmx_column_name

These tables enable the parquet-v2 → parquet-v3 transformation (12-parquet-to-sdmx.py).

Usage:
    python 11-build-sdmx-codes.py              # build both tables (drop + rebuild)
    python 11-build-sdmx-codes.py --matrix A,B  # targeted refresh: only those matrices'
                                                # column maps + not-yet-coded nom_item_ids
    python 11-build-sdmx-codes.py --debug       # verbose logging
    python 11-build-sdmx-codes.py --dry-run     # preview without writing to DB
"""

import argparse
import logging
import re
import sys
from collections import Counter
from pathlib import Path

import duckdb

from duckdb_config import DB_FILE
from sdmx_labels import parse_time_period

# ── Logging ──────────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ── SDMX Concept Mapping ────────────────────────────────────────────────────

# dim_type → SDMX concept ID
DIM_TYPE_TO_SDMX = {
    "time": "TIME_PERIOD",
    "geo": "REF_AREA",
    "gender": "SEX",
    "age": "AGE",
    "unit": "UNIT_MEASURE",
    "residence": "RESIDENCE",
    "indicator": None,  # use descriptive name or DIM_N
}

# Semantic rules for indicator dimensions → descriptive SDMX names
# (substring in dim_label_lower → SDMX column name)
_INDICATOR_RULES = [
    # Dimensions once mistyped as time (see 10-classify-dimensions PERIOD_LABELS)
    ("durata efectiva a saptamanii de lucru", "ACTUAL_WEEKLY_HOURS"),
    ("durata obisnuita a saptamanii de lucru", "USUAL_WEEKLY_HOURS"),
    ("ani de baza", "BASE_YEAR"),
    ("ani de creare", "CREATION_YEAR"),
    ("nivel de educatie", "EDU_LEVEL"),
    ("nivel educational", "EDU_LEVEL"),
    ("nivel instructie", "EDU_LEVEL"),
    ("activitati economice", "ECON_ACTIVITY"),
    ("activitate economica", "ECON_ACTIVITY"),
    ("activitati ale economiei", "ECON_ACTIVITY"),
    ("nationalitate", "NATIONALITY"),
    ("cetatenie", "NATIONALITY"),
    ("ocupatii", "OCCUPATION"),
    ("ocupatie", "OCCUPATION"),
    ("stare civila", "MARITAL_STATUS"),
    ("statut profesional", "PROF_STATUS"),
    ("forma de proprietate", "OWNERSHIP"),
    ("clase de marime", "SIZE_CLASS"),
    ("tipuri de", "TYPE"),
    ("categorii de", "CATEGORY"),
    ("cauze de", "CAUSE"),
]


def classify_dim_to_sdmx(dim_type: str, dim_label: str, used_names: set) -> str:
    """Map a dimension's type + label to an SDMX column name, ensuring uniqueness."""
    label_lower = dim_label.lower().strip()

    # Check for unit of measure (highest priority — before time, since "UM: Ani" contains "ani")
    if label_lower.startswith("um:") or label_lower.startswith("unitati") or label_lower.strip() == "um":
        return _unique_name("UNIT_MEASURE", used_names)

    # Direct mapping for well-known types
    sdmx_name = DIM_TYPE_TO_SDMX.get(dim_type)
    if sdmx_name:
        return _unique_name(sdmx_name, used_names)

    # Indicator type: try semantic rules on dim_label
    if dim_type == "indicator":
        exact = {"luni": "MONTH",        # bare month names beside a 'Perioade' dim
                 "ani/um": "INDICATOR"}  # single option holding the indicator's title
        if label_lower in exact:
            return _unique_name(exact[label_lower], used_names)
        for substr, name in _INDICATOR_RULES:
            if substr in label_lower:
                return _unique_name(name, used_names)

    # Fallback: generate descriptive name from dim_label
    clean = _label_to_column_id(dim_label)
    if clean and clean not in ("dim", ""):
        return _unique_name(clean, used_names)

    # Last resort: generic DIM_N
    n = 1
    while f"DIM_{n}" in used_names:
        n += 1
    name = f"DIM_{n}"
    used_names.add(name)
    return name


def _unique_name(name: str, used: set) -> str:
    """Return name if unused, else append _2, _3, etc."""
    if name not in used:
        used.add(name)
        return name
    i = 2
    while f"{name}_{i}" in used:
        i += 1
    n = f"{name}_{i}"
    used.add(n)
    return n


def _label_to_column_id(label: str) -> str:
    """Convert a dim_label like 'Categorii de someri' to 'CATEGORII_DE_SOMERI'."""
    # Remove UM: prefix
    s = re.sub(r'^UM:\s*', '', label)
    # Remove diacritics (rough)
    s = s.replace('ă', 'a').replace('â', 'a').replace('î', 'i').replace('ș', 's').replace('ț', 't')
    s = s.replace('Ă', 'A').replace('Â', 'A').replace('Î', 'I').replace('Ș', 'S').replace('Ț', 'T')
    # Keep only alphanum + space
    s = re.sub(r'[^a-zA-Z0-9\s]', '', s)
    # Convert to uppercase, replace spaces with underscore
    s = '_'.join(s.upper().split())
    # Limit length
    if len(s) > 40:
        s = s[:40].rstrip('_')
    return s


# ── Build sdmx_codes table ──────────────────────────────────────────────────

def _in_matrices(codes, col="d.matrix_code"):
    """SQL fragment + params restricting a query to the given matrix codes."""
    if not codes:
        return "", []
    return f"AND {col} IN ({', '.join('?' for _ in codes)})", list(codes)


def build_sdmx_codes(conn: duckdb.DuckDBPyConnection, debug: bool = False, codes=None) -> list:
    """Build the sdmx_codes table mapping nom_item_id → sdmx_value.

    Returns number of rows inserted.
    """
    log.info("Building sdmx_codes table...")

    # Fetch all parsed options with their labels
    where, params = _in_matrices(codes)
    rows = conn.execute(f"""
        SELECT DISTINCT
            p.nom_item_id,
            p.dim_type,
            o.option_label,
            p.raw_label,
            p.parse_confidence,
            p.year,
            p.time_granularity,
            p.geo_name_clean
        FROM dimension_options_parsed p
        JOIN dimension_options o ON o.nom_item_id = p.nom_item_id
        JOIN dimensions d ON d.dimension_id = o.dimension_id
        WHERE 1=1 {where}
    """, params).fetchall()

    # Deduplicate: same nom_item_id may appear in multiple dimensions
    # Keep one row per nom_item_id (they should have consistent dim_type)
    seen = {}
    for nom_id, dim_type, label, raw_label, confidence, year, time_gran, geo_clean in rows:
        if nom_id in seen:
            continue
        seen[nom_id] = (dim_type, label, raw_label, confidence, year, time_gran, geo_clean)

    log.info(f"  Processing {len(seen)} unique nom_item_ids...")

    records = []
    time_parse_ok = 0
    time_parse_fail = 0

    for nom_id, (dim_type, label, raw_label, confidence, year, time_gran, geo_clean) in seen.items():
        label_clean = label.strip() if label else (raw_label or "").strip()

        if dim_type == "time":
            # Parse to ISO 8601
            sdmx_val = parse_time_period(label_clean)
            if sdmx_val is None:
                # Fallback: use cleaned label
                sdmx_val = label_clean
                time_parse_fail += 1
                if debug:
                    log.debug(f"  Time parse failed: {label_clean!r}")
            else:
                time_parse_ok += 1
        else:
            # For all other types: use the option_label as-is (trimmed)
            sdmx_val = label_clean

        records.append((
            nom_id,
            dim_type,
            sdmx_val,
            label_clean,  # display_label_ro (same as label for now)
            None,          # display_label_en (populated later)
            None,          # standard_code (populated later for NUTS/ISO)
            "parsed",      # source
        ))

    log.info(f"  Time parsing: {time_parse_ok} OK, {time_parse_fail} fallback to label")

    # Try to populate English labels from English dimension_options if available
    en_labels = {}
    try:
        en_rows = conn.execute("""
            SELECT DISTINCT o.nom_item_id, o.option_label
            FROM dimension_options o
            JOIN dimensions d ON d.dimension_id = o.dimension_id
            JOIN matrices m ON m.matrix_code = d.matrix_code
            WHERE m.lang = 'en'
        """).fetchall()
        for nom_id, en_label in en_rows:
            en_labels[nom_id] = en_label.strip()
        log.info(f"  Found {len(en_labels)} English labels")
    except Exception:
        log.info("  No English labels available (matrices may not have lang column or en data)")

    # Apply English labels
    final_records = []
    for nom_id, dim_type, sdmx_val, ro_label, _, std_code, source in records:
        en_label = en_labels.get(nom_id)
        final_records.append((nom_id, dim_type, sdmx_val, ro_label, en_label, std_code, source))

    return final_records


def build_sdmx_column_map(conn: duckdb.DuckDBPyConnection, debug: bool = False, codes=None) -> list:
    """Build the sdmx_column_map table mapping (matrix_code, old_column_name) → sdmx_column_name.

    Returns list of (matrix_code, old_column_name, sdmx_column_name, dim_type) tuples.
    """
    log.info("Building sdmx_column_map table...")

    # Get all dimensions with their majority dim_type
    where, params = _in_matrices(codes)
    rows = conn.execute(f"""
        WITH dim_types AS (
            SELECT
                d.matrix_code,
                d.dim_code,
                d.dim_label,
                d.dim_column_name,
                p.dim_type,
                COUNT(*) as cnt
            FROM dimensions d
            JOIN dimension_options o ON o.dimension_id = d.dimension_id
            JOIN dimension_options_parsed p ON p.nom_item_id = o.nom_item_id
            WHERE 1=1 {where}
            GROUP BY d.matrix_code, d.dim_code, d.dim_label, d.dim_column_name, p.dim_type
        ),
        majority AS (
            SELECT
                matrix_code,
                dim_code,
                dim_label,
                dim_column_name,
                dim_type,
                cnt,
                ROW_NUMBER() OVER (
                    PARTITION BY matrix_code, dim_code
                    ORDER BY cnt DESC
                ) as rn
            FROM dim_types
        )
        SELECT matrix_code, dim_code, dim_label, dim_column_name, dim_type
        FROM majority
        WHERE rn = 1
        ORDER BY matrix_code, dim_code
    """, params).fetchall()

    log.info(f"  Processing {len(rows)} dimension entries across matrices...")

    # Group by matrix_code
    matrices = {}
    for mc, dc, dl, dcn, dt in rows:
        matrices.setdefault(mc, []).append((dc, dl, dcn, dt))

    records = []
    dupes_skipped = 0
    for matrix_code, dims in matrices.items():
        used_names = set()
        used_old_cols = set()  # Track old_column_name to skip duplicates (truncation collisions)
        if codes:
            # Targeted refresh: a dimension whose dim_column_name is already a resolved
            # SDMX name (true for most of the corpus, see docs/BACKLOG.md) must keep its
            # existing sdmx_column_map row; treating that name as the "old" column would
            # write a REF_AREA -> REF_AREA self-mapping over the real legacy mapping.
            used_names.update(d[2] for d in dims if not d[2].endswith("_nom_id"))

        for dim_code, dim_label, old_col_name, dim_type in dims:
            if codes and not old_col_name.endswith("_nom_id"):
                continue
            if old_col_name in used_old_cols:
                dupes_skipped += 1
                if debug:
                    log.debug(f"  [{matrix_code}] SKIP duplicate old_col: {old_col_name} (dim_code={dim_code})")
                continue
            used_old_cols.add(old_col_name)

            sdmx_name = classify_dim_to_sdmx(dim_type, dim_label, used_names)
            records.append((matrix_code, old_col_name, sdmx_name, dim_type))

            if debug:
                log.debug(f"  [{matrix_code}] {old_col_name} → {sdmx_name} ({dim_type})")

    # Add the value → OBS_VALUE mapping for all matrices
    for matrix_code in matrices:
        records.append((matrix_code, "value", "OBS_VALUE", "measure"))

    if dupes_skipped:
        log.info(f"  Skipped {dupes_skipped} duplicate column names (truncation collisions)")
    log.info(f"  Generated {len(records)} column mappings for {len(matrices)} matrices")

    return records


# ── Schema ───────────────────────────────────────────────────────────────────

SDMX_SCHEMA_SQL = """
-- SDMX code mapping: nom_item_id → human-readable values
CREATE TABLE IF NOT EXISTS sdmx_codes (
    nom_item_id INTEGER PRIMARY KEY,
    dim_type VARCHAR NOT NULL,
    sdmx_value VARCHAR NOT NULL,
    display_label_ro VARCHAR,
    display_label_en VARCHAR,
    standard_code VARCHAR,
    source VARCHAR DEFAULT 'parsed'
);

CREATE INDEX IF NOT EXISTS idx_sdmx_codes_type ON sdmx_codes(dim_type);
CREATE INDEX IF NOT EXISTS idx_sdmx_codes_value ON sdmx_codes(sdmx_value);

-- SDMX column mapping: parquet-v2 column names → SDMX concept IDs
CREATE TABLE IF NOT EXISTS sdmx_column_map (
    matrix_code VARCHAR NOT NULL,
    old_column_name VARCHAR NOT NULL,
    sdmx_column_name VARCHAR NOT NULL,
    dim_type VARCHAR,
    PRIMARY KEY (matrix_code, old_column_name)
);

CREATE INDEX IF NOT EXISTS idx_sdmx_colmap_matrix ON sdmx_column_map(matrix_code);
CREATE INDEX IF NOT EXISTS idx_sdmx_colmap_sdmx ON sdmx_column_map(sdmx_column_name);
"""


# ── Main ─────────────────────────────────────────────────────────────────────

def main(argv=None):
    parser = argparse.ArgumentParser(description="Build SDMX code mapping tables")
    parser.add_argument("--debug", action="store_true", help="Verbose logging")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    parser.add_argument("--matrix", metavar="CODE[,CODE,...]",
                        help="Targeted refresh: rebuild only these matrices' sdmx_column_map "
                             "rows and add sdmx_codes for nom_item_ids not coded yet. The "
                             "tables are not dropped; other matrices keep their rows")
    args = parser.parse_args(argv)
    codes = [c.strip() for c in args.matrix.split(",") if c.strip()] if args.matrix else []
    if args.matrix is not None and not codes:
        parser.error("--matrix needs at least one code")

    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)

    db_path = str(DB_FILE)
    log.info(f"Database: {db_path}")
    if not Path(db_path).exists():
        log.error(f"Database not found: {db_path}")
        return 1

    conn = duckdb.connect(db_path, read_only=args.dry_run)

    try:
        if codes:
            have = {r[0] for r in conn.execute(
                "SELECT DISTINCT matrix_code FROM dimensions").fetchall()}
            missing = [c for c in codes if c not in have]
            if missing:
                log.error(f"No dimensions in the DB for: {', '.join(missing)} "
                          "(run 10-import-metadata.py and 10-classify-dimensions.py first)")
                return 1
            if not args.dry_run:
                conn.execute(SDMX_SCHEMA_SQL)  # IF NOT EXISTS: keeps every other matrix
        elif not args.dry_run:
            # Drop and recreate tables
            conn.execute("DROP TABLE IF EXISTS sdmx_codes")
            conn.execute("DROP TABLE IF EXISTS sdmx_column_map")
            conn.execute(SDMX_SCHEMA_SQL)
            log.info("Created sdmx_codes and sdmx_column_map tables")

        # Phase 0: Build sdmx_codes
        code_records = build_sdmx_codes(conn, debug=args.debug, codes=codes)

        if not args.dry_run:
            # Targeted: existing codes are kept (a nom_item_id is global and other
            # matrices already resolve through it); only new ids are added.
            verb = "INSERT OR IGNORE" if codes else "INSERT"
            conn.executemany(
                f"{verb} INTO sdmx_codes (nom_item_id, dim_type, sdmx_value, display_label_ro, display_label_en, "
                "standard_code, source) VALUES (?, ?, ?, ?, ?, ?, ?)",   # named: *_hu columns may follow
                code_records,
            )
            count = conn.execute("SELECT COUNT(*) FROM sdmx_codes").fetchone()[0]
            log.info(f"Inserted {count} rows into sdmx_codes")
        else:
            log.info(f"[DRY RUN] Would insert {len(code_records)} rows into sdmx_codes")

        # Phase 1: Build sdmx_column_map
        col_records = build_sdmx_column_map(conn, debug=args.debug, codes=codes)

        if not args.dry_run:
            # Targeted: replace only the keys regenerated here; every other row (other
            # matrices, already-canonical dimensions of these) stays.
            verb = "INSERT OR REPLACE" if codes else "INSERT"
            conn.executemany(
                f"{verb} INTO sdmx_column_map VALUES (?, ?, ?, ?)",
                col_records,
            )
            count = conn.execute("SELECT COUNT(*) FROM sdmx_column_map").fetchone()[0]
            log.info(f"Inserted {count} rows into sdmx_column_map")
        else:
            log.info(f"[DRY RUN] Would insert {len(col_records)} rows into sdmx_column_map")

        # Print summary statistics
        if not args.dry_run:
            print("\n── Summary ─────────────────────────────────────────")

            print("\nsdmx_codes by dim_type:")
            for row in conn.execute("""
                SELECT dim_type, COUNT(*) cnt,
                       SUM(CASE WHEN standard_code IS NOT NULL THEN 1 ELSE 0 END) has_std
                FROM sdmx_codes GROUP BY dim_type ORDER BY cnt DESC
            """).fetchall():
                print(f"  {row[0]:15s}  {row[1]:6d} rows  ({row[2]} with standard_code)")

            print("\nsdmx_column_map — top SDMX columns:")
            for row in conn.execute("""
                SELECT sdmx_column_name, COUNT(*) cnt
                FROM sdmx_column_map
                GROUP BY sdmx_column_name ORDER BY cnt DESC
                LIMIT 15
            """).fetchall():
                print(f"  {row[0]:25s}  {row[1]:5d} matrices")

            print("\nSample mappings (ACC101B):")
            for row in conn.execute("""
                SELECT old_column_name, sdmx_column_name, dim_type
                FROM sdmx_column_map WHERE matrix_code = 'ACC101B'
                ORDER BY old_column_name
            """).fetchall():
                print(f"  {row[0]:50s} → {row[1]:15s} ({row[2]})")

            print("\nSample sdmx_codes (time):")
            for row in conn.execute("""
                SELECT nom_item_id, sdmx_value, display_label_ro
                FROM sdmx_codes WHERE dim_type = 'time' LIMIT 5
            """).fetchall():
                print(f"  {row[0]:8d} → {row[1]:15s} (label: {row[2]})")

            print("\nSample sdmx_codes (geo):")
            for row in conn.execute("""
                SELECT nom_item_id, sdmx_value, display_label_ro
                FROM sdmx_codes WHERE dim_type = 'geo' LIMIT 5
            """).fetchall():
                print(f"  {row[0]:8d} → {row[1]:25s} (label: {row[2]})")

    finally:
        conn.close()

    log.info("Done.")


if __name__ == "__main__":
    sys.exit(main() or 0)
