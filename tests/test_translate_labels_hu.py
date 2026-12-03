"""scripts/translate-labels-hu.py on a synthetic DuckDB and a fake client (no API, no corpus)."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace as NS

import duckdb

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("tl", ROOT / "scripts" / "translate-labels-hu.py")
tl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tl)


def _db():
    c = duckdb.connect()
    c.execute("CREATE TABLE labels_i18n (nom_item_id INTEGER, label_ro VARCHAR, label_en VARCHAR)")
    c.execute("INSERT INTO labels_i18n VALUES (1,'  Total',NULL),(2,'Masculin',NULL)")
    c.execute("CREATE TABLE sdmx_codes (nom_item_id INTEGER, display_label_ro VARCHAR)")
    c.execute("INSERT INTO sdmx_codes VALUES (1,'  Total'),(2,'Masculin'),(9,'Doar în sdmx 2020')")   # 9: no labels_i18n row
    c.execute("CREATE TABLE matrices (matrix_code VARCHAR, lang VARCHAR, matrix_name VARCHAR, definitie VARCHAR)")
    c.execute("INSERT INTO matrices VALUES ('A','ro','Populație','Total populație')")
    return c


def test_sources_are_deduped_across_tables_and_include_sdmx_only_labels():
    raws = tl.collect_sources(_db(), None)
    cores = sorted({tl.split_ws(r)[1] for r in raws})
    assert cores == ["Doar în sdmx 2020", "Masculin", "Populație", "Total", "Total populație"]


def test_apply_writes_hu_with_source_flag_keeps_indentation_and_reviewed_rows():
    c = _db()
    cache = {tl.key("Total"): "Összesen", tl.key("Masculin"): "Férfi", tl.key("Doar în sdmx 2020"): "Csak sdmx 2020",
             tl.key("Populație"): "Népesség"}
    tl.apply(c, cache, False, None)
    assert c.execute("SELECT nom_item_id, label_hu, label_hu_source FROM labels_i18n ORDER BY 1").fetchall() == [
        (1, "  Összesen", "mt"), (2, "Férfi", "mt")]
    assert c.execute("SELECT nom_item_id, display_label_hu, hu_source FROM sdmx_codes ORDER BY 1").fetchall() == [
        (1, "  Összesen", "mt"), (2, "Férfi", "mt"), (9, "Csak sdmx 2020", "mt")]
    assert c.execute("SELECT matrix_name_hu FROM matrices").fetchone() == ("Népesség",)
    c.execute("UPDATE labels_i18n SET label_hu = 'Kézi', label_hu_source = 'reviewed' WHERE nom_item_id = 2")
    tl.apply(c, cache, False, None)
    assert c.execute("SELECT label_hu FROM labels_i18n WHERE nom_item_id = 2").fetchone() == ("Kézi",)


def test_refusal_and_max_tokens_leave_strings_uncached(tmp_path, capsys):
    group = ["Total", "Masculin"]
    replies = [NS(stop_reason="refusal", content=[]),
               NS(stop_reason="max_tokens", content=[NS(type="text", text="{}")]),
               NS(stop_reason="end_turn", content=[NS(type="text", text=json.dumps({"0": "Összesen", "1": "Férfi"}))])]
    client = NS(messages=NS(create=lambda **kw: replies.pop(0)))
    cache, path = {}, tmp_path / "cache.jsonl"
    for _ in range(3):
        tl.run_sync(client, "m", "sys", [group], cache, path)
        if not cache:
            assert "retried on the next run" in capsys.readouterr().out
    assert cache == {tl.key("Total"): "Összesen", tl.key("Masculin"): "Férfi"}
    assert len(path.read_text().splitlines()) == 2


GLOSSARY = json.loads((ROOT / "scripts" / "glossary-hu.json").read_text(encoding="utf-8"))


def test_time_and_region_rules_need_no_model():
    r = lambda s: tl.apply_rules(s, GLOSSARY)
    assert r("Anul 2008") == "2008. év"
    assert r("Trimestrul II 2020") == "2020. II. negyedév" and r("Trimestrul 3 2021") == "2021. III. negyedév"
    assert r("Semestrul I 2019") == "2019. I. félév"
    assert r("Luna ianuarie 2020") == "2020. január" and r("Martie 2021") == "2021. március"
    assert r("Nord-Est") == "Nord-Est" and r("NORD-EST") == "NORD-EST"
    assert r("Regiunea Sud-Vest Oltenia") == "Sud-Vest Oltenia régió" and r("Regiunea Centru") == "Centru régió"
    assert r("Macroregiunea doi") == "2. makrorégió" and r("MACROREGIUNEA UNU") == "1. MAKRORÉGIÓ"
    assert r("Total") is None and r("Anul 2008 (provizoriu)") is None and r("Vest nord") is None


def test_rules_are_cached_with_model_rule_and_beat_stale_model_output(tmp_path, monkeypatch):
    c = _db()
    c.execute("INSERT INTO labels_i18n VALUES (3,'Anul 2008',NULL)")
    db = tmp_path / "m.duckdb"
    c.execute(f"ATTACH '{db}' AS f"); c.execute("CREATE TABLE f.labels_i18n AS SELECT * FROM labels_i18n"); c.close()
    cache = tmp_path / "cache.jsonl"
    cache.write_text(json.dumps({"h": tl.key("Anul 2008"), "src": "Anul 2008", "hu": "2008 év", "model": "m"}) + "\n")
    tl.main(["--db", str(db), "--cache", str(cache), "--apply-only"])
    rows = [json.loads(x) for x in cache.read_text().splitlines()]
    assert rows[-1] == {"h": tl.key("Anul 2008"), "src": "Anul 2008", "hu": "2008. év", "model": "rule"}
    assert tl.load_cache(cache)[tl.key("Anul 2008")] == "2008. év"


def test_glossary_has_input_output_and_region_names():
    assert "ágazati kapcsolati mérleg" in GLOSSARY["terms"]["TABELUL INTRARI - IESIRI"]
    assert "Sud-Vest Oltenia" in GLOSSARY["keep_untranslated"]
    prompt = tl.system_prompt(GLOSSARY)
    assert "befektetés" in prompt and "Sud-Vest Oltenia" in prompt


def test_retranslate_glossary_drops_matching_cache_entries(tmp_path):
    path = tmp_path / "cache.jsonl"
    rows = [("TABELUL INTRARI - IESIRI", "x"), ("Altceva", "y"), ("Anul 2010", "z")]
    path.write_text("".join(json.dumps({"h": tl.key(s), "src": s, "hu": h, "model": "m"}) + "\n" for s, h in rows))
    cache = tl.load_cache(path)
    assert tl.drop_cached(path, cache, GLOSSARY, ["intrari - iesiri"]) == 2      # the term and the rule-covered label
    assert list(cache) == [tl.key("Altceva")]
    assert [json.loads(x)["src"] for x in path.read_text().splitlines()] == ["Altceva"]


def test_usage_line_reports_stop_reason_cache_tokens_and_running_total():
    msg = NS(stop_reason="end_turn", usage=NS(input_tokens=10, cache_creation_input_tokens=5, cache_read_input_tokens=0, output_tokens=7))
    total = {}
    tl.usage_line(msg, total)
    line = tl.usage_line(msg, total)
    assert "stop_reason=end_turn" in line and "cache_write=5" in line and "total[in=20 cache_write=10 cache_read=0 out=14]" in line

def test_year_labels_are_rendered_by_rule_without_the_model(tmp_path):
    db, cache = tmp_path / "m.duckdb", tmp_path / "cache.jsonl"
    c = duckdb.connect(str(db))
    c.execute("CREATE TABLE labels_i18n (nom_item_id INTEGER, label_ro VARCHAR, label_en VARCHAR)")
    c.execute("INSERT INTO labels_i18n VALUES (1,'Anul 2008',NULL),(2,' Anul 1990',NULL),(3,'Anul 2008 provizoriu',NULL)")
    c.close()
    assert tl.main(["--db", str(db), "--cache", str(cache), "--apply-only"]) == 0
    rows = [json.loads(line) for line in cache.read_text().splitlines()]
    assert {(r["src"], r["hu"], r["model"]) for r in rows} == {("Anul 2008", "2008. év", "rule"),
                                                               ("Anul 1990", "1990. év", "rule")}
    c = duckdb.connect(str(db))
    assert c.execute("SELECT nom_item_id, label_hu FROM labels_i18n ORDER BY 1").fetchall() == [
        (1, "2008. év"), (2, " 1990. év"), (3, None)]


def test_chunks_respect_the_character_cap_so_long_definitions_fit_the_output_budget():
    items = ["x" * 5000] * 7 + ["short"] * 3
    groups = tl.chunk(items, 150, tl.CHUNK_CHARS)
    assert sum(len(g) for g in groups) == len(items)
    assert all(sum(map(len, g)) <= tl.CHUNK_CHARS for g in groups)
    assert tl.CHUNK_CHARS / 3 * 1.15 < tl.MAX_OUT_TOKENS / 2   # estimated output stays well under the cap


def test_valid_accepts_hungarian_number_separators_but_not_changed_digits():
    assert tl.valid("la 100.000 locuitori", "100 000 lakosra")
    assert tl.valid("excl. diviz 10,11,12", "kivéve a 10, 11, 12. ágazatot")
    assert tl.valid("grosime de peste 0.2mm", "0,2 mm-nél vastagabb")
    assert not tl.valid("Anul 2008", "2009. év")
    assert not tl.valid("25-34 ani", "25 év")


def test_sdmx_code_whose_label_differs_from_labels_i18n_keeps_its_own_translation():
    c = duckdb.connect()
    c.execute("CREATE TABLE labels_i18n (nom_item_id INTEGER, label_ro VARCHAR, label_en VARCHAR)")
    c.execute("INSERT INTO labels_i18n VALUES (1,'Institutii financiare',NULL),(2,'Masculin',NULL)")
    c.execute("CREATE TABLE sdmx_codes (nom_item_id INTEGER, display_label_ro VARCHAR)")
    c.execute("INSERT INTO sdmx_codes VALUES (1,'Societati financiare'),(2,'Masculin')")
    cache = {tl.key("Institutii financiare"): "Pénzügyi intézmények", tl.key("Societati financiare"): "Pénzügyi vállalatok",
             tl.key("Masculin"): "Férfi"}
    tl.apply(c, cache, False, None)
    assert c.execute("SELECT nom_item_id, display_label_hu FROM sdmx_codes ORDER BY 1").fetchall() == [
        (1, "Pénzügyi vállalatok"), (2, "Férfi")]


def test_siruta_labels_are_kept_verbatim():
    assert tl.apply_rules("9538 ORAS INEU") == "9538 ORAS INEU"
    assert tl.apply_rules("22834 GLAVANESTI") == "22834 GLAVANESTI"
    assert tl.apply_rules("1000 lei si peste") is None and tl.apply_rules("2008") is None
    assert "never add or remove diacritics" in tl.system_prompt(GLOSSARY)


def test_a_reply_with_a_replacement_character_is_rejected_and_never_applied(tmp_path):
    # VPS 2026-12-04: one cached reply read "políroz\ufffd\ufffdshoz"; the generation audit refused it (damaged_text).
    assert not tl.valid("Pietre de moara pentru polizat", "políroz\ufffd\ufffdshoz")
    assert tl.valid("Text \ufffd deja stricat la INS", "\ufffd már sérült szöveg")      # the source has it too
    cache = tmp_path / "c.jsonl"
    cache.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in [
        {"h": "a", "src": "Pietre", "hu": "políroz\ufffd\ufffdshoz"},
        {"h": "b", "src": "Anul", "hu": "Év"}]) + "\n", encoding="utf-8")
    assert tl.load_cache(cache) == {"b": "Év"}
