"""The generic population default is not put in front of a question that names another concept.

"populatia scolara" (pupils_by_education_level) contains the generic word "populatia". The plan put
"populatia rezidenta" in front of it, and that alias tied with "populatia scolara" (2 words, both RO)
and won on length, so discovery ranked resident_population first (found re-pinning, 2026-11-27).
"""
import pytest

from app.services import concept_search as cs
from app.services.tools import discovery_policy as P
from app.services.tools import intent as I

BY_ID = {c["id"]: c for c in cs.load_concepts()}


def plan(q, lang):
    return P.plan(I.interpret(q), q, BY_ID, lang)


@pytest.mark.parametrize("q, lang", [("populatia scolara 2023", "ro"), ("populatia scolara pe judete", "ro"),
                                     ("school population 2023", "en")])
def test_a_question_naming_another_concept_gets_no_population_default(q, lang):
    out = plan(q, lang)
    assert out.assumed is None and out.query == q
    assert cs.match_concepts(cs.fold(out.query), lang)[0]["concept"]["id"] == "pupils_by_education_level"


@pytest.mark.parametrize("q, lang", [("populatia Cluj 2024", "ro"), ("populatie", "ro"),
                                     ("population of Romania 2025", "en")])
def test_a_generic_population_question_still_gets_the_disclosed_default(q, lang):
    out = plan(q, lang)
    assert out.assumed == "resident_population" and out.query.startswith("populatia rezidenta ")


def test_a_named_population_definition_is_still_respected():
    out = plan("populatia dupa domiciliu Cluj 2024", "ro")
    assert out.assumed is None and "rezidenta" not in out.query
