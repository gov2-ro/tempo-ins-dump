"""The one place the interface/metadata languages are listed (Python side).

`ro` is the default and the fallback for every missing text: a Hungarian reader in
Romania reads Romanian, not English. The JS twin is `app/static/js/langs.js`; a test keeps
the two lists equal. INS publishes `ro` and `en`; `hu` is machine-translated (see
scripts/translate-labels-hu.py) and flagged as such.
"""
from __future__ import annotations

SUPPORTED_LANGS = ("ro", "en", "hu")
DEFAULT_LANG = "ro"
FALLBACK_LANG = "ro"
LANG_PATTERN = "^(" + "|".join(SUPPORTED_LANGS) + ")$"      # FastAPI Query(pattern=...)
HTML_LANG = {"ro": "ro", "en": "en", "hu": "hu"}
MACHINE_TRANSLATED = frozenset({"hu"})                       # languages whose metadata is not INS's own


def norm(lang) -> str:
    """`lang` when supported, else the default (what every `lang if lang in (...) else 'ro'` did)."""
    return lang if lang in SUPPORTED_LANGS else DEFAULT_LANG


def pick(texts: dict | None, lang: str, default=None):
    """A text from a {lang: text} dict: `lang`, else Romanian, else `default`."""
    texts = texts or {}
    return texts.get(lang) or texts.get(FALLBACK_LANG) or default


def has_column(conn, table: str, column: str) -> bool:
    return bool(conn.execute(
        "SELECT 1 FROM information_schema.columns WHERE table_name = ? AND column_name = ? LIMIT 1",
        [table, column]).fetchone())


def sql_text(conn, table: str, col: str, lang: str, alias: str | None = None) -> str:
    """SQL for `col` in `lang`: COALESCE(col_<lang>, col). Romanian, and a language whose
    `<col>_<lang>` column the database does not have (an unmigrated corpus), read `col`."""
    ref = f"{alias}.{col}" if alias else col
    if lang == DEFAULT_LANG or lang not in SUPPORTED_LANGS or not has_column(conn, table, f"{col}_{lang}"):
        return ref
    return f"COALESCE({ref}_{lang}, {ref})"
