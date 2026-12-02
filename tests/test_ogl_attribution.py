"""OGL-ROU-1.0: the approved attribution and "not official" texts, the same in Python and JS."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from app.services import attribution as att
from app.services.evidence import _attribution

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "app/static"
RO = ("Sursa: INS, TEMPO-Online, POP105A, actualizat 2026. Conține informații publice în baza "
      "Licenței pentru Guvernare Deschisă v1.0")
EN = ("Source: INS, TEMPO-Online, POP105A, updated 2026. Contains public information under the "
      "Open Government Licence v1.0 (Romania)")


def test_sentence_is_the_approved_text():
    assert att.sentence("POP105A", "2026-09-29") == RO
    assert att.sentence("POP105A", "2026-09-29", "en") == EN


def test_split_child_cites_the_ins_code_and_an_unknown_year_is_omitted():
    assert att.sentence("POP107D_varste_localitate", None).startswith(
        "Sursa: INS, TEMPO-Online, POP107D. Conține")
    assert att.tempo_url("POP107D_grupe", "en").endswith("&lang=en&ind=POP107D")


def test_bundle_citation_has_one_sentence_per_ins_matrix():
    out = _attribution([{"dataset": "POP105A_a", "source_updated": "2026-09-29"},
                        {"dataset": "POP105A_b", "source_updated": "2026-09-29"},
                        {"dataset": "TUR105D"}])
    assert out["citation"].startswith(RO + ". Sursa: INS, TEMPO-Online, TUR105D. Conține")
    assert out["citation"].count("Sursa:") == 2
    assert out["reuse_terms"] == "OGL-ROU-1.0" and out["reuse_terms_url"] == att.LICENCE_URL
    assert "ind=POP105A" in out["sources"][0]["url"]


def test_dataset_page_source_line_links_tempo_and_the_licence():
    from app.routers.pages import _source_line
    line = _source_line("POP105A_a", {"source_updated": "2026-09-29"}, "ro")
    assert "ind=POP105A" in line and f'href="{att.LICENCE_URL}"' in line
    assert "Sursa: INS, <a" in line and ", POP105A, actualizat 2026." in line


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_browser_sentences_match_python(tmp_path):
    chrome = (STATIC / "js/site-chrome.js").read_text()
    part = chrome[chrome.index("const LICENCE_URL"):chrome.index("/** The \"not an official INS site\"")]
    evidence = (STATIC / "js/engine/evidence.js").read_text()
    mirror = evidence[evidence.index("const LICENCE_URL"):evidence.index("\n}\n", evidence.index("function sentence")) + 3]
    cases = [["POP105A_a", "2026-09-29"], ["TUR105D", None]]
    script = tmp_path / "t.mjs"
    script.write_text(
        f"const chrome = (() => {{ {part}; return {{ insAttribution, insTempoUrl, LICENCE_URL }}; }})();\n"
        f"const bundle = (() => {{ {mirror}; return {{ sentence, tempoUrl, LICENCE_URL }}; }})();\n"
        f"console.log(JSON.stringify({json.dumps(cases)}.flatMap(([c, u]) => ['ro', 'en'].map(l => "
        "[chrome.insAttribution(c, u, l), bundle.sentence(c, u, l), chrome.insTempoUrl(c, l), bundle.tempoUrl(c, l)]))));\n")
    got = json.loads(subprocess.run(["node", str(script)], capture_output=True, text=True, check=True).stdout)
    want = [[att.sentence(c, u, l)] * 2 + [att.tempo_url(c, l)] * 2 for c, u in cases for l in ("ro", "en")]
    assert got == want


def test_every_page_loads_the_disclaimer_and_the_docs_carry_the_texts():
    for page in STATIC.glob("*.html"):
        assert "js/site-chrome.js" in page.read_text(), page.name
    chrome = (STATIC / "js/site-chrome.js").read_text()
    assert "Proiect independent; nu este un site oficial INS" in chrome
    assert "Independent project; not an official INS site" in chrome
    for text in (ROOT / "llms.txt", ROOT / "scripts/build-static.py"):
        s = text.read_text()
        assert att.LICENCE_URL in s and "Conține informații publice" in s, text.name


def test_mcp_instructions_ask_for_the_citation():
    from app.services.public_mcp import INSTRUCTIONS
    assert att.LICENCE_URL in INSTRUCTIONS
    assert "not an official INS site" in INSTRUCTIONS


# ------------------------------------------------------------------ which numbers are ours

@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_browser_marks_only_computed_values_and_carries_the_texts(tmp_path):
    chrome = (STATIC / "js/site-chrome.js").read_text()
    part = chrome[chrome.index("const DERIVED_TIP"):chrome.index("/** The \"not an official INS site\"")]
    cases = [{"method": "sum_partition"}, {"method": "weighted_mean"}, {"method": "unweighted_mean"},
             {"method": "sum_partition", "source_check": {"checked": False, "reason": "source_total_unchecked"}},
             {"method": "sum_partition", "source_check": {"source": "INS", "period": "2025"}},   # INS agrees
             {"method": "single_row"}, {"method": "aggregate_row"}, None]
    script = tmp_path / "t.mjs"
    script.write_text(f"{part}\nconsole.log(JSON.stringify([{json.dumps(cases)}.map(isComputedValue), DERIVED_LINE]));\n")
    marks, line = json.loads(subprocess.run(["node", str(script)], capture_output=True, text=True, check=True).stdout)
    assert marks == [True, True, True, True, False, False, False, False]
    for lang, full in att.DERIVED_LINE.items():           # the dataset page adds the clause on the table
        assert full.startswith(line[lang].split(" din datele")[0].split(" from INS data")[0].split(" az INS adataiból")[0])


def test_dataset_page_states_which_numbers_are_ours():
    from app.routers.pages import _source_line
    assert att.DERIVED_LINE["ro"] in _source_line("POP105A", {}, "ro")
    assert "the table values are those that INS publishes" in _source_line("POP105A", {}, "en")


def test_dataset_page_js_derived_line_matches_python():
    """dataset-v2.js renders the line itself on the static site (no server block): same words as Python."""
    js = (STATIC / "js/dashboard-v2.js").read_text()
    for lang in ("ro", "en"):
        assert att.DERIVED_LINE[lang] in js.replace("'\n                + '", ""), lang
