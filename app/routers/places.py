"""Place profile routes — directory listing and individual place profiles."""
import threading
from collections import OrderedDict
from urllib.parse import unquote
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from app import config
from app.db import get_conn
from app.services import generation
from app.services.place_service import (
    resolve_place, get_place_datasets, get_place_kpi_report,
    get_place_peers, get_place_children, get_kpi_baselines, slugify, featured_localities,
)

router = APIRouter()

GEO_LEVELS = ("county", "region", "macroregion", "locality")


def _page(request: Request, name: str) -> HTMLResponse:
    """The page with the head (title, share preview) of the request's language."""
    from app.routers.pages import standalone_page_html
    return HTMLResponse(standalone_page_html(name, request.query_params.get("lang"),
                                             str(request.base_url).rstrip("/")))


@router.get("/places", include_in_schema=False)
def places_directory_html(request: Request):
    return _page(request, "places.html")


@router.get("/place/{place_type}/{slug}", include_in_schema=False)
def place_profile_html(request: Request, place_type: str, slug: str):
    return _page(request, "place.html")


@router.get("/api/places")
def list_places():
    """List all known places grouped by type."""
    conn = get_conn()
    rows = conn.execute("""
        SELECT DISTINCT geo_level, geo_name_clean
        FROM dimension_options_parsed
        WHERE dim_type = 'geo'
          AND geo_level IN ('county', 'region', 'macroregion')
          AND geo_name_clean IS NOT NULL
        ORDER BY geo_level, geo_name_clean
    """).fetchall()

    seen: set = set()
    places = []
    for geo_level, name in rows:
        sl = slugify(name)
        key = (geo_level, sl)
        if key in seen:
            continue
        seen.add(key)
        places.append({"type": geo_level, "slug": sl, "name": name})

    # The large-city list (config `featured_localities`): a city that is already a place
    # (Bucharest, a county-level row) is marked, not added twice; the others join as localities.
    cfg = featured_localities()
    by_key = {(p["type"], p["slug"]): p for p in places}
    for it in cfg.get("items", []):
        typ = it.get("type", "locality")
        if (typ, it["slug"]) in by_key:
            by_key[(typ, it["slug"])]["featured"] = True
        elif typ == "locality":
            places.append({"type": "locality", "slug": it["slug"], "name": it["name"],
                           "featured": True, "county": it.get("county")})

    return {"places": places, "total": len(places)}


@router.get("/api/places/{place_type}/{slug}/baselines/{kpi_label}")
def get_place_baselines(place_type: str, slug: str, kpi_label: str):
    """National + region baseline series for a single KPI.

    `kpi_label` accepts the KPI key, its RO/EN label or a legacy label
    (e.g. the former "Rata șomajului BIM", now registered unemployment).
    """
    if place_type not in GEO_LEVELS:
        raise HTTPException(404, "Unknown place type")
    label = unquote(kpi_label)
    return get_kpi_baselines(place_type, slug, label)


_profiles: OrderedDict = OrderedDict()            # (key) -> profile, LRU, one generation's worth
_profiles_lock = threading.Lock()
_build_slots = threading.BoundedSemaphore(config.PLACE_MAX_CONCURRENT)


def _profile_key(place_type: str, slug: str) -> tuple:
    try:
        db_mtime = config.DB_PATH.stat().st_mtime_ns
    except OSError:
        db_mtime = None
    return (place_type, slug, generation.current().get("id"), str(config.DB_PATH), db_mtime)


def _cached_profile(key: tuple):
    with _profiles_lock:
        hit = _profiles.get(key)
        if hit is not None:
            _profiles.move_to_end(key)
        return hit


@router.get("/api/places/{place_type}/{slug}")
def get_place_profile(place_type: str, slug: str):
    """Full place profile: KPIs, dataset list, peers.

    Built one at a time and kept per generation: 503 + Retry-After when no build slot frees in time.
    """
    if place_type not in GEO_LEVELS:
        raise HTTPException(404, "Unknown place type")
    key = _profile_key(place_type, slug)
    hit = _cached_profile(key)
    if hit is not None:
        return hit
    if not _build_slots.acquire(timeout=config.PLACE_WAIT_SECONDS):
        raise HTTPException(503, "Place profiles are being computed. Retry shortly.",
                            headers={"Retry-After": "10"})
    try:
        hit = _cached_profile(key)                   # built by the request we waited for
        if hit is not None:
            return hit
        profile = _build_place_profile(place_type, slug)
    finally:
        _build_slots.release()
    with _profiles_lock:
        _profiles[key] = profile
        _profiles.move_to_end(key)
        while len(_profiles) > max(0, config.PLACE_CACHE_ENTRIES):
            _profiles.popitem(last=False)
    return profile


def _build_place_profile(place_type: str, slug: str) -> dict:
    conn = get_conn()
    place = resolve_place(place_type, slug, conn=conn)
    if not place:
        raise HTTPException(404, f"Place not found: {place_type}/{slug}")

    parent = None
    if place.get("parent_slug"):
        parent = {
            "type": place.get("parent_type", "region"),
            "slug": place["parent_slug"],
            "name": place.get("parent_name", place["parent_slug"]),
        }

    kpi_report = get_place_kpi_report(place_type, slug, conn=conn)
    datasets = get_place_datasets(place_type, slug, conn=conn)
    peers = get_place_peers(place_type, slug, conn=conn)
    children = get_place_children(place_type, slug, conn=conn)

    return {
        "place": {
            "name": place["name"],
            "type": place_type,
            "slug": slug,
            "parent": parent,
        },
        "kpis": kpi_report["kpis"],
        "omitted_kpis": kpi_report["omitted"],
        "datasets": datasets,
        "peers": peers,
        "children": children,
        "dataset_count": len(datasets),
    }
