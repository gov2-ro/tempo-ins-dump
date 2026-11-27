/**
 * Annotation layer for dashboard v2 tiles.
 *
 * Applies precomputed dataset_trends signals (breakpoint years, peak/trough)
 * onto a rendered ECharts instance via markLine/markPoint merge. Safe no-op
 * for charts without a category x-axis (maps, pyramids).
 */

function applyAnnotations(chart, annotations) {
    if (!chart || !annotations?.length || typeof chart.getOption !== 'function') return;

    let opt;
    try { opt = chart.getOption(); } catch { return; }
    const xAxis = Array.isArray(opt.xAxis) ? opt.xAxis[0] : null;
    if (!xAxis || xAxis.type !== 'category' || !Array.isArray(xAxis.data)) return;

    const xData = xAxis.data.map(String);
    const findIdx = year => {
        const y = String(year);
        return xData.findIndex(x => x === y || x.endsWith(y));
    };
    const singleSeries = (opt.series || []).length === 1;

    const markLineData = [];
    const markPointData = [];

    for (const a of annotations) {
        if (a.type === 'breakpoint') {
            const i = findIdx(a.year);
            if (i >= 0) {
                markLineData.push({
                    xAxis: xData[i],
                    label: { formatter: String(a.year), position: 'end',
                             rotate: 0, fontSize: 10, color: '#9ca3af' },
                });
            }
        } else if ((a.type === 'peak' || a.type === 'trough') && singleSeries) {
            const i = findIdx(a.year);
            const raw = opt.series[0].data?.[i];
            const v = raw != null && typeof raw === 'object' ? raw.value : raw;
            if (i >= 0 && v != null) {
                markPointData.push({
                    coord: [i, v],
                    value: a.type === 'peak' ? 'max' : 'min',
                    symbol: 'pin',
                    symbolSize: 34,
                    itemStyle: { color: a.type === 'peak' ? '#34d399' : '#f87171', opacity: 0.85 },
                    label: { fontSize: 8.5, color: '#fff' },
                });
            }
        }
    }

    if (!markLineData.length && !markPointData.length) return;

    const patch = {};
    if (markLineData.length) {
        patch.markLine = {
            silent: true,
            symbol: 'none',
            lineStyle: { type: 'dashed', color: '#9ca3af', opacity: 0.7, width: 1 },
            data: markLineData,
        };
    }
    if (markPointData.length) {
        patch.markPoint = { silent: true, data: markPointData };
    }
    // Series-index merge: attaches to the first series, leaves the rest as-is
    chart.setOption({ series: [patch] });
}

/**
 * DP-07: a dashed line between the last old and the first new period of a recorded series
 * break (curated `series_break` note). Does not change data. The side rule is
 * NumberCore.sameSegment (one rule for the page and the share card).
 *
 * breakPosition(cats, parsedOf, breaks): cats = category labels in axis order;
 * parsedOf(cat) = {year, month, quarter}; breaks = notes' `data` objects with a note `text`.
 * Returns [{ x: fractional category index, note }] for each break inside the axis.
 */
function breakPositions(cats, parsedOf, breaks, core) {
    core = core || (typeof NumberCore !== 'undefined' ? NumberCore : null);
    if (!core || !cats?.length || !breaks?.length) return [];
    const periods = cats.map((c, i) => ({ value: String(i), parsed: parsedOf(c) || {} }));
    const out = [];
    for (const b of breaks) {
        const kept = core.sameSegment(periods, '0', [b]).periods;
        // the first category's side must be a leading run: [0..k-1]
        if (kept.length === periods.length || !kept.length || kept.length >= periods.length) continue;
        if (!kept.every((p, i) => p.value === String(i))) continue;
        out.push({ x: kept.length - 0.5, note: b });
    }
    return out;
}

/** DP-08: the notes of the break lines next to category `dataIndex`. A line at x = k - 0.5
 *  touches the last old category (k - 1) and the first new one (k). */
function breakNoteAt(dataIndex, positions) {
    return (positions || [])
        .filter(p => Math.floor(p.x) === dataIndex || Math.ceil(p.x) === dataIndex)
        .map(p => p.note);
}

if (typeof module !== 'undefined' && module.exports) module.exports = { applyAnnotations, breakPositions, breakNoteAt };
