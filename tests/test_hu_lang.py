"""Hungarian as a third language: registry, Romanian fallback, API acceptance (synthetic, no corpus)."""
import json
import re
import string
from pathlib import Path

import duckdb
import pytest

from app import langs
from app.services import insights
from app.services.tools import messages as M
from app.services.tools.messages_hu import TEXT_HU

ROOT = Path(__file__).resolve().parent.parent


def test_registry_lists_ro_en_hu_with_ro_default():
    assert langs.SUPPORTED_LANGS == ("ro", "en", "hu")
    assert langs.DEFAULT_LANG == langs.FALLBACK_LANG == "ro"
    assert langs.norm("hu") == "hu" and langs.norm("fr") == "ro" and langs.norm(None) == "ro"
    assert re.match(langs.LANG_PATTERN, "hu") and not re.match(langs.LANG_PATTERN, "de")
    assert langs.pick({"ro": "a", "en": "b"}, "hu") == "a"      # missing hu -> Romanian, never English


def test_js_registry_matches_python():
    js = (ROOT / "app/static/js/langs.js").read_text(encoding="utf-8")
    listed = re.search(r"SUPPORTED_LANGS\s*=\s*\[([^\]]*)\]", js).group(1)
    assert tuple(re.findall(r"'(\w+)'", listed)) == langs.SUPPORTED_LANGS


def _db(with_hu):
    c = duckdb.connect()
    c.execute("CREATE TABLE matrices (matrix_code VARCHAR, matrix_name VARCHAR, matrix_name_en VARCHAR"
              + (", matrix_name_hu VARCHAR" if with_hu else "") + ")")
    return c


def test_sql_text_falls_back_to_romanian():
    assert langs.sql_text(_db(False), "matrices", "matrix_name", "hu", "m") == "m.matrix_name"      # unmigrated corpus
    assert langs.sql_text(_db(True), "matrices", "matrix_name", "hu", "m") == "COALESCE(m.matrix_name_hu, m.matrix_name)"
    assert langs.sql_text(_db(True), "matrices", "matrix_name", "en", "m") == "COALESCE(m.matrix_name_en, m.matrix_name)"
    assert langs.sql_text(_db(True), "matrices", "matrix_name", "ro", "m") == "m.matrix_name"
    c = _db(True)
    c.execute("INSERT INTO matrices VALUES ('A','Populatie','Population','Népesség'), ('B','Doar RO','Only EN',NULL)")
    sql = langs.sql_text(c, "matrices", "matrix_name", "hu")
    assert [r[0] for r in c.execute(f"SELECT {sql} FROM matrices ORDER BY matrix_code").fetchall()] == ["Népesség", "Doar RO"]


def test_hu_messages_fall_back_per_key_and_keep_placeholders():
    assert M.t("hu", "registry.not_object") == TEXT_HU["registry.not_object"]
    assert set(TEXT_HU) == set(M.TEXT["ro"])                  # complete: no key reads Romanian any more
    assert M.tx("hu")["registry.not_object"] == TEXT_HU["registry.not_object"]
    fields = lambda s: sorted(f for _, f, _, _ in string.Formatter().parse(s) if f)
    for key, text in TEXT_HU.items():
        assert key in M.TEXT["ro"], key
        assert fields(text) == fields(M.TEXT["ro"][key]), key
    assert M.t("xx", "registry.not_object") == M.t("ro", "registry.not_object")      # unknown lang: Romanian


def test_insights_templates_and_numbers_for_hu():
    ro_keys = set(insights.T["ro"])
    assert set(insights.T["hu"]) == ro_keys
    for k, v in insights.T["ro"].items():
        if isinstance(v, str):
            fields = lambda s: sorted(f for _, f, _, _ in string.Formatter().parse(s) if f)
            assert fields(insights.T["hu"][k]) == fields(v), k
    assert insights._fmt(1234567, "hu") == "1 234 567"
    assert insights._fmt(12.5, "ro") == "12,5" and insights._fmt(12.5, "en") == "12.5" and insights._fmt(12.5, "hu") == "12,5"


def test_api_routes_accept_hu_and_reject_unknown():
    from fastapi.testclient import TestClient
    from app.main import app
    c = TestClient(app, raise_server_exceptions=False)
    # validation happens before any DB work, so an unknown lang is a 422 and hu is not
    for path in ("/api/search", "/api/recipes"):
        r_hu, r_bad = c.get(path, params={"q": "x", "lang": "hu"}), c.get(path, params={"q": "x", "lang": "xx"})
        assert r_bad.status_code == 422
        assert r_hu.status_code != 422
    r = c.post("/api/ask", json={"question": "x", "lang": "hu"})
    assert r.status_code != 422
    assert c.post("/api/ask", json={"question": "x", "lang": "xx"}).status_code == 422


def test_i18n_rebuild_and_sdmx_codes_keep_the_hungarian_labels(tmp_path, monkeypatch):
    """build-i18n-dictionary recreates labels_i18n every week: label_hu must survive, and reach sdmx_codes."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("bid", ROOT / "scripts" / "build-i18n-dictionary.py")
    bid = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bid)
    monkeypatch.setattr(bid, "EN_METAS_DIR", tmp_path)          # no EN metadata files: only RO labels
    c = duckdb.connect()
    c.execute("CREATE TABLE dimension_options (nom_item_id INTEGER, option_label VARCHAR)")
    c.execute("INSERT INTO dimension_options VALUES (1,'Total'),(2,'Masculin')")
    c.execute("CREATE TABLE dimension_options_parsed (nom_item_id INTEGER, dim_type VARCHAR)")
    c.execute("CREATE TABLE labels_i18n (nom_item_id INTEGER PRIMARY KEY, label_ro VARCHAR, label_en VARCHAR, "
              "dim_type VARCHAR, label_hu VARCHAR, label_hu_source VARCHAR)")
    c.execute("INSERT INTO labels_i18n VALUES (1,'Total',NULL,NULL,'Összesen','mt'),(2,'Masculin',NULL,NULL,NULL,NULL)")
    c.execute("CREATE TABLE sdmx_codes (nom_item_id INTEGER PRIMARY KEY, dim_type VARCHAR, sdmx_value VARCHAR, "
              "display_label_ro VARCHAR, display_label_en VARCHAR, standard_code VARCHAR, source VARCHAR)")
    c.execute("INSERT INTO sdmx_codes VALUES (1,'x','T','Total',NULL,NULL,'parsed')")
    bid.build_labels_i18n(c)
    assert c.execute("SELECT label_hu, label_hu_source FROM labels_i18n WHERE nom_item_id = 1").fetchone() == ("Összesen", "mt")
    assert c.execute("SELECT label_hu FROM labels_i18n WHERE nom_item_id = 2").fetchone() == (None,)
    bid.populate_sdmx_display_label_en(c)
    assert c.execute("SELECT display_label_hu, hu_source FROM sdmx_codes").fetchall() == [("Összesen", "mt")]
    # stage 11 inserts by column name, so the extra *_hu columns do not break it
    c.execute("INSERT INTO sdmx_codes (nom_item_id, dim_type, sdmx_value, display_label_ro, display_label_en, "
              "standard_code, source) VALUES (3,'x','F','Feminin',NULL,NULL,'parsed')")
    src = (ROOT / "11-build-sdmx-codes.py").read_text()
    assert "INTO sdmx_codes (nom_item_id" in src and "INTO sdmx_codes VALUES" not in src


def test_glossary_json_matches_the_review_table():
    glossary = json.loads((ROOT / "scripts" / "glossary-hu.json").read_text(encoding="utf-8"))["terms"]
    rows = [[c.strip() for c in line.strip("|\n").split("|")] for line in
            (ROOT / "docs" / "i18n" / "hu-glossary-review.md").read_text(encoding="utf-8").splitlines()
            if line.startswith("| ") and not line.startswith("| Romanian")]
    assert len(rows) >= 50
    for ro, hu, *_ in rows:
        if ro in glossary:
            assert hu.split(" / ")[0].split(" (")[0] == glossary[ro], ro
