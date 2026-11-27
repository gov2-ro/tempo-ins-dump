"""Exact locality matching in discovery (backlog, 2026-11-27).

Discovery matched a locality name by substring and applied the filter when one value matched, even when
that value had another type ("comuna Cluj" became MUNICIPIUL CLUJ-NAPOCA). Now only an exact name of the
cue's type is applied; a near match or several exact matches are offered as a value lookup.
"""
import pytest

from app.services.tools import intent as I
from app.services.tools.discovery import _locality_outcome, _locality_parts


@pytest.mark.parametrize("folded, name, types", [
    ("populatia municipiului cluj napoca in 2023", "cluj napoca", ("municipiu",)),
    ("populatia orasului lipova", "lipova", ("municipiu", "oras")),
    ("populatia comunei apahida in 2023", "apahida", ("comuna",)),
    ("populatia localitatii lipova", "lipova", None),
    ("population of the city of timisoara in 2023", "timisoara", ("municipiu", "oras")),
    ("population of the commune of apahida", "apahida", ("comuna",)),
    ("population of the village of x", "x", None),
    ("populatia judetului cluj", None, None),
])
def test_the_cue_gives_the_name_and_the_types(folded, name, types):
    assert I.locality_cue(folded) == (name, types)
    assert I.locality_name(folded) == name


@pytest.mark.parametrize("value, parts", [
    ("54975 MUNICIPIUL CLUJ-NAPOCA", ("municipiu", "cluj napoca")),
    ("143851 ORAS OCNA SIBIULUI", ("oras", "ocna sibiului")),
    ("23207 LIPOVA", ("comuna", "lipova")),
    ("29001 C.A. ROSETTI", ("comuna", "c a rosetti")),
])
def test_a_value_splits_into_type_and_name(value, parts):
    assert _locality_parts(value) == parts


VALUES = ["54975 MUNICIPIUL CLUJ-NAPOCA", "9574 ORAS LIPOVA", "23207 LIPOVA", "55259 MUNICIPIUL TURDA",
          "91688 TURDAS", "1 BUDESTI", "2 BUDESTI"]


class _Ctx:
    conn = None


@pytest.fixture
def outcome(monkeypatch):
    from app.services.tools import discovery as D
    from app.services.concept_search import fold

    def values(ctx, code, column, q=None, limit=500):
        hit = [v for v in VALUES if not q or fold(q) in fold(v)][:limit] if column == "REF_AREA_2" else []
        return {"values": hit, "total": len(hit)}
    monkeypatch.setattr(D, "_values", values)
    monkeypatch.setattr(D, "_call", lambda tool, **a: {"tool": tool, "arguments": a})
    actx = {"dimensions": [{"dim_column_name": "REF_AREA"}, {"dim_column_name": "REF_AREA_2"}]}
    return lambda name, types: _locality_outcome(_Ctx(), "X", actx, {"value": name, "types": types})


@pytest.mark.parametrize("name, types, expected", [
    ("lipova", ("comuna",), {"filter": ("REF_AREA_2", "23207 LIPOVA")}),
    ("lipova", ("municipiu", "oras"), {"filter": ("REF_AREA_2", "9574 ORAS LIPOVA")}),
    ("lipova", None, "lookup"),                                   # both types match exactly
    ("cluj", ("comuna",), "lookup"),                              # was a filter on CLUJ-NAPOCA
    ("cluj napoca", ("municipiu",), {"filter": ("REF_AREA_2", "54975 MUNICIPIUL CLUJ-NAPOCA")}),
    ("turda", ("municipiu", "oras"), {"filter": ("REF_AREA_2", "55259 MUNICIPIUL TURDA")}),
    ("budesti", ("comuna",), "lookup"),                            # one name in two counties
    ("narnia", None, None),
])
def test_only_an_exact_name_of_the_cue_type_is_applied(outcome, name, types, expected):
    got = outcome(name, types)
    if expected == "lookup":
        assert set(got) == {"lookup"} and got["lookup"][1]["arguments"]["query"] == name
    else:
        assert got == expected
