/**
 * Utility functions
 */

/** Format a number with Romanian conventions (dot thousands, comma decimal) */
function formatNumber(val, decimals = null) {
    if (val === null || val === undefined) return '—';
    const n = Number(val);
    if (isNaN(n)) return String(val);
    if (decimals === null) {
        decimals = Number.isInteger(n) ? 0 : 2;
    }
    return n.toLocaleString('ro-RO', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals,
    });
}

/** Get the filter value for a dimension option.
 *  v3 SDMX parquets use string values; fall back to nom_item_id for v2. */
function optVal(opt) {
    return opt.sdmx_value != null ? opt.sdmx_value : opt.nom_item_id;
}

/** Resolve nom_item_id to label using column_labels dict */
function resolveLabel(columnLabels, colName, id) {
    if (id === null || id === undefined) return '—';
    const labels = columnLabels[colName];
    if (!labels) return String(id);
    return labels[String(id)] || labels[String(Math.round(id))] || String(id);
}

/** Group data rows by a dimension column index */
function groupBy(rows, colIndex) {
    const groups = {};
    for (const row of rows) {
        const key = row[colIndex];
        if (!groups[key]) groups[key] = [];
        groups[key].push(row);
    }
    return groups;
}

/** Get unique sorted values from a column */
function uniqueValues(rows, colIndex) {
    const set = new Set(rows.map(r => r[colIndex]).filter(v => v !== null));
    return [...set].sort((a, b) => {
        const na = Number(a), nb = Number(b);
        if (!isNaN(na) && !isNaN(nb)) return na - nb;
        return String(a).localeCompare(String(b));
    });
}

/** Create an element with attributes and children */
function el(tag, attrs = {}, ...children) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
        if (k === 'className') e.className = v;
        else if (k === 'style' && typeof v === 'object') Object.assign(e.style, v);
        else if (k.startsWith('on')) e.addEventListener(k.slice(2).toLowerCase(), v);
        else e.setAttribute(k, v);
    }
    for (const child of children) {
        if (typeof child === 'string') e.appendChild(document.createTextNode(child));
        else if (child) e.appendChild(child);
    }
    return e;
}

/**
 * Time-series value transform, shared by explore-app and dashboard-v2.
 * mode: 'index' (first period = 100) | 'yoy' (% change vs previous period).
 * Returns a new data object; rows the transform can't compute are dropped.
 */
function applyTimeTransform(data, timeDim, seriesDim, mode) {
    if (!mode || !data || !data.rows.length) return data;
    const cols = data.columns;
    const timeIdx = cols.indexOf(timeDim);
    if (timeIdx === -1) return data;
    const seriesIdx = seriesDim ? cols.indexOf(seriesDim) : -1;
    const valIdx = cols.length - 1;

    const groups = new Map();
    for (const row of data.rows) {
        const key = seriesIdx >= 0 ? String(row[seriesIdx]) : '__all__';
        if (!groups.has(key)) groups.set(key, []);
        groups.get(key).push(row);
    }

    const newRows = [];
    for (const rows of groups.values()) {
        const sorted = [...rows].sort((a, b) => String(a[timeIdx]).localeCompare(String(b[timeIdx])));
        if (mode === 'index') {
            const base = sorted[0]?.[valIdx];
            if (base == null || base === 0) continue;
            for (const row of sorted) {
                const nr = [...row];
                nr[valIdx] = row[valIdx] != null ? (row[valIdx] / base) * 100 : null;
                newRows.push(nr);
            }
        } else if (mode === 'yoy') {
            for (let i = 1; i < sorted.length; i++) {
                const prev = sorted[i - 1][valIdx];
                const curr = sorted[i][valIdx];
                if (prev == null || prev === 0 || curr == null) continue;
                const nr = [...sorted[i]];
                nr[valIdx] = ((curr - prev) / Math.abs(prev)) * 100;
                newRows.push(nr);
            }
        }
    }
    return { ...data, rows: newRows };
}

/**
 * Seasonal overlay transform: sub-annual series → one line per year over a
 * month/quarter x-axis. Only rows with "YYYY-<sub>" periods participate.
 * Only a time-only slice is folded: any other dim would be summed/averaged
 * across its options here (FIX-02 — a total the server's aggregation policy
 * never approved), so the overlay returns null instead. `useAvg` averages
 * repeated sub-periods of a non-additive measure.
 * Returns null when the data has no sub-annual structure.
 */
function seasonalOverlay(data, timeDim, useAvg) {
    if (!data || !data.rows.length) return null;
    const cols = data.columns;
    const ti = cols.indexOf(timeDim);
    const vi = cols.length - 1;
    if (ti === -1) return null;
    if (cols.length > 2) return null;   // time + value only; see above

    const agg = new Map();  // "year sub" → {sum, n}
    for (const r of data.rows) {
        const m = /^(\d{4})-(.+)$/.exec(String(r[ti]).trim());
        if (!m || r[vi] == null) continue;
        const key = m[1] + ' ' + m[2];
        const cur = agg.get(key) || { sum: 0, n: 0 };
        cur.sum += r[vi];
        cur.n++;
        agg.set(key, cur);
    }
    if (!agg.size) return null;
    const rows = [];
    for (const [key, entry] of agg) {
        const parts = key.split(' ');
        rows.push([parts[1], parts[0], useAvg ? entry.sum / entry.n : entry.sum]);
    }
    return { columns: ['__SUB__', '__YEAR__', 'OBS_VALUE'], column_labels: {}, rows };
}

// ---------------------------------------------------------------- FIX-07 --

/** Localized accessible names/tooltips for the shared topbar (v1 + v2). */
const CHROME_A11Y = {
    ro: { 'sidebar-toggle': 'Navigare rapidă', 'search-trigger': 'Caută seturi de date',
          'about-btn': 'Despre', 'theme-toggle': 'Schimbă tema luminoasă/întunecată',
          'lang-toggle': 'Schimbă limba', 'sidebar-close': 'Închide', 'back-btn': 'Înapoi la explorare' },
    en: { 'sidebar-toggle': 'Quick navigate', 'search-trigger': 'Search datasets',
          'about-btn': 'About', 'theme-toggle': 'Toggle light/dark theme',
          'lang-toggle': 'Switch language', 'sidebar-close': 'Close', 'back-btn': 'Back to explore' },
    hu: { 'sidebar-toggle': 'Gyorsnavigáció', 'search-trigger': 'Adatkészletek keresése',
          'about-btn': 'Rólunk', 'theme-toggle': 'Világos/sötét téma váltása',
          'lang-toggle': 'Nyelv váltása', 'sidebar-close': 'Bezárás', 'back-btn': 'Vissza a böngészéshez' },
};
function localizeChrome(lang) {
    const names = CHROME_A11Y[lang] || CHROME_A11Y.ro;
    for (const [id, name] of Object.entries(names)) {
        const node = document.getElementById(id);
        if (!node) continue;
        node.setAttribute('aria-label', name);
        if (id !== 'search-trigger' && id !== 'back-btn') node.title = name;
    }
    const places = document.querySelector('.topbar-right a[href="/places"]');
    if (places) {
        const t = { en: 'Places', hu: 'Helyek' }[lang] || 'Locuri';
        places.setAttribute('aria-label', t);
        places.title = t;
        const lab = places.querySelector('.tb-label');
        if (lab) lab.textContent = t;
    }
    const ask = document.querySelector('.topbar-right a[href="/ask.html"]');
    if (ask) ask.setAttribute('aria-label', { en: 'Ask AI', hu: 'Kérdezze az MI-t' }[lang] || 'Întreabă AI');
}

/** Compact axis number: 1234567 -> "1,2 mil." / "1.2M". Ticks only; tooltips keep full values. */
function formatCompact(val, lang = 'ro') {
    const n = Number(val);
    if (val === null || val === undefined || !isFinite(n)) return '';
    const a = Math.abs(n);
    const units = lang === 'en'
        ? [[1e12, 'T'], [1e9, 'B'], [1e6, 'M'], [1e3, 'K']]
        : lang === 'hu'
            ? [[1e12, ' billió'], [1e9, ' milliárd'], [1e6, ' millió'], [1e3, ' ezer']]
            : [[1e12, ' tril.'], [1e9, ' mld.'], [1e6, ' mil.'], [1e3, ' K']];
    for (const [div, suf] of units) {
        if (a >= div) {
            const v = n / div;
            const d = Math.abs(v) >= 100 ? 0 : (Math.abs(v) >= 10 ? 1 : 2);
            let s = v.toFixed(d);
            if (s.includes('.')) s = s.replace(/0+$/, '').replace(/\.$/, '');
            if (lang !== 'en') s = s.replace('.', ',');
            return s + suf;
        }
    }
    if (Number.isInteger(n)) return String(n);
    return String(Number(n.toPrecision(3))).replace('.', lang === 'en' ? '.' : ',');
}

/** User-facing chart type names (internal identifiers stay in diagnostics). */
const CHART_TYPE_LABELS = {
    ro: { line: 'Linie', bar: 'Bare', bar_vertical: 'Bare', horizontal_bar: 'Bare orizontale',
          grouped_bar: 'Bare grupate', stacked_bar: 'Bare stivuite', area_stacked: 'Arii stivuite',
          stacked_area: 'Arii stivuite', area: 'Arie', pie: 'Plăcintă', donut: 'Inel', treemap: 'Treemap',
          heatmap: 'Hartă termică', choropleth: 'Hartă', population_pyramid: 'Piramida vârstelor',
          scatter: 'Dispersie', radar: 'Radar', bubble: 'Bule', small_multiples: 'Grafice multiple',
          table: 'Tabel', sunburst: 'Sunburst', slope: 'Pantă', bump: 'Clasament' },
    en: { line: 'Line', bar: 'Bars', bar_vertical: 'Bars', horizontal_bar: 'Horizontal bars',
          grouped_bar: 'Grouped bars', stacked_bar: 'Stacked bars', area_stacked: 'Stacked area',
          stacked_area: 'Stacked area', area: 'Area', pie: 'Pie', donut: 'Donut', treemap: 'Treemap',
          heatmap: 'Heatmap', choropleth: 'Map', population_pyramid: 'Population pyramid',
          scatter: 'Scatter', radar: 'Radar', bubble: 'Bubbles', small_multiples: 'Small multiples',
          table: 'Table', sunburst: 'Sunburst', slope: 'Slope', bump: 'Rank' },
};
typeof INSLangs !== 'undefined' && INSLangs.withFallback(CHART_TYPE_LABELS, window.INSHu?.chartTypes);
function chartTypeLabel(type, lang = 'ro') {
    const t = (CHART_TYPE_LABELS[lang] || CHART_TYPE_LABELS.ro)[type];
    if (t) return t;
    const s = String(type || '').replace(/_/g, ' ');
    return s.charAt(0).toUpperCase() + s.slice(1);
}

/** Active UI language for chart helpers (same precedence as the page controllers). */
function currentLang() {
    try {
        const l = new URLSearchParams(location.search).get('lang') || localStorage.getItem('lens_lang');
        return window.INSLangs ? INSLangs.norm(l) : (l === 'en' ? 'en' : 'ro');
    } catch (e) { return 'ro'; }
}
/** Value-axis tick label: compact, locale-aware. Tooltips keep formatNumber's full value. */
function axisNumber(v) { return formatCompact(v, currentLang()); }


// ------------------------------------------------------------- FIX-02 --
// Aggregation disclosure shared by v1, v2 and Ask. The server's shared policy
// (app/services/aggregation_policy.py) decides whether a total exists; the
// client only *shows* its verdict and never re-derives a suppressed total.

const AGG_I18N = {
    ro: {
        prefix: { total: 'Total indisponibil', change: 'Variație indisponibilă',
                  tile: 'Date indisponibile' },
        reasons: {
            overlapping_levels: dt => `niveluri ${dt === 'age' ? 'de vârstă ' : dt === 'geo' ? 'geografice ' : ''}suprapuse`,
            unverified_structure: () => 'structură neverificată',
            source_total_mismatch: () => 'suma nu corespunde totalului publicat de INS',
            no_source_total: () => 'INS nu publică un total pentru această dimensiune',
            source_total_unchecked: () => 'totalul nu a fost verificat cu INS',
            contains_aggregate: () => 'totalul este amestecat cu componentele',
            label_hierarchy: () => 'ierarhie în etichete sau opțiuni „din care”',
            non_additive_measure: () => 'rată/medie/indice fără ponderi',
            missing_weights: () => 'rată/medie/indice fără ponderi',
            mixed_units: () => 'unități de măsură diferite',
            slice_value_missing: () => 'valoare de filtrare inexistentă',
            declared_partition_invalid: () => 'partiție nevalidă',
            arbitrary_pin: () => 'doar o selecție parțială, nu totalul',
            comparator_missing: () => 'fără perioadă de comparație',
            comparator_zero: () => 'baza de comparație este zero',
            ambiguous_slice: () => 'selecție ambiguă',
            no_data: () => 'fără date',
            conflicting_grain: () => 'sursa repetă observații cu valori diferite; datele brute rămân în Tabel/CSV',
            duplicate_keys: () => 'sursa repetă observații; totalul le-ar număra de două ori',
            grain_unverified: () => 'selecție prea mare pentru verificare; filtrați-o',
            no_aggregation_context: () => 'metadate lipsă pentru agregare',
        },
        fallback: 'verificare statistică eșuată',
        badges: { approximation: 'aproximare', weighted: 'medie ponderată', slice: 'selecție parțială',
                  approximationTip: 'Medie neponderată — nu este o rată oficială',
                  methods: { aggregate_row: 'rând total din sursă', sum_partition: 'sumă pe o partiție verificată',
                             single_row: 'selecție explicită', weighted_mean: 'medie ponderată',
                             unweighted_mean: 'medie neponderată', none: '' } },
    },
    en: {
        prefix: { total: 'Total unavailable', change: 'Change unavailable',
                  tile: 'Data unavailable' },
        reasons: {
            overlapping_levels: dt => `overlapping ${dt === 'age' ? 'age ' : dt === 'geo' ? 'geographic ' : ''}levels`,
            unverified_structure: () => 'unverified structure',
            source_total_mismatch: () => 'the sum does not match the total INS publishes',
            no_source_total: () => 'INS publishes no total for this dimension',
            source_total_unchecked: () => 'total not checked against INS',
            contains_aggregate: () => 'total mixed with its components',
            label_hierarchy: () => 'hierarchy in labels or "of which" options',
            non_additive_measure: () => 'rate/mean/index without weights',
            missing_weights: () => 'rate/mean/index without weights',
            mixed_units: () => 'mixed units',
            slice_value_missing: () => 'filter value not in the data',
            declared_partition_invalid: () => 'invalid partition',
            arbitrary_pin: () => 'only a partial selection, not the total',
            comparator_missing: () => 'no comparison period',
            comparator_zero: () => 'comparison base is zero',
            ambiguous_slice: () => 'ambiguous selection',
            no_data: () => 'no data',
            conflicting_grain: () => 'the source repeats observations with different values; raw rows remain in Table/CSV',
            duplicate_keys: () => 'the source repeats observations; a total would count them twice',
            grain_unverified: () => 'selection too large to verify; narrow it',
            no_aggregation_context: () => 'missing metadata for aggregation',
        },
        fallback: 'statistical check failed',
        badges: { approximation: 'approximation', weighted: 'weighted mean', slice: 'partial selection',
                  approximationTip: 'Unweighted mean — not an official rate',
                  methods: { aggregate_row: 'source total row', sum_partition: 'sum over a verified partition',
                             single_row: 'explicit selection', weighted_mean: 'weighted mean',
                             unweighted_mean: 'unweighted mean', none: '' } },
    },
};
typeof INSLangs !== 'undefined' && INSLangs.withFallback(AGG_I18N, window.INSHu?.agg);

function _escHtml(s) {
    return String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

/** Short translated reason for an unavailable aggregate, e.g.
 *  "Total indisponibil: niveluri de vârstă suprapuse".
 *  `src` is a decision/suppressed entry ({reason, ...}); `kind` picks the
 *  prefix (total | change | tile); `dimType` ('age' | 'geo' | ...) refines
 *  overlapping_levels. */
function aggReasonText(src, lang = 'ro', { kind = 'total', dimType = null } = {}) {
    const t = AGG_I18N[lang] || AGG_I18N.ro;
    if (src && src.reason === 'series_break') {          // a full sentence, no prefix
        const [a, b] = src.between || ['?', '?'];
        return lang === 'en'
            ? `The series has a break between ${a} and ${b}; the change is not computed across it.`
            : lang === 'hu'
                ? `A sorozatban törés van ${a} és ${b} között; a változást nem számítjuk át rajta.`
                : `Seria are o ruptură între ${a} și ${b}; schimbarea nu se calculează peste ea.`;
    }
    const fn = t.reasons[src && src.reason];
    const why = fn ? fn(dimType) : t.fallback;
    return `${t.prefix[kind] || t.prefix.total}: ${why}`;
}

/** Badge descriptor from a decision / provenance object: approximation,
 *  weighted mean or partial selection; null for a plain verified total. */
function aggBadge(src, lang = 'ro') {
    if (!src) return null;
    const b = (AGG_I18N[lang] || AGG_I18N.ro).badges;
    const tip = aggMethodTitle(src, lang);
    if (src.approximation || src.outcome === 'approximation') {
        return { cls: 'approx', label: b.approximation, title: b.approximationTip };
    }
    if (src.method === 'weighted_mean') return { cls: 'weighted', label: b.weighted, title: tip };
    if (src.outcome === 'valid_slice') return { cls: 'slice', label: b.slice, title: tip };
    return null;
}

function aggBadgeHTML(src, lang = 'ro') {
    const b = aggBadge(src, lang);
    return b ? `<span class="agg-badge agg-badge-${b.cls}" title="${_escHtml(b.title)}">${_escHtml(b.label)}</span>` : '';
}

/** Note for a total that covers only part of a dimension's domain, e.g.
 *  "Vârste 0–84 ani (fără 85+)". `scope` is the server's `scope`
 *  (/data, insights provenance); a restriction the caller asked for is theirs
 *  and not warned about. Bounds: hi == null is open-ended ("85+"). */
function scopeNote(scope, lang = 'ro') {
    const r = (scope?.restrictions || []).find(x => !x.requested && x.kind === 'age_range');
    if (!r) return '';
    const span = ([lo, hi]) => hi == null ? `${lo}+` : lo === hi ? `${lo}` : `${lo}–${hi}`;
    const gaps = [];
    let from = r.domain[0];                      // first age not yet accounted for
    for (const [lo, hi] of r.covered) {
        if (lo > from) gaps.push([from, lo - 1]);
        if (hi == null) { from = null; break; }
        from = Math.max(from, hi + 1);
    }
    if (from != null && (r.domain[1] == null || from <= r.domain[1])) gaps.push([from, r.domain[1]]);
    const covered = r.covered.map(span).join(', '), missing = gaps.map(span).join(', ');
    return lang === 'en'
        ? `Ages ${covered}${missing ? ` (${missing} not included)` : ''}`
        : lang === 'hu'
            ? `${covered} évesek${missing ? ` (nélkül: ${missing})` : ''}`
            : `Vârste ${covered} ani${missing ? ` (fără ${missing})` : ''}`;
}

function scopeNoteHTML(scope, lang = 'ro') {
    const t = scopeNote(scope, lang);
    return t ? `<span class="agg-badge agg-badge-scope" title="${_escHtml(t)}">${_escHtml(t)}</span>` : '';
}

/** DP-12: a sum served without INS's agreement. `src` is a KPI provenance
 *  (source_check.reason) or a /data aggregation (warnings[].code). */
const SOURCE_CAVEAT_I18N = {
    ro: { source_total_unchecked: ['sumă neverificată cu INS', 'Sumă calculată de noi; nu am comparat-o încă cu totalul publicat de INS.'],
          no_source_total: ['INS nu publică un total', 'Sumă calculată de noi; INS nu publică un total pentru această defalcare, deci nu o putem compara.'] },
    en: { source_total_unchecked: ['sum not checked with INS', 'Our sum; not yet compared with the total that INS publishes.'],
          no_source_total: ['INS publishes no total', 'Our sum; INS publishes no total for this breakdown, so we cannot compare it.'] },
};
typeof INSLangs !== 'undefined' && INSLangs.withFallback(SOURCE_CAVEAT_I18N, window.INSHu?.caveat);

function sourceCaveat(src, lang = 'ro') {
    const code = src?.source_check?.reason
        || (src?.warnings || []).map(w => w.code).find(c => c in SOURCE_CAVEAT_I18N.ro);
    const t = code && (SOURCE_CAVEAT_I18N[lang] || SOURCE_CAVEAT_I18N.ro)[code];
    return t ? { code, label: t[0], text: t[1] } : null;
}

function sourceCaveatHTML(src, lang = 'ro') {
    const c = sourceCaveat(src, lang);
    return c ? `<span class="agg-badge agg-badge-caveat" title="${_escHtml(c.text)}">${_escHtml(c.label)}</span>` : '';
}

/** Method + verification as a tooltip, for plain totals too. */
function aggMethodTitle(src, lang = 'ro') {
    if (!src) return '';
    const b = (AGG_I18N[lang] || AGG_I18N.ro).badges;
    return [b.methods[src.method], src.verification].filter(Boolean).join(' · ');
}


// ---------------------------------------------------------------------------
// Concept-first search results (PA-02a), shared by every search overlay.
// ---------------------------------------------------------------------------

const SEARCH_I18N = {
    ro: {
        concept: 'Indicator', total: 'Totalul județului (reconstituit) →', alt: 'Sau poate:', variants: n => `+${n} variante`,
        generic: 'termen general: verificați definiția sau alegeți altul mai jos',
        cityNotCounty: name => `${name} este și oraș; datele sunt pentru județul ${name}`,
        periodUnavailable: (y, first, last) => `${y} nu are date (${first}–${last})`,
        placeLevel: 'nu există date pe județe pentru acest indicator',
        placeMissing: 'unele locuri nu apar în acest set',
        quality: { conflicting: 'atenție: observații repetate în sursă', duplicate_keys: 'atenție: observații repetate' },
        freq: { annual: 'anual', monthly: 'lunar', quarterly: 'trimestrial' },
        other: 'Alte seturi de date', county: 'județ',
    },
    en: {
        concept: 'Indicator', total: 'County total (reconstructed) →', alt: 'Or did you mean:', variants: n => `+${n} variants`,
        generic: 'broad term: check the definition or pick another below',
        cityNotCounty: name => `${name} is also a city; the data is for ${name} county`,
        periodUnavailable: (y, first, last) => `no data for ${y} (${first}–${last})`,
        placeLevel: 'no county data for this indicator',
        placeMissing: 'some places are not in this dataset',
        quality: { conflicting: 'warning: repeated observations in the source', duplicate_keys: 'warning: repeated observations' },
        freq: { annual: 'annual', monthly: 'monthly', quarterly: 'quarterly' },
        other: 'Other datasets', county: 'county',
    },
};
typeof INSLangs !== 'undefined' && INSLangs.withFallback(SEARCH_I18N, window.INSHu?.search);

/** Render /api/search into `container`. Concept items open their dataset with
 *  the parsed selection; family items call `onOpenCode(code)`. Every clickable
 *  row is a `.search-item`, so overlay keyboard navigation keeps working.
 *  Returns the number of clickable rows. */
function renderSearchResults(container, resp, { lang = 'ro', onOpenCode } = {}) {
    const t = SEARCH_I18N[lang] || SEARCH_I18N.ro;
    container.innerHTML = '';
    let n = 0;
    const row = (cls, html, onClick) => {
        const el = document.createElement('div');
        el.className = `search-item ${cls}`;
        el.setAttribute('role', 'option');
        el.innerHTML = html;
        el.addEventListener('click', onClick);
        container.appendChild(el);
        n++;
        return el;
    };
    const cov = c => c ? `${c.first}–${c.last} · ${t.freq[c.frequency] || c.frequency || ''}` : '';
    const places = resp.interpretation?.places || [];
    for (const c of resp.concepts || []) {
        const chips = [];
        for (const p of places) chips.push(`<span class="search-chip">${_escHtml(p.name)}${p.type === 'county' ? ` · ${t.county}` : ''}</span>`);
        if (c.selection?.TIME_PERIOD) chips.push(`<span class="search-chip">${_escHtml(c.selection.TIME_PERIOD)}</span>`);
        const warn = [];
        if (c.ambiguous) warn.push(t.generic);
        for (const p of places) if (p.note === 'city_not_county') warn.push(t.cityNotCounty(p.name));
        if (c.notes?.includes('period_unavailable')) warn.push(t.periodUnavailable(resp.interpretation.period, c.coverage?.first, c.coverage?.last));
        if (c.notes?.includes('place_level_unavailable')) warn.push(t.placeLevel);
        if (c.notes?.includes('place_not_in_dataset')) warn.push(t.placeMissing);
        if (t.quality[c.quality]) warn.push(t.quality[c.quality]);
        row('search-concept', `
            <div class="search-concept-head">
                <span class="search-concept-name">${_escHtml(c.name)}</span>
                ${chips.join('')}
                <span class="search-item-code">${_escHtml(c.code)}</span>
            </div>
            <div class="search-concept-note">${_escHtml(c.note)}</div>
            <div class="search-concept-meta">${_escHtml(cov(c.coverage))}${c.unit ? ` · ${_escHtml(c.unit)}` : ''} · <span title="${_escHtml(c.title)}">${_escHtml(c.title)}</span></div>
            ${warn.length ? `<div class="search-concept-warn">${warn.map(_escHtml).join(' · ')}</div>` : ''}`,
            () => { window.location.href = c.href; });
        if (c.total) {
            row('search-alt', `
                <span class="search-concept-name">${_escHtml(t.total)}</span>
                <span class="search-alt-note">${_escHtml(c.total.status)}</span>
                <span class="search-item-meta">${_escHtml(cov(c.total.coverage))}</span>`,
                () => { window.location.href = c.total.href; });
        }
        if (c.alternatives?.length) {
            const lab = document.createElement('div');
            lab.className = 'search-alt-label';
            lab.textContent = t.alt;
            container.appendChild(lab);
            for (const a of c.alternatives) {
                row('search-alt', `
                    <span class="search-concept-name">${_escHtml(a.name)}</span>
                    <span class="search-alt-note">${_escHtml(a.note)}</span>
                    <span class="search-item-meta">${_escHtml(cov(a.coverage))}</span>`,
                    () => { window.location.href = a.href; });
            }
        }
    }
    const fams = resp.families?.items || [];
    if (fams.length && (resp.concepts || []).length) {
        const lab = document.createElement('div');
        lab.className = 'search-alt-label';
        lab.textContent = t.other;
        container.appendChild(lab);
    }
    for (const f of fams) {
        const extra = f.members.length > 1 ? `<span class="search-item-meta">${t.variants(f.members.length - 1)}</span>` : '';
        row('search-family', `
            <span class="search-item-code">${_escHtml(f.code)}</span>
            <span class="search-item-name">${_escHtml(f.title)}</span>
            ${extra}
            <span class="search-item-meta">${_escHtml(f.time_range || '')}</span>`,
            () => onOpenCode ? onOpenCode(f.code) : (window.location.href = `/dataset-v2.html?code=${encodeURIComponent(f.code)}`));
    }
    return n;
}


// ---------------------------------------------------------------------------
// Feedback route (PA-04): a prefilled public issue for the exact result the
// user is looking at. Opening it is the user's action; nothing is sent
// automatically and no browsing history is attached.
// ---------------------------------------------------------------------------

const FEEDBACK_REPO = 'https://github.com/gov2-ro/tempo-ins-dump/issues/new';

async function openFeedback({ title, dataset = null, selection = null, generation = null, lang = 'ro' } = {}) {
    if (!generation) {
        try { generation = (await API.fetch('/health')).generation?.id || null; } catch { /* optional */ }
    }
    const ro = lang !== 'en';
    const body = [
        ro ? '**Ce ai observat?**' : '**What did you notice?**', '', '',
        ro ? '**Ce te așteptai să vezi?**' : '**What did you expect?**', '', '',
        '---',
        `Page: ${window.location.href}`,
        dataset ? `Dataset: ${dataset}` : null,
        selection && Object.keys(selection).length ? `Selection: ${JSON.stringify(selection)}` : null,
        generation ? `Data generation: ${generation}` : null,
    ].filter(x => x !== null).join('\n');
    const url = `${FEEDBACK_REPO}?title=${encodeURIComponent(title || 'Feedback')}&labels=alpha-feedback&body=${encodeURIComponent(body)}`;
    window.open(url, '_blank', 'noopener');
}

/** Presentation only: preserve slices and the server's stacking permissions.
 * Dense temporal heatmaps become bars of one explicitly selected series.
 * Small sets may use grouped bars; stacking is never inferred here. */
function preferBarViews(composition, dimensions) {
    if (!composition?.charts) return composition;
    const timeCols = new Set((dimensions || []).filter(d => d.dim_type === 'time').map(d => d.dim_column_name));
    return { ...composition, charts: composition.charts.map(chart => {
        const roles = chart.roles || {};
        const temporal = timeCols.has(roles.x_axis) || timeCols.has(roles.series);
        if (!temporal || !roles.series || !(chart.chart_type === 'heatmap' || chart.views?.includes('heatmap'))) return chart;
        const views = ['bars'];
        if (chart.views?.includes('lines')) views.push('grouped', 'lines');
        if (chart.views?.includes('stacked')) views.push('stacked');
        views.push('heatmap');
        const defaultView = chart.default_view === 'stacked' && views.includes('stacked')
            ? 'stacked' : views.includes('grouped') ? 'grouped' : 'bars';
        return { ...chart, roles: timeCols.has(roles.x_axis) ? roles : { ...roles, x_axis: roles.series, series: roles.x_axis },
            views, default_view: defaultView, _temporalViews: true };
    }) };
}
