"""Source attribution required by the Open Government Licence (OGL-ROU-1.0).

One wording for every place that cites INS data. `static/js/engine/evidence.js`,
`static/js/number-page.js` and `static/js/ask.js` carry the same texts for the browser.
"""
from __future__ import annotations

import re

LICENCE_NAME = "OGL-ROU-1.0"
LICENCE_URL = "https://data.gov.ro/base/images/logoinst/OGL-ROU-1.0.pdf"
SENTENCE = {
    "ro": "Sursa: INS, TEMPO-Online, {code}{year}. Conține informații publice în baza "
          "Licenței pentru Guvernare Deschisă v1.0",
    "en": "Source: INS, TEMPO-Online, {code}{year}. Contains public information under the "
          "Open Government Licence v1.0 (Romania)",
}
# The year part of the sentence; the whole part is omitted when the year is unknown.
UPDATED = {"ro": ", actualizat {}", "en": ", updated {}"}

# The dataset page's line on which numbers are ours (`site-chrome.js` holds the browser texts).
DERIVED_LINE = {
    "ro": "Totalurile, clasamentele și variațiile sunt calculate de INS+ din datele INS; "
          "valorile din tabel sunt cele publicate de INS.",
    "en": "INS+ computes the totals, rankings and changes; the table values are those that INS publishes.",
    "hu": "A végösszegeket, rangsorokat és változásokat az INS+ számítja az INS adataiból; a táblázat értékei az INS által közzétett értékek.",
}


def ins_code(dataset: str) -> str:
    """The INS matrix code of a served dataset (a split child `X_suffix` is part of `X`)."""
    return dataset.split("_")[0]


def tempo_url(dataset: str, lang: str = "ro") -> str:
    """The dataset's TEMPO-Online page."""
    return ("http://statistici.insse.ro/tempoins/index.jsp?page=tempo3"
            f"&lang={'en' if lang == 'en' else 'ro'}&ind={ins_code(dataset)}")


def year_of(source_updated) -> str | None:
    """The year of INS's last update, or None when it is unknown."""
    m = re.search(r"(?:19|20)\d\d", str(source_updated or ""))
    return m.group(0) if m else None


def sentence(dataset: str, source_updated=None, lang: str = "ro") -> str:
    year = year_of(source_updated)
    lang = "en" if lang == "en" else "ro"       # the licence wording is official: hu readers get the Romanian text
    return SENTENCE[lang].format(code=ins_code(dataset), year=UPDATED[lang].format(year) if year else "")
