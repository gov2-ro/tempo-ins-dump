/**
 * DP-08: the filter and sort rules of the dataset page table (DP-02).
 * Pure functions: no DOM. Loaded by dataset-v2.html and Node (tests/test_dp08_table_filter_core.py).
 * A filter is { cols: {colIndex: Set<string>}, from, to, min, max }; the sort is { col, dir } or null.
 * The sort lives outside the filter, so a filter change never resets it.
 */
const TableFilterCore = (() => {
    const newFilter = () => ({ cols: {}, from: '', to: '', min: '', max: '' });

    /** Value bounds as numbers; NaN means no bound (0 is a bound). */
    function bounds(tf) {
        const min = tf.min === '' ? NaN : Number(tf.min);
        const max = tf.max === '' ? NaN : Number(tf.max);
        return { min, max, bounded: !Number.isNaN(min) || !Number.isNaN(max) };
    }

    const isActive = tf =>
        Object.keys(tf.cols).length > 0 || !!tf.from || !!tf.to || bounds(tf).bounded;

    /** Does column `i` carry an active table filter? */
    function colActive(tf, i, timeCol, valCol) {
        if (i === timeCol) return !!(tf.from || tf.to);
        if (i === valCol) return tf.min !== '' || tf.max !== '';
        return !!tf.cols[i];
    }

    /** The rows that pass the filter, in their order. Periods compare as strings. */
    function applyFilter(rows, tf, { timeCol, valCol }) {
        if (!isActive(tf)) return rows;
        const { min, max, bounded } = bounds(tf);
        return rows.filter(r => {
            for (const [ci, set] of Object.entries(tf.cols)) {
                if (!set.has(String(r[ci]))) return false;
            }
            if (timeCol !== -1) {
                const t = String(r[timeCol]);
                if (tf.from && t < tf.from) return false;
                if (tf.to && t > tf.to) return false;
            }
            if (valCol !== -1 && bounded) {
                const v = r[valCol];
                if (v == null) return false;  // a null value fails any bound
                if (!Number.isNaN(min) && v < min) return false;
                if (!Number.isNaN(max) && v > max) return false;
            }
            return true;
        });
    }

    /** A sorted copy: nulls last, numbers by value, other values by localeCompare. */
    function sortRows(rows, sort) {
        if (!sort) return rows;
        const { col, dir } = sort;
        return [...rows].sort((a, b) => {
            const va = a[col], vb = b[col];
            if (va == null) return 1;
            if (vb == null) return -1;
            if (typeof va === 'number' && typeof vb === 'number') return (va - vb) * dir;
            return String(va).localeCompare(String(vb)) * dir;
        });
    }

    // The Excel model: a ticked box is included; no entry means all ticked.
    function toggle(tf, ci, value, allValues, checked) {
        const set = tf.cols[ci] ||= new Set(allValues);
        if (checked) set.add(value); else set.delete(value);
        if (set.size === allValues.length) delete tf.cols[ci];
    }

    function selectAll(tf, ci) { delete tf.cols[ci]; }

    /** An explicit empty selection: no rows match. */
    function selectNone(tf, ci) { tf.cols[ci] = new Set(); }

    /** DP-11: the columns of `cols` that hold one non-null value in all rows. */
    const constantCols = (rows, cols) => cols.filter(ci => rows.length > 0
        && rows[0][ci] != null && rows.every(r => r[ci] === rows[0][ci]));

    return { newFilter, isActive, colActive, applyFilter, sortRows, constantCols, toggle, selectAll, selectNone };
})();

if (typeof module !== 'undefined' && module.exports) module.exports = TableFilterCore;
