"""Dataset listing, search, and detail API endpoints.

Thin wrappers around app/services/dataset_search.py and
app/services/dataset_meta.py — all logic lives in the service layer.
"""
from fastapi import APIRouter, Query, HTTPException
from app import langs
from app.db import get_conn
from app.config import DEFAULT_PAGE_SIZE
from app.services.dataset_search import search_datasets, get_related
from app.services.dataset_meta import get_dataset_meta

router = APIRouter()


@router.get("/datasets")
def list_datasets(
    q: str = Query(None, description="Search in dataset name"),
    context: str = Query(None, description="Filter by context_code"),
    ancestor: str = Query(None, description="Filter by ancestor code"),
    archetype: str = Query(None, description="Filter by archetype"),
    has_geo: bool = Query(None),
    granularity: str = Query(None, description="Filter by time_granularity: annual|monthly|quarterly"),
    has_gender: bool = Query(None),
    has_age: bool = Query(None),
    has_residence: bool = Query(None),
    dim: str = Query(None, description="Filter by dimension label"),
    lang: str = Query("ro", description="Language: ro|en|hu"),
    sort: str = Query("updated", description="Sort: updated|name|rows|dims|options"),
    limit: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    """List datasets with search and filters.

    4xx: 422 for limit outside 1..200 or a negative offset.
    """
    return search_datasets(
        q, context=context, ancestor=ancestor, archetype=archetype,
        has_geo=has_geo, granularity=granularity, has_gender=has_gender,
        has_age=has_age, has_residence=has_residence, dim=dim,
        lang=lang, sort=sort, limit=limit, offset=offset,
    )


@router.get("/search")
def search(
    q: str = Query(..., min_length=1, max_length=200, description="Question, indicator, place or code"),
    lang: str = Query("ro", pattern=langs.LANG_PATTERN),
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
):
    """Concept-first search (PA-02a): reviewed indicator concepts with their
    definition, actual coverage, parsed place/level/period and alternatives,
    then full-text results grouped by indicator family."""
    from app.services.concept_search import search as concept_search
    conn = get_conn()
    try:
        return concept_search(q, conn, lang=lang, limit=limit, offset=offset)
    finally:
        conn.close()


@router.get("/datasets/{matrix_code}/related")
def related_datasets(
    matrix_code: str,
    lang: str = Query("ro", description="Language: ro|en|hu"),
    limit: int = Query(5, ge=1, le=12),
):
    """Related datasets (dataset_relationships + split siblings) and tag chips.

    4xx: 404 unknown dataset; 422 limit outside 1..12.
    """
    conn = get_conn()
    try:
        known = conn.execute(
            "SELECT 1 FROM matrices WHERE matrix_code = ?", [matrix_code]).fetchone()
    finally:
        conn.close()
    if not known:
        raise HTTPException(404, f"Dataset {matrix_code} not found")
    return get_related(matrix_code, lang=lang, limit=limit)


@router.get("/datasets/{matrix_code}")
def get_dataset(matrix_code: str, lang: str = Query("ro", description="Language: ro|en|hu")):
    """Get full dataset metadata, dimensions, options, and chart config."""
    result = get_dataset_meta(matrix_code, lang)
    if result is None:
        raise HTTPException(404, f"Dataset {matrix_code} not found")
    return result
