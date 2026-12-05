/** The one list of interface languages (JS side; the Python twin is app/langs.py, a test keeps them equal).
 *  `ro` is the default and the fallback for every missing text: a Hungarian reader in Romania reads
 *  Romanian, not English. Hungarian metadata is machine-translated, so pages show a notice in `hu`. */
(() => {
    const SUPPORTED_LANGS = ['ro', 'en', 'hu'];
    const DEFAULT_LANG = 'ro';
    const NAMES = { ro: 'Română', en: 'English', hu: 'Magyar' };
    const MACHINE_TRANSLATED = ['hu'];
    const valid = l => SUPPORTED_LANGS.includes(l);
    const norm = l => (valid(l) ? l : DEFAULT_LANG);
    const stored = () => { try { return localStorage.getItem('lens_lang'); } catch { return null; } };
    /** ?lang= first, then the switcher's lens_lang, then ro. */
    const current = () => norm(new URLSearchParams(location.search).get('lang') || stored());
    const at = (l, step) => SUPPORTED_LANGS[(SUPPORTED_LANGS.indexOf(norm(l)) + step + SUPPORTED_LANGS.length) % SUPPORTED_LANGS.length];
    /** The language the toggle switches to (cycle ro -> en -> hu -> ro). The toggle shows its code. */
    const next = l => at(l, 1);
    const prev = l => at(l, -1);
    /** The language a page's #lang-toggle click switches to: the bar's choice (data-target), else next(l). */
    const chosen = l => { const t = document.getElementById('lang-toggle')?.dataset.target; return valid(t) ? t : next(l); };
    /** A {lang: text} table's text for `lang`; a missing one reads Romanian. */
    const pick = (table, l) => (table && (table[l] ?? table[DEFAULT_LANG]));
    /** A UI table {ro, en, hu?}: `hu` gets Romanian for every key it does not translate. */
    const withFallback = (table, hu) => { table.hu = { ...table.ro, ...(hu || {}) }; return table; };
    window.INSLangs = { SUPPORTED_LANGS, DEFAULT_LANG, NAMES, MACHINE_TRANSLATED, valid, norm, current, next, prev, chosen, pick, withFallback };
})();
