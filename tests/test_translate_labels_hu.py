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
