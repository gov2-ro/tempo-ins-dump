"""Place profile service — resolves places and aggregates KPI/dataset data."""
import json
import threading
import unicodedata
import re
from functools import lru_cache
from pathlib import Path
from app.db import get_conn, scratch_conn
from app.config import PARQUET_DIR
from app.services import aggregation_policy as agg
from app.services import grain_guard

import duckdb as _duckdb

_KPI_CONFIG_PATH = Path(__file__).parent.parent / "static" / "data" / "place_kpi_config.json"
_kpi_config: dict | None = None

# Display cap: the most recent N periods are kept (then returned ascending).
SERIES_CAP = 30

# Stable mapping: county geo_name_clean → development region slug
COUNTY_REGION = {
    "Alba": "centru", "Brasov": "centru", "Covasna": "centru",
    "Harghita": "centru", "Mures": "centru", "Sibiu": "centru",
    "Bacau": "nord-est", "Botosani": "nord-est", "Iasi": "nord-est",
    "Neamt": "nord-est", "Suceava": "nord-est", "Vaslui": "nord-est",
    "Braila": "sud-est", "Buzau": "sud-est", "Constanta": "sud-est",
    "Galati": "sud-est", "Tulcea": "sud-est", "Vrancea": "sud-est",
    "Arges": "sud-muntenia", "Calarasi": "sud-muntenia", "Dambovita": "sud-muntenia",
    "Giurgiu": "sud-muntenia", "Ialomita": "sud-muntenia", "Prahova": "sud-muntenia",
    "Teleorman": "sud-muntenia",
    "Dolj": "sud-vest-oltenia", "Gorj": "sud-vest-oltenia", "Mehedinti": "sud-vest-oltenia",
    "Olt": "sud-vest-oltenia", "Valcea": "sud-vest-oltenia",
    "Arad": "vest", "Caras-Severin": "vest", "Hunedoara": "vest", "Timis": "vest",
    "Bihor": "nord-vest", "Bistrita-Nasaud": "nord-vest", "Cluj": "nord-vest",
    "Maramures": "nord-vest", "Satu Mare": "nord-vest", "Salaj": "nord-vest",
    "Ilfov": "bucuresti-ilfov", "Municipiul Bucuresti": "bucuresti-ilfov",
}

# Canonical region display names keyed by slug
REGION_NAMES = {
    "nord-vest": "Nord-Vest", "centru": "Centru", "nord-est": "Nord-Est",
    "sud-est": "Sud-Est", "sud-muntenia": "Sud-Muntenia",
    "sud-vest-oltenia": "Sud-Vest Oltenia", "vest": "Vest",
    "bucuresti-ilfov": "București-Ilfov",
}


# Macroregions (NUTS 1) and the development regions they contain.
MACROREGION_REGIONS = {
    "macroregiunea-unu": ["nord-vest", "centru"],
    "macroregiunea-doi": ["nord-est", "sud-est"],
    "macroregiunea-trei": ["sud-muntenia", "bucuresti-ilfov"],
    "macroregiunea-patru": ["sud-vest-oltenia", "vest"],
}

_UAT_PATH = Path(__file__).parent.parent / "data" / "county_uats.json"


def _hu(spec: dict, field: str, out: str | None = None) -> dict:
    """The Hungarian twin of a KPI text (`<field>_hu`) as `<out or field>_hu`, only when the config has it."""
    v = spec.get(f"{field}_hu")
    return {f"{out or field}_hu": v} if v else {}


@lru_cache(maxsize=1)
def _county_uats() -> dict:
    """{by_siruta: {siruta: item}, by_county: {county_slug: [item, ...]}} from app/data/county_uats.json
    (built by scripts/build-county-uats.py from the SIRUTA register)."""
    items = json.loads(_UAT_PATH.read_text(encoding="utf-8"))["items"]
    by_county: dict = {}
    for it in items:
        by_county.setdefault(it["county_slug"], []).append(it)
    return {"by_siruta": {it["siruta"]: it for it in items}, "by_county": by_county}


def slugify(name: str) -> str:
    """Normalize a place name to a URL slug."""
    s = re.sub(r'^(Regiunea|REGIUNEA)\s+', '', name.strip(), flags=re.IGNORECASE)
    s = unicodedata.normalize("NFKD", s)
    s = s.encode("ascii", "ignore").decode("ascii")
    s = s.lower()
    s = re.sub(r"[\s_]+", "-", s)
    s = re.sub(r"[^a-z0-9\-]", "", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s


def _load_kpi_config() -> dict:
    global _kpi_config
    if _kpi_config is None:
        _kpi_config = json.loads(_KPI_CONFIG_PATH.read_text(encoding="utf-8"))
    return _kpi_config


def featured_localities() -> dict:
    """The curated large-city list: {threshold, population_year, ..., items: [...]}."""
    return _load_kpi_config().get("featured_localities") or {}


def featured_item(place_type: str, slug: str) -> dict | None:
    for it in featured_localities().get("items", []):
        if it.get("type", "locality") == place_type and it["slug"] == slug:
            return it
    return None


def resolve_place(place_type: str, slug: str, *, conn=None) -> dict | None:
    """Resolve a (type, slug) pair to canonical place info.

    Returns:
        {name, type, slug, ref_area_values: [str, ...], parent_slug: str|None, parent_name: str|None}
        or None if not found.
    """
    if conn is None:
        conn = get_conn()

    if place_type == "locality":
        return _resolve_locality(slug, conn)

    rows = conn.execute("""
        SELECT DISTINCT p.geo_name_clean
        FROM dimension_options_parsed p
        WHERE p.dim_type = 'geo' AND p.geo_level = ?
    """, [place_type]).fetchall()

    matches = []
    for (name,) in rows:
        if name and slugify(name) == slug:
            matches.append(name)

    if not matches:
        return None

    # Pick shortest name as canonical (avoids "Regiunea NORD-VEST" prefix variants)
    canonical = min(matches, key=len)

    parent_slug = None
    if place_type == "county":
        parent_slug = {slugify(k): v for k, v in COUNTY_REGION.items()}.get(slug)

    out = {
        "name": canonical,
        "type": place_type,
        "slug": slug,
        "ref_area_values": matches,
        "parent_slug": parent_slug,
        "parent_name": REGION_NAMES.get(parent_slug) if parent_slug else None,
        "parent_type": "region",
        "siruta": None,
    }
    return out


def locality_slugs(conn) -> dict:
    """{siruta: (slug, corpus name)} for every locality value in the corpus.

    Corpus names repeat across counties (357 slugs would be shared), so a repeated slug gets
    "-<siruta>" appended. Every locality then has one unique slug; the SIRUTA code is the key.
    """
    rows = conn.execute("""
        SELECT DISTINCT siruta_code, geo_name_clean FROM dimension_options_parsed
        WHERE dim_type = 'geo' AND geo_level = 'locality'
          AND siruta_code IS NOT NULL AND geo_name_clean IS NOT NULL
    """).fetchall()
    base: dict = {}
    for sir, name in rows:
        base.setdefault(slugify(name), []).append((int(sir), name))
    out = {}
    for sl, lst in base.items():
        for sir, name in lst:
            out[sir] = (sl if len(lst) == 1 else f"{sl}-{sir}", name)
    return out


def _resolve_locality(slug: str, conn) -> dict | None:
    hit = next(((s, v[1]) for s, v in locality_slugs(conn).items() if v[0] == slug), None)
    if not hit:
        return None
    siruta, corpus_name = hit
    out = {"name": corpus_name, "type": "locality", "slug": slug, "ref_area_values": [corpus_name],
           "parent_slug": None, "parent_name": None, "parent_type": "county",
           "siruta": None, "locality_siruta": siruta}
    uat = _county_uats()["by_siruta"].get(siruta)
    if uat:                                   # name and county from the SIRUTA register
        out["name"] = uat["name"]
        out["parent_slug"] = uat["county_slug"]
        out["parent_name"] = _county_name(uat["county_slug"])
    item = next((i for i in featured_localities().get("items", [])
                 if i.get("type", "locality") == "locality" and i["slug"] == slug), None)
    if item:        # a listed city: its rows are keyed by SIRUTA (KPI cards exist for these only)
        out.update(name=item["name"], siruta=str(item["siruta"]), parent_type="county",
                   parent_slug=item["county_slug"], parent_name=item["county"])
    return out


def _county_name(slug: str) -> str:
    return next((k for k in COUNTY_REGION if slugify(k) == slug), slug)


def get_place_children(place_type: str, slug: str, *, conn=None) -> list[dict]:
    """The places a page links down to: UATs of a county, counties of a region, regions of a macroregion.

    [{type, slug, name, kind?, featured?}]. Localities use the unique slugs of `locality_slugs`,
    so each link resolves at /place/locality/{slug}. Municipalities come first.
    """
    if conn is None:
        conn = get_conn()
    if place_type == "macroregion":
        return [{"type": "region", "slug": r, "name": REGION_NAMES[r]}
                for r in MACROREGION_REGIONS.get(slug, [])]
    if place_type == "region":
        return sorted(({"type": "county", "slug": slugify(k), "name": k}
                       for k, r in COUNTY_REGION.items() if r == slug), key=lambda c: c["name"])
    if place_type != "county":
        return []
    slugs = locality_slugs(conn)
    featured = {int(i["siruta"]) for i in featured_localities().get("items", [])
                if i.get("type", "locality") == "locality"}
    order = {"municipiu": 0, "oras": 1, "comuna": 2}
    out = []
    for it in _county_uats()["by_county"].get(slug, []):
        hit = slugs.get(it["siruta"])
        if not hit:
            continue
        child = {"type": "locality", "slug": hit[0], "name": it["name"], "kind": it["kind"]}
        if it["siruta"] in featured:
            child["featured"] = True
        out.append(child)
    out.sort(key=lambda c: (order[c["kind"]], c["name"]))
    return out


_COLLAPSE_NAMES = {
    "SEX": ("sexe", "sexes", "nemek"),
    "RESIDENCE": ("medii de rezidență", "residence areas", "lakókörnyezetek"),
    "AGE": ("grupe de vârstă", "age groups", "korcsoportok"),
    "REF_AREA": ("unități teritoriale", "areas", "területi egységek"),
}
_DIM_TYPES = {"SEX": "gender", "RESIDENCE": "residence", "AGE": "age",
              "UNIT_MEASURE": "unit", "REF_AREA": "geo", "TIME_PERIOD": "time"}
# Per-kind display unit of a *change* (compute_change unit: percent | points)
_CHANGE_UNIT = {
    "count": ("percent", "percent"),
    "currency": ("percent", "percent"),
    "percent_rate": ("points", "percentage_points"),
    "per_mille_rate": ("points", "per_mille_points"),
}


def _norm_ref(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", s).strip().lower()


def find_kpi_spec(place_type: str, ref: str) -> tuple[dict | None, bool]:
    """Resolve a KPI by key, label (RO/EN) or legacy alias.

    Returns (spec, via_alias). Old bookmarked labels such as the pre-FIX-06
    "Rata șomajului BIM" keep working and resolve to the renamed KPI.
    """
    want = _norm_ref(ref)
    for spec in _kpi_specs(place_type):
        if want in (_norm_ref(spec["key"]), _norm_ref(spec["label"]),
                    _norm_ref(spec.get("label_en", ""))):
            return spec, False
    for spec in _kpi_specs(place_type):
        if want in {_norm_ref(a) for a in spec.get("aliases", [])}:
            return spec, True
    return None, False


def _kpi_specs(place_type: str) -> list[dict]:
    return [s for s in _load_kpi_config().get(place_type, [])
            if isinstance(s, dict) and "parquet" in s]


def _sql_list(values) -> str:
    return ",".join("'" + str(v).replace("'", "''") + "'" for v in values)


@lru_cache(maxsize=256)
def _parquet_info(path: str, mtime: float, area_col: str = "REF_AREA") -> dict:
    """Columns, distinct dimension values and last period of a place parquet.

    `area_col` names the column that holds the place: REF_AREA (county, region,
    macroregion) or REF_AREA_2 (a locality file keeps its county in REF_AREA)."""
    con = scratch_conn()
    try:
        cols = [r[0] for r in con.execute(
            "DESCRIBE SELECT * FROM read_parquet(?)", [path]).fetchall()]
        values = {}
        for c in cols:
            if c in ("OBS_VALUE", "TIME_PERIOD", "REF_AREA", "REF_AREA_2"):
                continue
            values[c] = [r[0] for r in con.execute(
                f'SELECT DISTINCT "{c}" FROM read_parquet(?) ORDER BY 1', [path]).fetchall()]
        last = con.execute(
            "SELECT MAX(LEFT(CAST(TIME_PERIOD AS VARCHAR),4)) FROM read_parquet(?) "
            "WHERE OBS_VALUE IS NOT NULL", [path]).fetchone()[0]
        areas = [r[0] for r in con.execute(
            f'SELECT DISTINCT "{area_col}" FROM read_parquet(?)', [path]).fetchall()]
    except Exception:
        return {"cols": [], "values": {}, "last": None, "areas": []}
    finally:
        con.close()
    return {"cols": cols, "values": values, "last": last, "areas": areas}


def _info(path: Path, area_col: str = "REF_AREA") -> dict:
    return _parquet_info(str(path), path.stat().st_mtime, area_col)


def _area_col(spec: dict) -> str:
    return spec.get("area_column", "REF_AREA")


def _decide_for(spec: dict, info: dict, areas: list[str], geo_level: str,
                collapse_areas: bool):
    """FIX-02 decision for combining the rows a KPI needs into one number."""
    dims = []
    for col, vals in info["values"].items():
        dims.append({
            "dim_column_name": col, "dim_type": _DIM_TYPES.get(col),
            "options": [{"label": str(v), "sdmx_value": str(v), "parsed": {}} for v in vals],
        })
    ac = _area_col(spec)
    dims.append({
        "dim_column_name": ac, "dim_type": "geo",
        "options": [{"label": a, "sdmx_value": a, "parsed": {"geo_level": geo_level}}
                    for a in areas],
    })
    dims.append({"dim_column_name": "TIME_PERIOD", "dim_type": "time", "options": []})
    weights = None
    w = spec.get("weights")
    if w and (PARQUET_DIR / w["parquet"]).exists():
        weights = agg.WeightSpec(source_code=w["source_code"], aligned=True,
                                 note=w.get("note", ""))
    return agg.decide(
        dimensions=dims, effective={}, group_by=() if collapse_areas else (ac,),
        filters={k: [v] for k, v in (spec.get("filters") or {}).items()},
        measure=spec.get("measure", "additive"),
        weights=weights, allow_approximation=bool(spec.get("allow_approximation")),
        # Curated partitions only make sense for additive measures; rates rely on
        # the sex/residence metadata verdict and weights/approximation below.
        declared_partitions=(spec.get("partitions", [])
                             if spec.get("measure", "additive") == "additive" else []))


def _series_query(spec: dict, parquet: Path, areas: list[str] | None,
                  decision) -> list[tuple]:
    """Rows (year, value, n_obs, n_weighted) for the decided combination.

    The newest SERIES_CAP years are selected first, in *descending* order, so a
    long history never hides the latest observation; callers reverse to ascending.
    """
    where = ["OBS_VALUE IS NOT NULL",
             "TRY_CAST(LEFT(CAST(TIME_PERIOD AS VARCHAR), 4) AS INTEGER) IS NOT NULL"]
    if areas is not None:
        where.append(f'"{_area_col(spec)}" IN ({_sql_list(areas)})')
    for col, vals in decision.effective_filters.items():
        if col == _area_col(spec):
            continue
        where.append(f'"{col}" IN ({_sql_list(vals)})')
    where_sql = " AND ".join(where)
    year = "LEFT(CAST(v.TIME_PERIOD AS VARCHAR), 4)"
    params: list = [str(parquet)]
    if decision.agg_func == "WEIGHTED_AVG":
        w = spec["weights"]
        join = ", ".join(f'"{c}"' for c in ["REF_AREA", "TIME_PERIOD"] + w["join"])
        params.append(str(PARQUET_DIR / w["parquet"]))
        sql = f"""
            WITH v AS (SELECT * FROM read_parquet(?) WHERE {where_sql}),
                 w AS (SELECT {join}, SUM(OBS_VALUE) AS wt
                       FROM read_parquet(?) WHERE OBS_VALUE IS NOT NULL GROUP BY {join})
            SELECT {year} AS year,
                   SUM(v.OBS_VALUE * w.wt) / NULLIF(SUM(w.wt), 0) AS value,
                   COUNT(v.OBS_VALUE) AS n_obs, COUNT(w.wt) AS n_w
            FROM v LEFT JOIN w USING ({join})
            GROUP BY 1 ORDER BY 1 DESC LIMIT {SERIES_CAP * 2}"""
    else:
        fn = "AVG" if decision.agg_func == "AVG" else "SUM"
        sql = f"""
            SELECT {year} AS year, {fn}(v.OBS_VALUE) AS value,
                   COUNT(v.OBS_VALUE) AS n_obs, COUNT(v.OBS_VALUE) AS n_w
            FROM read_parquet(?) v WHERE {where_sql}
            GROUP BY 1 ORDER BY 1 DESC LIMIT {SERIES_CAP * 2}"""
    con = scratch_conn()
    try:
        return con.execute(sql, params).fetchall()
    except Exception:
        return []
    finally:
        con.close()


def _complete_series(rows: list[tuple]) -> list[dict]:
    """Keep only periods whose coverage matches the fullest period, newest
    SERIES_CAP of them, ascending. A period with a missing group (a sex, an
    urban/rural row, a county, or weights) is *absent*, never summed as if the
    missing part were zero."""
    if not rows:
        return []
    expected = max(r[2] for r in rows)
    ok = [r for r in rows if r[1] is not None and r[2] == expected and r[3] == r[2]]
    ok.sort(key=lambda r: r[0], reverse=True)          # newest first ...
    ok = ok[:SERIES_CAP]
    return [{"year": r[0], "value": r[1]} for r in reversed(ok)]   # ... returned ascending


def _method_info(spec: dict, decision) -> dict:
    cols = [d["column"] for d in decision.dimensions
            if d.get("treatment") in ("partition", "level", "explicit_set")]
    ro = ", ".join(_COLLAPSE_NAMES.get(c, (c, c))[0] for c in cols)
    en = ", ".join(_COLLAPSE_NAMES.get(c, (c, c))[1] for c in cols)
    hu = ", ".join(_COLLAPSE_NAMES.get(c, (c, c, c))[2] for c in cols)
    m = decision.method
    src = spec.get("weights", {}).get("source_code") if decision.weights_source else None
    note_hu = None
    if decision.outcome == agg.UNAVAILABLE:
        note_ro = note_en = None
    elif m == "weighted_mean":
        note_ro = (f"Medie ponderată pe {ro} cu populația rezidentă la 1 ianuarie ({src}), "
                   f"folosită ca aproximare a populației de la 1 iulie; pe an.")
        note_en = (f"Mean over {en} weighted by the 1 January resident population ({src}), "
                   f"used as a proxy for the 1 July population; per year.")
        note_hu = (f"Súlyozott átlag ({hu}) a január 1-jei lakónépességgel ({src}), "
                   f"a július 1-jei népesség közelítéseként; évenként.")
    elif m == "unweighted_mean":
        note_ro = (f"APROXIMARE: medie simplă a valorilor pe {ro}; nu sunt disponibile "
                   f"ponderi, deci nu este rata oficială pentru total.")
        note_en = (f"APPROXIMATION: unweighted mean of values across {en}; no weights are "
                   f"available, so this is not the official rate for the total.")
        note_hu = (f"KÖZELÍTÉS: az értékek egyszerű átlaga ({hu}); súlyok nem állnak rendelkezésre, "
                   f"ezért ez nem a hivatalos ráta az összesre.")
    elif m == "sum_partition":
        note_ro = f"Sumă pe {ro}." if ro else "Sumă."
        note_en = f"Sum over {en}." if en else "Sum."
        note_hu = f"Összeg ({hu})." if hu else "Összeg."
    else:
        note_ro = note_en = "Valoare publicată." if m != "none" else None
        if note_ro:
            note_en = "Published value."
            note_hu = "Közzétett érték."
    return {"code": m, "approximation": decision.approximation,
            "outcome": decision.outcome, "reason": decision.reason,
            "weights_source": src, "note": note_ro, "note_en": note_en,
            **({"note_hu": note_hu} if note_hu else {})}


def _change_for(kind: str, series: list[dict]) -> dict:
    unit, display = _CHANGE_UNIT.get(kind, ("percent", "percent"))
    ch = agg.compute_change([(r["year"], r["value"]) for r in series], unit=unit)
    ch["display_unit"] = display
    return ch


def _kpi_identity(spec: dict) -> dict:
    return {
        "key": spec["key"],
        "label": spec["label"], "label_en": spec.get("label_en", spec["label"]), **_hu(spec, "label"),
        "category": spec.get("category", ""),
        "unit": spec.get("unit", ""), "unit_en": spec.get("unit_en", spec.get("unit", "")), **_hu(spec, "unit"),
        "unit_kind": spec.get("unit_kind", "count"),
        "source": {"code": spec.get("source_code"), "dataset": Path(spec["parquet"]).stem,
                   "title": spec.get("source_title"), "title_en": spec.get("source_title_en"),
                   **_hu(spec, "source_title", "title")},
        "definition": spec.get("definition"), "definition_en": spec.get("definition_en"), **_hu(spec, "definition"),
    }


def _grain_refusal(spec: dict, parquet: Path, areas: list[str], decision) -> str | None:
    """PA-01b: a KPI aggregates rows, so its slice (and any weights file) must
    have a unique grain. Returns the grain_guard reason, or None."""
    ac = _area_col(spec)
    filters = {c: list(v) for c, v in decision.effective_filters.items() if c != ac}
    filters[ac] = list(areas)
    con = scratch_conn()
    try:
        g = grain_guard.check_slice(con, parquet.stem, filters, path=str(parquet))
        if not g["ok"]:
            return g["reason"]
        if decision.agg_func == "WEIGHTED_AVG":
            w = PARQUET_DIR / spec["weights"]["parquet"]
            g = grain_guard.check_slice(con, w.stem, {"REF_AREA": list(areas)}, path=str(w))
            if not g["ok"]:
                return g["reason"]
    finally:
        con.close()
    return None


def _resolve_series(spec: dict, areas: list[str] | None, geo_level: str, *,
                    collapse: bool):
    """Run the decided query. `areas=None` means every area in the parquet."""
    parquet = PARQUET_DIR / spec["parquet"]
    if not parquet.exists():
        return [], None, None
    info = _info(parquet, _area_col(spec))
    if geo_level == "locality" and areas is not None:
        # a locality value is "<SIRUTA> NAME": `areas` holds SIRUTA codes
        want = {str(a) for a in areas}
        present = [a for a in info["areas"] if str(a).split(" ", 1)[0] in want]
    else:
        # Match by slug: metadata names carry diacritics ("Municipiul București")
        # that the parquet values do not ("Municipiul Bucuresti").
        by_slug = {slugify(a): a for a in info["areas"]}
        present = info["areas"] if areas is None else list(dict.fromkeys(
            by_slug[slugify(a)] for a in areas if slugify(a) in by_slug))
    if not collapse and len(present) > 1:
        present = [min(present, key=len)]
    if not present:
        return [], None, info["last"]
    decision = _decide_for(spec, info, present, geo_level, collapse)
    if not decision.available:
        return [], decision, info["last"]
    refusal = _grain_refusal(spec, parquet, present, decision)
    if refusal:
        return [], agg._unavailable(refusal, None, decision.dimensions,
                                    decision.effective_filters), info["last"]
    rows = _series_query(spec, parquet, present, decision)
    return _complete_series(rows), decision, info["last"]


# ------------------------------------------------------------------ recipe KPIs
#
# A KPI may be a reviewed recipe (app/data/recipes.json) instead of one parquet:
# Q2 earnings and Q3 unemployment, whose total row is not in the corpus. When the
# generation has INS's published totals the recipe serves them, for counties and
# for the country and regions (`aggregates`). Otherwise it reconstructs them from
# INS's own weights, and a group (region, country) is recombined from the county
# rows: weighted_mean as Σ value·weight / Σ weight, rate_from_counts as
# 100·Σ U / Σ base. A recombined group year with any area excluded is absent,
# never partial.

_recipe_cache: dict = {}
_recipe_lock = threading.Lock()


def _recipe_run(rid: str, year=None):
    from app.services import generation
    from app.services.recipes import RecipeError, run
    key = (generation.current()["id"], rid, year)
    with _recipe_lock:
        if key in _recipe_cache:
            return _recipe_cache[key]
    con = get_conn()
    try:
        try:
            res = run(con, rid, year=year)
        except RecipeError as e:
            res = {"error": e.to_dict()}
    finally:
        con.close()
    res = _recipe_slim(res)
    with _recipe_lock:
        for k in [k for k in _recipe_cache if k[0] != key[0]]:   # one generation at a time
            del _recipe_cache[k]
        _recipe_cache[key] = res
    return res


_RECIPE_ROW_KEYS = ("geo_id", "value", "weight_total", "count_total", "base_total")


def _recipe_slim(res: dict) -> dict:
    """Only what place KPIs and baselines read. A full result also carries every source table
    (`inputs`, `sources`); kept per recipe and year, those held ~70 MB of Python objects (AQ-01C)."""
    if "error" in res:
        return res
    r = res["recipe"]
    return {"recipe": {"id": r["id"], "kind": r["kind"], "value_source": r.get("value_source")},
            "years_available": res.get("years_available") or [],
            "rows": [{k: row[k] for k in _RECIPE_ROW_KEYS if k in row} for row in res.get("rows") or []],
            "excluded": res.get("excluded") or [],
            "aggregates": [{"geo_id": a["geo_id"], "value": a["value"]} for a in res.get("aggregates") or []],
            "value_source": res.get("value_source")}


def _recipe_combine(kind: str, rows: list[dict]) -> float | None:
    if any(r.get(k) is None for r in rows
           for k in {"weighted_mean": ("weight_total",),
                     "rate_from_counts": ("count_total", "base_total")}.get(kind, ())):
        return None
    if kind == "weighted_mean":
        w = sum(r["weight_total"] for r in rows)
        return sum(r["value"] * r["weight_total"] for r in rows) / w if w else None
    if kind == "rate_from_counts":
        b = sum(r["base_total"] for r in rows)
        return 100 * sum(r["count_total"] for r in rows) / b if b else None
    return None


def _recipe_series(spec: dict, areas: list[str] | None, *, collapse: bool, group: str | None = None):
    """(series, excluded entry for a single area or None, latest year).
    `group` names the published aggregate a collapsed scope stands for
    ("total" for the country, "regiunea-<slug>" for a region)."""
    from app.services.recipes import geo_id
    latest = _recipe_run(spec["recipe"])
    if "error" in latest:
        return [], {"reason": latest["error"]["reason"]}, None
    kind = latest["recipe"]["kind"]
    want = None if areas is None else {geo_id(a) for a in areas}
    series, last_excl = [], None
    for y in latest["years_available"][-SERIES_CAP:]:
        res = _recipe_run(spec["recipe"], y)
        if "error" in res:
            continue
        rows = {r["geo_id"]: r for r in res["rows"]}
        excl = {e["geo_id"]: e for e in res["excluded"]}
        scope = set(rows) | {g for g, e in excl.items() if e["reason"] != "not_in_data"} \
            if want is None else want
        if not collapse:
            g = next(iter(scope), None)
            if g in rows:
                series.append({"year": y, "value": rows[g]["value"]})
            else:
                last_excl = excl.get(g) or {"reason": "no_data"}
            continue
        aggs = {a["geo_id"]: a["value"] for a in res.get("aggregates") or []}
        if group and group in aggs:
            series.append({"year": y, "value": aggs[group]})
        elif res.get("value_source") == "ins_published":
            continue            # never recombine published values into a group
        elif scope and scope <= set(rows):
            v = _recipe_combine(kind, [rows[g] for g in scope])
            if v is not None:
                series.append({"year": y, "value": v})
    if series:
        last_excl = None
    return series, last_excl, latest["years_available"][-1] if latest["years_available"] else None


def _recipe_method(spec: dict, latest: dict) -> dict:
    r = latest["recipe"]
    if r.get("value_source") == "ins_published":
        return {"code": "source_total", "approximation": False, "outcome": "valid_total",
                "reason": None, "weights_source": None, "recipe": r["id"],
                "note": spec.get("published_note"), "note_en": spec.get("published_note_en"), **_hu(spec, "published_note", "note")}
    return {"code": "reconstruction", "approximation": False, "outcome": "valid_total",
            "reason": None, "weights_source": None, "recipe": r["id"],
            "note": spec.get("method_note"), "note_en": spec.get("method_note_en"), **_hu(spec, "method_note", "note")}


def _recipe_kpi(spec: dict, place: dict, ident: dict):
    """(kpi dict, None) or (None, omitted entry) for a recipe-backed KPI."""
    series, excl, last = _recipe_series(spec, place["ref_area_values"][:1], collapse=False)
    if not series:
        om = {"key": spec["key"], "label": spec["label"], "label_en": spec.get("label_en"), **_hu(spec, "label"),
              "reason": (excl or {}).get("reason", "no_data"), "note": None}
        if excl and excl.get("bounds"):
            om["bounds"] = excl["bounds"]
        return None, om
    latest = series[-1]
    change = _change_for(ident["unit_kind"], series)
    method = _recipe_method(spec, _recipe_run(spec["recipe"]))
    prov = {"method": method["code"], "recipe": spec["recipe"], "outcome": "valid_total",
            "source_code": spec.get("source_code"), "period": latest["year"],
            "unit": spec.get("unit"), "comparison": agg.comparison_of(change)}
    return {
        **ident,
        "value": round(latest["value"], 1),
        "period": latest["year"], "source_latest_period": last,
        "stale": bool(last and latest["year"] < last),
        "change_yoy": change["value"] if change["status"] == "ok" else None,
        "change": change, "method": method, "provenance": prov, "sparkline": series,
    }, None


def get_place_kpi_report(place_type: str, slug: str, *, conn=None) -> dict:
    """KPI cards for a place plus the indicators deliberately left out.

    {kpis: [...], omitted: [{key, label, label_en, reason, note}]}
    Each KPI carries identity (key/label/source/definition), the observation
    `period`, `unit`, the combination `method`, an explicit `change` object and
    the FIX-02 `provenance` payload.
    """
    specs = _kpi_specs(place_type)
    if not specs:
        return {"kpis": [], "omitted": []}
    place = resolve_place(place_type, slug, conn=conn)
    if not place:
        return {"kpis": [], "omitted": []}
    # Locality KPIs were reviewed for the listed cities only.
    if place_type == "locality" and not place.get("siruta"):
        return {"kpis": [], "omitted": []}
    areas = [place["siruta"]] if place_type == "locality" else place["ref_area_values"]

    kpis, omitted = [], []
    for spec in specs:
        ident = _kpi_identity(spec)
        if spec.get("suppress"):
            omitted.append({"key": spec["key"], "label": spec["label"],
                            "label_en": spec.get("label_en"), **_hu(spec, "label"), "reason": spec["suppress"],
                            "note": spec.get("suppress_note")})
            continue
        if spec.get("recipe"):
            kpi, om = _recipe_kpi(spec, place, ident)
            if kpi:
                kpis.append(kpi)
            else:
                omitted.append(om)
            continue
        series, decision, last = _resolve_series(spec, areas, place_type, collapse=False)
        if not series:
            reason = decision.reason if decision is not None and not decision.available \
                else "no_data"
            omitted.append({"key": spec["key"], "label": spec["label"],
                            "label_en": spec.get("label_en"), **_hu(spec, "label"), "reason": reason, "note": None})
            continue

        latest = series[-1]
        change = _change_for(ident["unit_kind"], series)
        method = _method_info(spec, decision)
        prov = agg.provenance(decision, source_code=spec.get("source_code"),
                              period=latest["year"], unit=spec.get("unit"),
                              comparison=agg.comparison_of(change))
        value = latest["value"]
        kpis.append({
            **ident,
            "value": round(value, 1) if value is not None else None,
            "period": latest["year"],
            "source_latest_period": last,
            "stale": bool(last and latest["year"] < last),
            # back-compat numeric delta; its unit/basis is in `change`
            "change_yoy": change["value"] if change["status"] == "ok" else None,
            "change": change,
            "method": method,
            "provenance": prov,
            "sparkline": series,
        })
    return {"kpis": kpis, "omitted": omitted}


def get_place_kpis(place_type: str, slug: str, *, conn=None) -> list[dict]:
    """Curated KPI cards for a place (see get_place_kpi_report). Localities
    have no config and return []; indicators without defensible data are
    omitted from this list (and named in the report's `omitted`)."""
    return get_place_kpi_report(place_type, slug, conn=conn)["kpis"]


def _get_county_population(county_name: str) -> float | None:
    """Get latest total population for a county from POP105A_judete_grupe parquet."""
    parquet_path = PARQUET_DIR / "POP105A_judete_grupe.parquet"
    if not parquet_path.exists():
        return None
    con = scratch_conn()
    rows: list = []
    try:
        rows = con.execute("""
            SELECT SUM(OBS_VALUE) as pop
            FROM read_parquet(?)
            WHERE REF_AREA = ?
            GROUP BY TIME_PERIOD
            ORDER BY TIME_PERIOD DESC
            LIMIT 1
        """, [str(parquet_path), county_name]).fetchall()
    finally:
        con.close()
    return rows[0][0] if rows else None


def get_place_peers(place_type: str, slug: str, *, conn=None) -> dict:
    """Return peer groups for comparison.

    Returns:
        {
          same_region: [{slug, name, type}, ...],
          similar_size: [{slug, name, type}, ...]
        }
    """
    if conn is None:
        conn = get_conn()

    place = resolve_place(place_type, slug, conn=conn)
    if not place:
        return {"same_region": [], "similar_size": []}

    if place_type == "locality":
        # the other listed cities, not 2,800 alphabetical neighbours
        others = [{"slug": it["slug"], "name": it["name"], "type": "locality"}
                  for it in featured_localities().get("items", [])
                  if it.get("type", "locality") == "locality" and it["slug"] != slug]
        return {"same_region": [], "similar_size": others if featured_item("locality", slug) else []}

    if place_type != "county":
        all_places = conn.execute("""
            SELECT DISTINCT geo_name_clean FROM dimension_options_parsed
            WHERE dim_type = 'geo' AND geo_level = ?
        """, [place_type]).fetchall()
        siblings = [
            {"slug": slugify(name), "name": name, "type": place_type}
            for (name,) in all_places
            if name and slugify(name) != slug
        ][:5]
        return {"same_region": siblings, "similar_size": []}

    region_slug = place["parent_slug"]
    same_region = []
    if region_slug:
        region_counties = [
            name for name, reg in COUNTY_REGION.items() if reg == region_slug
        ]
        same_region = [
            {"slug": slugify(name), "name": name, "type": "county"}
            for name in region_counties
            if slugify(name) != slug
        ][:5]

    canonical = place["name"]
    this_pop = _get_county_population(canonical)
    similar_size = []
    if this_pop:
        all_counties = conn.execute("""
            SELECT DISTINCT geo_name_clean FROM dimension_options_parsed
            WHERE dim_type = 'geo' AND geo_level = 'county'
        """).fetchall()
        pop_list = []
        for (name,) in all_counties:
            if not name or name == canonical:
                continue
            p = _get_county_population(name)
            if p:
                pop_list.append((abs(p - this_pop), name))
        pop_list.sort()
        similar_size = [
            {"slug": slugify(name), "name": name, "type": "county"}
            for _, name in pop_list[:3]
        ]

    return {"same_region": same_region, "similar_size": similar_size}


def _baseline_meta(spec: dict, decision, series: list[dict], scope: str,
                   n_areas: int | None) -> dict:
    method = _method_info(spec, decision) if decision is not None else None
    return {
        "scope": scope, "areas": n_areas,
        "period": series[-1]["year"] if series else None,
        "unit": spec.get("unit"),
        "available": bool(series),
        "reason": None if series else (decision.reason if decision is not None else "no_data"),
        "method": method,
        "approximation": bool(decision.approximation) if decision is not None else False,
    }


def get_kpi_baselines(place_type: str, slug: str, kpi_label: str) -> dict:
    """National and region baseline series for one KPI.

    `kpi_label` may be the key, the RO/EN label or a legacy alias (e.g. the old
    "Rata șomajului BIM"). Returns
      {national: [{year, value}, ...], region: [...], kpi: {...},
       national_meta, region_meta}
    Series are the newest SERIES_CAP periods, ascending; the baselines use the
    same decision/weights policy as the place series, so an approximation or
    weighted mean is declared in `*_meta.method`.
    """
    spec, via_alias = find_kpi_spec(place_type, kpi_label)
    if not spec or spec.get("suppress"):
        return {"national": [], "region": [], "kpi": None,
                "national_meta": None, "region_meta": None}
    if place_type == "locality":
        # A country or county total is not a comparable scale for one city.
        return {"national": [], "region": [],
                "kpi": {"key": spec["key"], "label": spec["label"],
                        "label_en": spec.get("label_en"), **_hu(spec, "label"), "unit": spec.get("unit"),
                        "unit_kind": spec.get("unit_kind"), "matched_legacy_alias": via_alias},
                "national_meta": {"scope": "national", "areas": None, "period": None,
                                  "unit": spec.get("unit"), "available": False,
                                  "reason": "not_applicable_to_locality", "method": None,
                                  "approximation": False},
                "region_meta": None}
    if spec.get("recipe"):
        return _recipe_baselines(spec, place_type, slug, via_alias)

    national, n_dec, _ = _resolve_series(spec, None, place_type, collapse=True)
    parquet = PARQUET_DIR / spec["parquet"]
    n_areas = len(_info(parquet)["areas"]) if parquet.exists() else None

    region_series, r_dec, r_count = [], None, None
    if place_type == "county":
        place = resolve_place(place_type, slug)
        if place and place["parent_slug"]:
            region_counties = [name for name, reg in COUNTY_REGION.items()
                               if reg == place["parent_slug"]]
            region_series, r_dec, _ = _resolve_series(
                spec, region_counties, "county", collapse=True)
            r_count = len(region_counties)

    return {
        "national": national,
        "region": region_series,
        "kpi": {"key": spec["key"], "label": spec["label"], "label_en": spec.get("label_en"), **_hu(spec, "label"),
                "unit": spec.get("unit"), "unit_kind": spec.get("unit_kind"),
                "matched_legacy_alias": via_alias},
        "national_meta": _baseline_meta(spec, n_dec, national, "national", n_areas),
        "region_meta": _baseline_meta(spec, r_dec, region_series, "region", r_count)
        if place_type == "county" else None,
    }


def _recipe_baselines(spec: dict, place_type: str, slug: str, via_alias: bool) -> dict:
    """get_kpi_baselines for a recipe KPI: country and region recombined from
    the recipe's county rows (absent when any county in scope is excluded)."""
    def meta(series, scope, n):
        return {"scope": scope, "areas": n, "period": series[-1]["year"] if series else None,
                "unit": spec.get("unit"), "available": bool(series),
                "reason": None if series else "incomplete_areas",
                "method": method,
                "approximation": False}
    latest = _recipe_run(spec["recipe"])
    method = _recipe_method(spec, latest) if "error" not in latest else \
        {"code": "reconstruction", "approximation": False,
         "note": spec.get("method_note"), "note_en": spec.get("method_note_en"), **_hu(spec, "method_note", "note")}
    national, _, _ = _recipe_series(spec, None, collapse=True, group="total")
    region, r_count = [], None
    if place_type == "county":
        place = resolve_place(place_type, slug)
        if place and place["parent_slug"]:
            counties = [n for n, reg in COUNTY_REGION.items() if reg == place["parent_slug"]]
            region, _, _ = _recipe_series(spec, counties, collapse=True,
                                          group=f"regiunea-{place['parent_slug']}")
            r_count = len(counties)
    return {"national": national, "region": region,
            "kpi": {"key": spec["key"], "label": spec["label"], "label_en": spec.get("label_en"), **_hu(spec, "label"),
                    "unit": spec.get("unit"), "unit_kind": spec.get("unit_kind"),
                    "matched_legacy_alias": via_alias},
            "national_meta": meta(national, "national", None),
            "region_meta": meta(region, "region", r_count) if place_type == "county" else None}


# Place-page themes keyed by stable TEMPO context codes (level 1, or level 0 for
# the SDG trees), not by matching accented label substrings: the source labels
# are upper-case and unaccented, so substring matching left ~87% of Cluj's
# datasets in "Other". Contexts without a theme still get their own group.
PLACE_THEMES = {
    "demografie": {"10", "11", "12"},
    "munca": {"15"},
    "economie": {"35", "40", "54", "55", "56", "60", "62", "64", "65"},
    "educatie": {"25", "27"},
    "sanatate": {"30"},
    "agricultura": {"45", "47"},
    "industrie": {"50", "51", "52"},
    "turism": {"63"},
    "durabila": {"7", "8"},
}


def _context_lineage(conn) -> dict:
    """context_code -> (level1_code, level0_code, {code: (name, name_en)})."""
    rows = conn.execute(
        "SELECT context_code, parent_code, level, context_name, context_name_en FROM contexts").fetchall()
    parent = {r[0]: r[1] for r in rows}
    level = {r[0]: r[2] for r in rows}
    names = {r[0]: (r[3], r[4]) for r in rows}
    out = {}
    for code in parent:
        c, l1, l0, seen = code, None, None, set()
        while c is not None and c not in seen:
            seen.add(c)
            if level.get(c) == 1:
                l1 = c
            if level.get(c) == 0:
                l0 = c
            c = parent.get(c)
        out[code] = (l1, l0)
    return {"lineage": out, "names": names}


def theme_for_context(context_code, lineage: dict) -> tuple[str | None, dict | None]:
    """(theme id | None, fallback group {code, name, name_en} | None)."""
    l1, l0 = lineage["lineage"].get(context_code, (None, None))
    for theme, codes in PLACE_THEMES.items():
        if l1 in codes or l0 in codes:
            return theme, None
    key = l1 or l0
    if key is None:
        return None, None
    name, name_en = lineage["names"].get(key, (key, key))
    clean = lambda n: re.sub(r"^[A-Z](\.\d+)?\s+", "", (n or "").strip()).rstrip(" ;")
    return None, {"code": key, "name": clean(name), "name_en": clean(name_en or name)}


def get_place_datasets(place_type: str, slug: str, *, conn=None) -> list[dict]:
    """Return all datasets that have data for this place, with a stable theme."""
    if conn is None:
        conn = get_conn()

    place = resolve_place(place_type, slug, conn=conn)
    if not place:
        return []

    extra, extra_args = "", []
    if place_type == "locality" and place.get("locality_siruta"):   # names repeat across counties
        extra, extra_args = " AND p.siruta_code = ?", [place["locality_siruta"]]
    rows = conn.execute("""
        SELECT DISTINCT m.matrix_code, m.matrix_name, m.context_code, c.context_name
        FROM dimension_options o
        JOIN dimension_options_parsed p ON o.nom_item_id = p.nom_item_id
        JOIN dimensions d ON o.dimension_id = d.dimension_id
        JOIN matrices m ON d.matrix_code = m.matrix_code
        LEFT JOIN contexts c ON m.context_code = c.context_code
        WHERE p.dim_type = 'geo'
          AND p.geo_level = ?
          AND p.geo_name_clean IN ({})
          AND m.is_canonical      -- served datasets only: a split parent has no page (static 404)
          {}
        ORDER BY m.context_code, m.matrix_name
    """.format(",".join("?" * len(place["ref_area_values"])), extra),
        [place_type] + place["ref_area_values"] + extra_args
    ).fetchall()

    lineage = _context_lineage(conn)
    out = []
    for r in rows:
        theme, group = theme_for_context(r[2], lineage)
        out.append({
            "code": r[0],
            "title": r[1],
            "context_code": r[2],
            "category": r[3] or "Altele",
            "theme": theme,
            "group": group,
            "has_data": True,
        })
    return out
