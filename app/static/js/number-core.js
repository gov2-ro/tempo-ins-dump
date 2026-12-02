/**
 * DP-03: the share link of one raw INS cell, and the series rules of its card.
 * Pure functions: no DOM, no network. Loaded by dataset-v2.html (link builder),
 * number.html (everything) and Node (tests/test_dp03_number_core.py).
 */
const NumberCore = (() => {
    /** Link to the card of one raw cell. `dimCols` are the dimension columns of the
     *  metadata, in metadata order; `columns`/`row` are one row of the /data response.
     *  Returns null when the row cannot name one cell (a dimension column or a value is missing). */
    function buildLink(code, dimCols, columns, row, lang) {
        const parts = [`code=${encodeURIComponent(code)}`];
        for (const col of dimCols) {
            const i = columns.indexOf(col);
            if (i === -1 || row[i] == null) return null;
            parts.push(`${encodeURIComponent(col)}=${encodeURIComponent(String(row[i]))}`);
        }
        parts.push(`lang=${lang === 'en' || lang === 'hu' ? lang : 'ro'}`);
        return `/number.html?${parts.join('&')}`;
    }

    /** Read the card's query string. error: 'invalid' (a parameter is not a dimension,
     *  or repeats) | 'incomplete' (a dimension is missing) | null. */
    function parseParams(search, dimCols) {
        const sp = new URLSearchParams(search);
        const filters = {};
        const dims = new Set(dimCols);
        for (const key of new Set(sp.keys())) {
            if (key === 'code' || key === 'lang') continue;
            if (!dims.has(key) || sp.getAll(key).length !== 1) return { error: 'invalid', filters };
            filters[key] = sp.get(key);
        }
        for (const col of dimCols) if (!(col in filters)) return { error: 'incomplete', filters };
        return { error: null, filters };
    }

    /** Change between two numbers. Points (b - a) for percentage and index measures, else % of a. */
    function change(a, b, points) {
        if (typeof a !== 'number' || typeof b !== 'number') return null;
        const abs = b - a;
        if (points) return { abs, pct: null, points: true };
        if (a === 0) return { abs, pct: null, points: false };
        return { abs, pct: abs / Math.abs(a) * 100, points: false };
    }

    /**
     * Series context of one point.
     *   periods  time options of the dataset, in INS order: [{value, label, parsed}]
     *   values   Map period value -> number (a missing or null period is a gap)
     *   current  period value of the shared cell
     * The previous period is the neighbour in `periods`, not in the calendar and not in
     * the rows that happen to exist: a gap gives no change. The same period a year earlier
     * is found only for a monthly or quarterly period (parsed.month / parsed.quarter).
     */
    function seriesContext(periods, values, current, points) {
        const idx = periods.findIndex(p => p.value === current);
        const cur = values.get(current);
        const out = { previous: null, yearAgo: null, high: null, low: null };
        if (idx === -1 || typeof cur !== 'number') return out;
        const num = p => (p && typeof values.get(p.value) === 'number') ? values.get(p.value) : null;
        const prev = periods[idx - 1];
        if (prev && num(prev) !== null) {
            out.previous = { period: prev, value: num(prev), ...change(num(prev), cur, points) };
        }
        const pc = periods[idx].parsed || {};
        if (pc.year != null && (pc.month != null || pc.quarter != null)) {
            const ya = periods.find(p => p.parsed && p.parsed.year === pc.year - 1
                && p.parsed.month === pc.month && p.parsed.quarter === pc.quarter);
            if (ya && num(ya) !== null) out.yearAgo = { period: ya, value: num(ya), ...change(num(ya), cur, points) };
        }
        for (const p of periods) {
            const v = num(p);
            if (v === null) continue;
            if (!out.high || v > out.high.value) out.high = { period: p, value: v };
            if (!out.low || v < out.low.value) out.low = { period: p, value: v };
        }
        return out;
    }

    /** Grain of a parsed period: 'M' month, 'Q' quarter, 'S' semester, 'Y' year. */
    function grainOf(parsed) {
        const p = parsed || {};
        if (p.month != null) return 'M';
        if (p.quarter != null) return 'Q';
        if (p.semester != null) return 'S';
        return 'Y';
    }

    /** Keep the periods with the grain of `current`. A few INS time dimensions mix
     *  months, quarters and years (PPA103A); a quarter's previous period is the quarter before. */
    function sameGrain(periods, current) {
        const cur = periods.find(p => p.value === current);
        if (!cur) return periods;
        const g = grainOf(cur.parsed);
        return periods.filter(p => grainOf(p.parsed) === g);
    }

    /** Keep the periods on the same side of every series break as `current`. A break is
     *  { between: [lastOldYear, firstNewYear], first_month } from a series_break note's `data`;
     *  `first_month` (optional) says when the new basis starts inside firstNewYear for monthly
     *  and quarterly periods (leu redenomination: July 2005). Returns { periods, cut }. */
    function sameSegment(periods, current, breaks) {
        const side = (p, lo, hi, fm) => {
            const y = p?.parsed?.year;
            if (y == null) return 0;
            if (y <= lo) return -1;
            if (y > hi) return 1;
            if (y < hi) return 0;
            const m = p.parsed.month ?? (p.parsed.quarter != null ? p.parsed.quarter * 3 : null);
            return (fm && m != null && m < fm) ? -1 : 1;
        };
        const cur = periods.find(p => p.value === current);
        let out = periods, cut = null;
        if (!cur) return { periods: out, cut };
        for (const b of breaks || []) {
            const lo = Number(b?.between?.[0]), hi = Number(b?.between?.[1]);
            if (!Number.isFinite(lo) || !Number.isFinite(hi)) continue;
            const fm = Number(b.first_month) || null;
            const s0 = side(cur, lo, hi, fm);
            if (!s0) continue;
            const kept = out.filter(p => { const s = side(p, lo, hi, fm); return s === 0 ? p.parsed?.year == null : s === s0; });
            if (kept.length < out.length) { out = kept; cut = [String(lo), String(hi)]; }
        }
        return { periods: out, cut };
    }

    /** Unit of the card: the unit dimension's label, else the dataset name's last [bracket]. */
    function unitOf(unitLabel, matrixName) {
        if (unitLabel && String(unitLabel).trim()) return String(unitLabel).trim();
        const m = /\[([^\]]+)\]\s*$/.exec(matrixName || '');
        return m ? m[1].trim() : '';
    }

    return { buildLink, parseParams, change, seriesContext, sameGrain, sameSegment, unitOf };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = NumberCore;
