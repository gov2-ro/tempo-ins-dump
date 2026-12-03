#!/usr/bin/env python
"""Fill the Hungarian (`*_hu`) metadata columns from the Romanian source text with an LLM.

INS publishes no Hungarian, so these are machine translations. What it writes (only these
columns, additive `ALTER TABLE ... ADD COLUMN IF NOT EXISTS`; nothing is dropped or recreated):

  labels_i18n.label_hu          <- label_ro              (+ label_hu_source)
  sdmx_codes.display_label_hu   <- via labels_i18n, else its own display_label_ro (+ hu_source)
  matrices.matrix_name_hu       <- matrix_name           (+ hu_source)
  matrices.definitie_hu         <- definitie
  contexts.context_name_hu      <- context_name          (+ hu_source)

`*_source = 'mt'` marks a machine translation (a reviewer sets 'reviewed'; such rows are never
overwritten without --force). Serving code reads `*_hu` and falls back to Romanian.

How it works: collect the distinct source strings (most repeat across matrices), strip their
leading/trailing whitespace (INS encodes hierarchy with leading-space indentation; it is
re-applied from the source, never taken from the model), skip strings already in the JSONL
cache (keyed by sha1 of the stripped string) and send the rest in chunks of ~150 as strict
JSON {id: text} -> {id: translation}. The glossary (scripts/glossary-hu.json) goes in the system
prompt, cached. Replies are validated (same ids, no empty, digits unchanged); failures stay
uncached and are retried on the next run. The cache makes every run resumable.

  python scripts/translate-labels-hu.py --db /path/COPY-of-metadata.duckdb --dry-run
  python scripts/translate-labels-hu.py --db COPY.duckdb --batch      # Message Batches, 50% cheaper
  python scripts/translate-labels-hu.py --db COPY.duckdb --batch --resume   # collect a submitted batch
  python scripts/translate-labels-hu.py --db COPY.duckdb              # synchronous
Needs ANTHROPIC_API_KEY and `pip install anthropic` (not for --dry-run / --apply-only).
Work on a COPY of metadata.duckdb; default --db is the live corpus and is refused without --live.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "data" / "corpus" / "metadata.duckdb"
DEFAULT_CACHE = ROOT / "data" / "i18n" / "hu-cache.jsonl"
DEFAULT_GLOSSARY = Path(__file__).with_name("glossary-hu.json")
DEFAULT_MODEL = "claude-sonnet-5-5"
CHARS_PER_TOKEN = 3.0            # Romanian/Hungarian text with digits; a rough estimate, not a tokenizer
PROMPT_OVERHEAD_TOKENS = 700     # system prompt + glossary per request (cached after the first)
MAX_OUT_TOKENS = 16000
# Source characters per request. Hungarian output runs ~chars/3 * 1.15 tokens plus JSON framing and
# (low-effort) thinking, all inside MAX_OUT_TOKENS: 40,000 chars hit the cap on chunks of long definitions
# (stop_reason=max_tokens, whole chunk lost). 12,000 keeps a chunk near 5-6k output tokens.
CHUNK_CHARS = 12000

# (table, source column, target column, source-flag column, lang filter column or None)
SOURCES = [
    ("labels_i18n", "label_ro", "label_hu", "label_hu_source", None),
    ("matrices", "matrix_name", "matrix_name_hu", "hu_source", "lang"),
    ("matrices", "definitie", "definitie_hu", None, "lang"),
    ("contexts", "context_name", "context_name_hu", "hu_source", "lang"),
    # option labels that have no labels_i18n row (it is built from the metadata JSONs): translated in place
    ("sdmx_codes", "display_label_ro", "display_label_hu", "hu_source", None),
]
# Digit groups must survive translation; separators may change (Hungarian writes 100 000 for 100.000,
# 0,2 for 0.2 and "10, 11, 12" for "10,11,12"), so only the groups are compared.
_NUM = re.compile(r"\d+")


def split_ws(s: str) -> tuple[str, str, str]:
    core = s.strip()
    i = s.find(core) if core else 0
    return s[:i], core, s[i + len(core):]


def key(core: str) -> str:
    return hashlib.sha1(core.encode("utf-8")).hexdigest()


def load_cache(path: Path) -> dict:
    cache = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
                if damaged(r.get("src") or "", r["hu"]):
                    continue        # never applied; the next translation run retries it
                cache[r["h"]] = r["hu"]
            except (ValueError, KeyError, TypeError):
                continue
    return cache


def append_cache(path: Path, rows: list[tuple[str, str, str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for h, src, hu, model in rows:
            f.write(json.dumps({"h": h, "src": src, "hu": hu, "model": model}, ensure_ascii=False) + "\n")


def damaged(src: str, hu: str) -> bool:
    """A replacement character (U+FFFD) the source does not have: the reply was decoded lossily."""
    return "\ufffd" in hu and "\ufffd" not in src


def valid(src: str, hu) -> bool:
    """A usable translation: non-empty, undamaged text whose digits match the source's."""
    return (isinstance(hu, str) and bool(hu.strip()) and not damaged(src, hu)
            and sorted(_NUM.findall(src)) == sorted(_NUM.findall(hu)))


def has_col(conn, table, col) -> bool:
    return bool(conn.execute("SELECT 1 FROM information_schema.columns WHERE table_name=? AND column_name=?",
                             [table, col]).fetchone())


def collect_sources(conn, matrices: list[str] | None) -> list[str]:
    """Distinct raw source strings (with their whitespace) that still lack a Hungarian text."""
    found: set[str] = set()
    for table, src, dst, _flag, langcol in SOURCES:
        if not has_col(conn, table, src):
            continue
        where = [f"{src} IS NOT NULL", f"trim({src}) <> ''"]
        params: list = []
        if langcol and has_col(conn, table, langcol):
            where.append(f"{langcol} = 'ro'")
        if matrices:
            marks = ",".join("?" * len(matrices))
            if table == "matrices":
                where.append(f"matrix_code IN ({marks})")
                params += matrices
            elif table in ("labels_i18n", "sdmx_codes"):
                where.append(f"nom_item_id IN (SELECT o.nom_item_id FROM dimension_options o JOIN dimensions d "
                             f"ON d.dimension_id = o.dimension_id WHERE d.matrix_code IN ({marks}))")
                params += matrices
            else:
                where.append(f"context_code IN (SELECT context_code FROM matrices WHERE matrix_code IN ({marks}))")
                params += matrices
        sql = f"SELECT DISTINCT {src} FROM {table} WHERE " + " AND ".join(where)
        found.update(r[0] for r in conn.execute(sql, params).fetchall())
    return sorted(found)


_ROMAN = {"i": 1, "ii": 2, "iii": 3, "iv": 4}
_MONTHS = {"ianuarie": "január", "februarie": "február", "martie": "március", "aprilie": "április", "mai": "május",
           "iunie": "június", "iulie": "július", "august": "augusztus", "septembrie": "szeptember",
           "octombrie": "október", "noiembrie": "november", "decembrie": "december"}
_MACRO = {"unu": 1, "doi": 2, "trei": 3, "patru": 4}


def _fold(t: str) -> str:
    return t.lower().translate(str.maketrans("ăâîșțşţ", "aaistst"))


_SIRUTA = re.compile(r"\d{4,6} [A-ZĂÂÎȘȚŞŢ][A-ZĂÂÎȘȚŞŢ .'-]*")


def apply_rules(core: str, glossary: dict | None = None) -> str | None:
    """A deterministic Hungarian text for labels that need no model (or None): time labels in ordinal-dot form
    ("Anul 2008" -> "2008. év", "Trimestrul II 2020" -> "2020. II. negyedév", "Luna ianuarie 2020" -> "2020. január"),
    and the development regions, which keep their Romanian official names ("Regiunea Nord-Est" -> "Nord-Est régió")."""
    if _SIRUTA.fullmatch(core):      # "9538 ORAS INEU": a SIRUTA code + official name is an identifier, kept as is
        return core
    f = _fold(core)
    m = re.fullmatch(r"anul (\d{4})", f)
    if m:
        return f"{m.group(1)}. év"
    m = re.fullmatch(r"(?:trimestrul|trim\.?) (i{1,3}|iv|[1-4]) (\d{4})", f)
    if m:
        q = m.group(1)
        return f"{m.group(2)}. {['I', 'II', 'III', 'IV'][(_ROMAN.get(q) or int(q)) - 1]}. negyedév"
    m = re.fullmatch(r"semestrul (i{1,2}|[12]) (\d{4})", f)
    if m:
        h = m.group(1)
        return f"{m.group(2)}. {['I', 'II'][(_ROMAN.get(h) or int(h)) - 1]}. félév"
    m = re.fullmatch(r"(?:luna )?([a-z]+) (\d{4})", f)
    if m and m.group(1) in _MONTHS:
        return f"{m.group(2)}. {_MONTHS[m.group(1)]}"
    m = re.fullmatch(r"macroregiunea (unu|doi|trei|patru)", f)
    if m:
        out = f"{_MACRO[m.group(1)]}. makrorégió"
        return out.upper() if core.isupper() else out
    regions = {_fold(r): r for r in (glossary or {}).get("development_regions", [])}
    m = re.fullmatch(r"(?:regiunea(?: de dezvoltare)? )?([a-z\- ]+)", f)
    if m and m.group(1).strip() in regions:
        name = regions[m.group(1).strip()]
        has_prefix = f.startswith("regiunea")
        name = name.upper() if core.isupper() else name
        return f"{name} régió" if has_prefix else name
    return None


def glossary_hits(src: str, glossary: dict, terms: list[str] | None = None) -> bool:
    """True when `src` contains a glossary term (all terms when `terms` is None) as whole words."""
    f = _fold(src)
    keys = terms if terms is not None else [*glossary.get("terms", {}), *glossary.get("development_regions", [])]
    return any(re.search(r"(?<!\w)" + re.escape(_fold(k)) + r"(?!\w)", f) for k in keys if k)


def drop_cached(path: Path, cache: dict, glossary: dict, terms: list[str] | None) -> int:
    """--retranslate-glossary: forget cached translations whose source matches a glossary term (or a rule),
    in memory and in the JSONL file, so the next run translates them again."""
    if not path.exists():
        return 0
    keep, dropped = [], 0
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if glossary_hits(r.get("src", ""), glossary, terms) or apply_rules(r.get("src", ""), glossary) is not None:
            dropped += 1
            cache.pop(r.get("h"), None)
        else:
            keep.append(line)
    tmp = path.with_suffix(".tmp")
    tmp.write_text("\n".join(keep) + ("\n" if keep else ""), encoding="utf-8")
    tmp.replace(path)
    return dropped


def system_prompt(glossary: dict) -> str:
    terms = "\n".join(f"  {k} => {v}" for k, v in glossary.get("terms", {}).items())
    counties = ", ".join(f"{k} ({v})" for k, v in glossary.get("counties", {}).items())
    keep = ", ".join(glossary.get("keep_untranslated", []))
    return (
        "You translate Romanian official-statistics labels (Romania's INS TEMPO database) into Hungarian, "
        "using the terminology of Hungarian official statistics (KSH): megye for judet, regio, lakonepesseg, "
        "etc.\n"
        "Input: a JSON object {id: romanian_text}. Output: ONLY a JSON object {id: hungarian_text} with exactly "
        "the same ids; no commentary, no code fences.\n"
        "Rules:\n"
        "- Keep numbers, years, units, percent signs, codes, abbreviations, punctuation and separators such as "
        "' - ' exactly as in the source; translate only the words. A trailing 'total' becomes 'osszesen' "
        "(with the Hungarian accents: összesen).\n"
        "- Names of places and counties stay exactly as written in the source (same spelling; never add or remove diacritics); do not "
        "translate or transliterate them. Hungarian county names below are for your reference only.\n"
        f"- Leave these tokens untouched: {keep}.\n"
        "- The development regions (" + ", ".join(glossary.get("development_regions", [])) + ") keep their Romanian "
        "names everywhere, also inside longer phrases; only the word 'Regiunea' becomes 'régió' after the name.\n"
        "- In input-output tables 'intrări' means inputs: never 'befektetés' (investment).\n"
        "- A Hungarian ordinal number takes a dot (2008. év, 3. negyedév).\n"
        "- Long texts (definitions) keep their sentence structure; do not summarise.\n"
        "- Use these fixed renderings when the term occurs:\n"
        f"{terms}\n"
        f"- Hungarian county names (reference, do not substitute): {counties}\n")


def chunk(items: list[str], max_items: int, max_chars: int) -> list[list[str]]:
    out, cur, size = [], [], 0
    for s in items:
        if cur and (len(cur) >= max_items or size + len(s) > max_chars):
            out.append(cur)
            cur, size = [], 0
        cur.append(s)
        size += len(s)
    if cur:
        out.append(cur)
    return out


def request_params(model: str, system: str, group: list[str]) -> dict:
    payload = json.dumps({str(i): s for i, s in enumerate(group)}, ensure_ascii=False)
    # Translation needs no deep reasoning: low effort keeps (billed) thinking tokens down
    # on models where thinking is always on (Sonnet 5.5 / Opus 5.5 reject disabling it).
    return {"model": model, "max_tokens": MAX_OUT_TOKENS, "output_config": {"effort": "low"},
            "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": payload}]}


def parse_reply(text: str, group: list[str]):
    """{src: hu} for the valid entries of one reply (an invalid or missing one is left out)."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        data = json.loads(text)
    except ValueError:
        return {}
    if not isinstance(data, dict):
        return {}
    return {s: data[str(i)].strip() for i, s in enumerate(group) if valid(s, data.get(str(i)))}


def estimate(cores: list[str], price_in: float, price_out: float, batch: bool) -> dict:
    chars = sum(len(c) for c in cores)
    n_req = len(chunk(cores, 150, CHUNK_CHARS))
    tin = chars / CHARS_PER_TOKEN + n_req * PROMPT_OVERHEAD_TOKENS
    tout = chars / CHARS_PER_TOKEN * 1.15          # Hungarian runs ~15% longer; plus JSON framing
    tout += len(cores) * 8
    cost = (tin * price_in + tout * price_out) / 1e6 * (0.5 if batch else 1.0)
    return {"unique_strings": len(cores), "chars": chars, "requests": n_req,
            "est_input_tokens": int(tin), "est_output_tokens": int(tout), "est_usd": round(cost, 2)}


def reply_text(msg, tag: str) -> str | None:
    """The text of a reply, or None (logged, strings left uncached for a rerun) when the model stopped early."""
    if msg.stop_reason in ("refusal", "max_tokens"):
        print(f"  {tag}: stop_reason={msg.stop_reason}; its strings stay uncached and are retried on the next run", flush=True)
        return None
    return "".join(b.text for b in msg.content if b.type == "text")


def usage_line(msg, total: dict) -> str:
    """One line of stop_reason and token usage (input, cache write, cache read, output) plus the running total."""
    u = getattr(msg, "usage", None)
    parts = {"in": getattr(u, "input_tokens", 0) or 0, "cache_write": getattr(u, "cache_creation_input_tokens", 0) or 0,
             "cache_read": getattr(u, "cache_read_input_tokens", 0) or 0, "out": getattr(u, "output_tokens", 0) or 0}
    for k, v in parts.items():
        total[k] = total.get(k, 0) + v
    now = " ".join(f"{k}={v}" for k, v in parts.items())
    run = " ".join(f"{k}={v}" for k, v in total.items())
    return f"stop_reason={msg.stop_reason} usage[{now}] total[{run}]"


def run_sync(client, model, system, groups, cache, cache_path) -> int:
    done = 0
    total: dict = {}
    for n, g in enumerate(groups, 1):
        msg = client.messages.create(**request_params(model, system, g))
        print(f"  request {n}/{len(groups)}: {usage_line(msg, total)}", flush=True)
        text = reply_text(msg, f"chunk {n}")
        got = parse_reply(text, g) if text is not None else {}
        append_cache(cache_path, [(key(s), s, hu, model) for s, hu in got.items()])
        cache.update({key(s): hu for s, hu in got.items()})
        done += len(got)
        print(f"  chunk {n}/{len(groups)}: {len(got)}/{len(g)} accepted", flush=True)
    return done


def run_batch(client, model, system, groups, cache, cache_path, state_path: Path, resume: bool) -> int:
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    if not (resume and state.get("batch_id")):
        batch = client.messages.batches.create(requests=[
            {"custom_id": f"c{i}", "params": request_params(model, system, g)} for i, g in enumerate(groups)])
        state = {"batch_id": batch.id, "groups": groups}
        state_path.write_text(json.dumps(state, ensure_ascii=False))
        print(f"  submitted batch {batch.id} ({len(groups)} requests)", flush=True)
    groups = state["groups"]
    while True:
        b = client.messages.batches.retrieve(state["batch_id"])
        if b.processing_status == "ended":
            break
        print(f"  batch {b.id}: {b.processing_status}, waiting", flush=True)
        time.sleep(60)
    done = 0
    for r in client.messages.batches.results(state["batch_id"]):
        if r.result.type != "succeeded":
            print(f"  {r.custom_id}: {r.result.type}", flush=True)
            continue
        g = groups[int(r.custom_id[1:])]
        text = reply_text(r.result.message, r.custom_id)
        got = parse_reply(text, g) if text is not None else {}
        append_cache(cache_path, [(key(s), s, hu, model) for s, hu in got.items()])
        cache.update({key(s): hu for s, hu in got.items()})
        done += len(got)
    state_path.unlink(missing_ok=True)
    return done


def apply(conn, cache: dict, force: bool, matrices) -> dict:
    """Write cached translations into the *_hu columns (raw source -> hu with its own whitespace)."""
    counts = {}
    for table, src, dst, flag, langcol in SOURCES:
        if not has_col(conn, table, src):
            continue
        conn.execute(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {dst} VARCHAR")
        if flag:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {flag} VARCHAR")
        raws = [r[0] for r in conn.execute(f"SELECT DISTINCT {src} FROM {table} WHERE {src} IS NOT NULL").fetchall()]
        rows = []
        for raw in raws:
            pre, core, post = split_ws(raw)
            if core and key(core) in cache:
                rows.append((raw, pre + cache[key(core)] + post))
        if not rows:
            continue
        conn.execute("CREATE OR REPLACE TEMP TABLE _hu_tr (src VARCHAR, hu VARCHAR)")
        conn.executemany("INSERT INTO _hu_tr VALUES (?, ?)", rows)
        # never overwrite a reviewed row (flag other than 'mt') without --force
        guard = "" if force else (f"AND ({dst} IS NULL OR {flag} = 'mt')" if flag else f"AND {dst} IS NULL")
        sets = f"{dst} = t.hu" + (f", {flag} = 'mt'" if flag else "")
        conn.execute(f"UPDATE {table} SET {sets} FROM _hu_tr t WHERE {table}.{src} = t.src {guard}")
        counts[f"{table}.{dst}"] = conn.execute(f"SELECT COUNT(*) FROM {table} WHERE {dst} IS NOT NULL").fetchone()[0]
    if has_col(conn, "sdmx_codes", "nom_item_id") and has_col(conn, "labels_i18n", "label_hu"):
        conn.execute("ALTER TABLE sdmx_codes ADD COLUMN IF NOT EXISTS display_label_hu VARCHAR")
        conn.execute("ALTER TABLE sdmx_codes ADD COLUMN IF NOT EXISTS hu_source VARCHAR")
        # Copy only where both rows carry the same Romanian text: some codes show a label that differs from the
        # labels_i18n row of the same nom_item_id ("Societati financiare" vs "Institutii financiare"); those keep
        # the translation of their own label, written in place above.
        conn.execute("UPDATE sdmx_codes SET display_label_hu = l.label_hu, hu_source = l.label_hu_source "
                     "FROM labels_i18n l WHERE l.nom_item_id = sdmx_codes.nom_item_id AND l.label_hu IS NOT NULL "
                     "AND l.label_ro = sdmx_codes.display_label_ro")
        counts["sdmx_codes.display_label_hu"] = conn.execute(
            "SELECT COUNT(*) FROM sdmx_codes WHERE display_label_hu IS NOT NULL").fetchone()[0]
    return counts


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", type=Path, default=DEFAULT_DB, help="metadata.duckdb (use a COPY)")
    ap.add_argument("--live", action="store_true", help="allow writing the default corpus DB")
    ap.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    ap.add_argument("--glossary", type=Path, default=DEFAULT_GLOSSARY)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--matrix", help="comma-separated matrix codes (names, definitions, their labels)")
    ap.add_argument("--limit", type=int, help="translate at most N new unique strings")
    ap.add_argument("--chunk-size", type=int, default=150, help="strings per request")
    ap.add_argument("--chunk-chars", type=int, default=CHUNK_CHARS, help="max source characters per request")
    ap.add_argument("--batch", action="store_true", help="Message Batches API (50%% cheaper, asynchronous)")
    ap.add_argument("--resume", action="store_true", help="with --batch: collect the batch already submitted")
    ap.add_argument("--apply-only", action="store_true", help="no API calls: write cached translations to the DB")
    ap.add_argument("--force", action="store_true", help="overwrite rows already translated or reviewed")
    ap.add_argument("--retranslate-glossary", nargs="?", const="", metavar="TERMS",
                    help="forget cached translations whose source contains a glossary term (comma list, or all "
                         "terms when no value) or matches a rule, so fixed terms are translated again")
    ap.add_argument("--dry-run", action="store_true", help="count and estimate; no API call, no DB write")
    ap.add_argument("--price-in", type=float, default=2.0, help="USD per million input tokens (Sonnet 5.5 list price, 2026-11)")
    ap.add_argument("--price-out", type=float, default=10.0, help="USD per million output tokens (Sonnet 5.5 list price, 2026-11)")
    a = ap.parse_args(argv)

    import duckdb
    if a.db.resolve() == DEFAULT_DB.resolve() and not (a.live or a.dry_run):
        sys.exit("Refusing to write the live corpus DB; pass --db <copy> (or --live).")
    conn = duckdb.connect(str(a.db), read_only=a.dry_run)
    matrices = [m.strip() for m in a.matrix.split(",")] if a.matrix else None
    glossary = json.loads(a.glossary.read_text(encoding="utf-8"))
    cache = load_cache(a.cache)
    if a.retranslate_glossary is not None and not a.dry_run:
        terms = [t.strip() for t in a.retranslate_glossary.split(",") if t.strip()] or None
        print(f"dropped {drop_cached(a.cache, cache, glossary, terms)} cached translations for re-translation")
    raws = collect_sources(conn, matrices)
    cores = sorted({split_ws(r)[1] for r in raws if r.strip()})
    ruled = {c: apply_rules(c, glossary) for c in cores}
    ruled = {c: hu for c, hu in ruled.items() if hu is not None}
    fresh = [(key(c), c, hu, "rule") for c, hu in ruled.items() if cache.get(key(c)) != hu]
    if fresh and not a.dry_run:
        append_cache(a.cache, [(h, c, hu, m) for h, c, hu, m in fresh])
    for h, _c, hu, _m in fresh:
        cache[h] = hu
    todo = [c for c in cores if key(c) not in cache and c not in ruled]
    print(f"rule-translated without a model: {len(ruled)}")
    if a.limit is not None:
        todo = todo[:a.limit]
    est = estimate(todo, a.price_in, a.price_out, a.batch)
    cached = sum(1 for c in cores if key(c) in cache)
    print(f"distinct source strings: {len(cores)}; already cached: {cached}; to translate now: {len(todo)}")
    print(json.dumps(est, indent=2))
    if a.dry_run:
        print("dry run: no API call, no DB write")
        return 0
    if not a.apply_only and (todo or a.resume):
        try:
            import anthropic
        except ImportError:
            sys.exit("pip install anthropic")
        if not os.environ.get("ANTHROPIC_API_KEY"):
            sys.exit("ANTHROPIC_API_KEY is not set")
        client = anthropic.Anthropic()
        system = system_prompt(json.loads(a.glossary.read_text(encoding="utf-8")))
        groups = chunk(todo, a.chunk_size, a.chunk_chars)
        if a.batch:
            run_batch(client, a.model, system, groups, cache, a.cache, a.cache.with_suffix(".batch.json"), a.resume)
        else:
            run_sync(client, a.model, system, groups, cache, a.cache)
        missing = [c for c in todo if key(c) not in cache]
        if missing:
            print(f"{len(missing)} strings were rejected or missing; run again to retry them")
    print(json.dumps(apply(conn, cache, a.force, matrices), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
