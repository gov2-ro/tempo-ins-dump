/**
 * DP-04: dev notes. A small feedback tool for the site owner: records the page URL and a comment,
 * keeps the notes in this browser's localStorage, exports/imports CSV. No server, no network.
 * Loaded by site-chrome.js only when the tool is on (localhost, or after ?devnotes=1).
 * `DevNotes` (pure functions + storage) is also used by notes-page.js and loaded by Node tests.
 */
const DevNotes = (() => {
    const KEY = 'tempo.devnotes.v1', UI_KEY = 'tempo.devnotes.ui';
    const FIELDS = ['id', 'created', 'url', 'title', 'comment', 'selection', 'viewport', 'status', 'selector'];
    const TXT = {
        ro: { btn: '✎ Notă', ph: 'Comentariu despre această pagină…', save: 'Salvează', cancel: 'Anulează', quote: 'Citat',
              saved: 'Salvat', notes: 'note', list: 'Lista', fail: 'Nu se poate scrie în stocarea browserului. Textul rămâne aici; copiați-l.',
              collapse: 'Restrânge', expand: 'Notă' },
        en: { btn: '✎ Note', ph: 'Comment about this page…', save: 'Save', cancel: 'Cancel', quote: 'Quote',
              saved: 'Saved', notes: 'notes', list: 'List', fail: 'Cannot write to browser storage. The text stays here; copy it.',
              collapse: 'Collapse', expand: 'Note' },
    };
    const lang = () => {
        let l = 'ro';
        try { l = new URLSearchParams(location.search).get('lang') || localStorage.getItem('lens_lang') || 'ro'; } catch (e) { /* ignore */ }
        return l === 'en' ? 'en' : 'ro';      // dev notes are ro/en only: hu reads ro
    };

    function load() {
        try {
            const v = JSON.parse(localStorage.getItem(KEY) || '[]');
            return Array.isArray(v) ? v : [];
        } catch (e) { return []; }
    }
    /** true when the write worked */
    function store(list) {
        try { localStorage.setItem(KEY, JSON.stringify(list)); return true; } catch (e) { return false; }
    }
    const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
    function create(comment, selection) {
        return { id: newId(), created: new Date().toISOString(), url: location.href, title: document.title,
                 comment, selection: selection || '', viewport: `${innerWidth}×${innerHeight}`, status: 'open', selector: '' };
    }

    const quoteCell = (v) => {
        const s = v == null ? '' : String(v);
        return /[",\r\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
    };
    /** RFC 4180, CRLF rows, UTF-8 BOM so Excel reads the diacritics. */
    function toCsv(notes) {
        const rows = [FIELDS.join(',')].concat(notes.map((n) => FIELDS.map((f) => quoteCell(n[f])).join(',')));
        return '﻿' + rows.join('\r\n') + '\r\n';
    }
    function parseCsv(text) {
        text = String(text).replace(/^﻿/, '');
        const rows = []; let row = [], cell = '', q = false;
        for (let i = 0; i < text.length; i++) {
            const c = text[i];
            if (q) {
                if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c;
            } else if (c === '"') q = true;
            else if (c === ',') { row.push(cell); cell = ''; }
            else if (c === '\n' || c === '\r') {
                if (c === '\r' && text[i + 1] === '\n') i++;
                row.push(cell); cell = ''; rows.push(row); row = [];
            } else cell += c;
        }
        if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
        const head = rows.shift() || [];
        return rows.filter((r) => r.some((x) => x !== '')).map((r) => {
            const n = {};
            head.forEach((h, k) => { n[h] = r[k] == null ? '' : r[k]; });
            return n;
        });
    }
    /** Add imported notes whose id is new; an existing note stays as it is. */
    function merge(existing, imported) {
        const ids = new Set(existing.map((n) => n.id));
        const added = [];
        for (const raw of imported) {
            if (!raw.id || ids.has(raw.id)) continue;
            const n = {}; FIELDS.forEach((f) => { n[f] = raw[f] == null ? '' : String(raw[f]); });
            n.status = n.status === 'done' ? 'done' : 'open';
            ids.add(n.id); added.push(n);
        }
        return { notes: existing.concat(added), added: added.length };
    }
    function toMarkdown(notes) {
        return notes.map((n) => `- [${n.status === 'done' ? 'x' : ' '}] ${n.comment.replace(/\s*\n\s*/g, ' ')} (${n.url})`).join('\n');
    }

    // ---- the floating button and panel (browser only) ----
    function widget() {
        if (document.getElementById('dn-root')) return;
        const t = TXT[lang()];
        let ui = { corner: 'br', collapsed: false };
        try { ui = Object.assign(ui, JSON.parse(localStorage.getItem(UI_KEY) || '{}')); } catch (e) { /* ignore */ }
        const saveUi = () => { try { localStorage.setItem(UI_KEY, JSON.stringify(ui)); } catch (e) { /* ignore */ } };
        const css = document.createElement('style');
        css.textContent = `#dn-root{position:fixed;z-index:2147483000;font:13px/1.4 Inter,system-ui,sans-serif}
#dn-root button{font:inherit;cursor:pointer;border-radius:6px;border:1px solid var(--border,#888);background:var(--bg-2,#fff);color:var(--text-0,#111)}
#dn-btn{padding:.35rem .7rem;touch-action:none;box-shadow:0 2px 8px rgba(0,0,0,.25)}
#dn-col{padding:.35rem .5rem;margin-left:.25rem}
#dn-root.dn-dot #dn-btn{width:28px;height:28px;padding:0;border-radius:50%;font-size:0}
#dn-root.dn-dot #dn-btn::before{content:'✎';font-size:13px}
#dn-root.dn-dot #dn-col{display:none}
#dn-panel{position:absolute;width:min(320px,calc(100vw - 24px));padding:.6rem;border-radius:8px;border:1px solid var(--border,#888);background:var(--bg-1,var(--bg-2,#fff));color:var(--text-0,#111);box-shadow:0 4px 16px rgba(0,0,0,.3)}
#dn-panel textarea{width:100%;box-sizing:border-box;min-height:5rem;font:inherit;background:var(--bg-0,#fff);color:inherit;border:1px solid var(--border,#888);border-radius:6px;padding:.4rem}
#dn-panel .dn-row{display:flex;gap:.4rem;align-items:center;margin-top:.4rem}
#dn-panel .dn-q{margin:0 0 .4rem;color:var(--text-2,#666);font-size:12px;max-height:4rem;overflow:auto}
#dn-panel .dn-err{color:#c0392b}
#dn-panel a{color:var(--accent,#06c)}`;
        document.head.appendChild(css);
        const root = document.createElement('div'); root.id = 'dn-root'; root.setAttribute('aria-label', 'dev notes');
        root.innerHTML = `<div id="dn-panel" hidden></div><button id="dn-btn" type="button" title="${t.expand}">${t.btn}</button><button id="dn-col" type="button" title="${t.collapse}" aria-label="${t.collapse}">–</button>`;
        document.body.appendChild(root);
        const btn = root.querySelector('#dn-btn'), panel = root.querySelector('#dn-panel');
        let sel = '';
        function place() {
            root.classList.toggle('dn-dot', ui.collapsed);
            const v = ui.corner[0] === 't', h = ui.corner[1] === 'l';
            root.style.cssText = `${v ? 'top' : 'bottom'}:12px;${h ? 'left' : 'right'}:12px;`;
            panel.style.cssText = `${v ? 'top' : 'bottom'}:calc(100% + 6px);${h ? 'left' : 'right'}:0;`;
        }
        place();
        const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
        function close() { panel.hidden = true; panel.innerHTML = ''; }
        function open() {
            const q = sel.slice(0, 300);
            panel.hidden = false;
            panel.innerHTML = `${q ? `<p class="dn-q"><b>${t.quote}:</b> ${esc(q)}</p>` : ''}<textarea placeholder="${t.ph}"></textarea>
<div class="dn-row"><button type="button" data-a="save">${t.save}</button><button type="button" data-a="cancel">${t.cancel}</button></div><div class="dn-msg"></div>`;
            const ta = panel.querySelector('textarea'), msg = panel.querySelector('.dn-msg');
            ta.focus();
            const save = () => {
                const comment = ta.value.trim();
                if (!comment) return;
                const list = load(); list.push(create(comment, q));
                if (!store(list)) { msg.innerHTML = `<span class="dn-err">${t.fail}</span>`; return; }
                panel.innerHTML = `<div>${t.saved} · ${list.length} ${t.notes} · <a href="/notes.html${lang() === 'en' ? '?lang=en' : ''}">${t.list}</a></div>`;
                setTimeout(() => { if (!panel.querySelector('textarea')) close(); }, 4000);
            };
            panel.querySelector('[data-a=save]').onclick = save;
            panel.querySelector('[data-a=cancel]').onclick = close;
            ta.onkeydown = (e) => {
                if (e.key === 'Escape') close();
                else if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); save(); }
            };
        }
        // drag to another corner; a click without movement opens the panel
        let drag = null;
        btn.addEventListener('pointerdown', (e) => {
            sel = String(getSelection() || '').trim();
            drag = { x: e.clientX, y: e.clientY, moved: false };
            btn.setPointerCapture(e.pointerId);
        });
        btn.addEventListener('pointermove', (e) => {
            if (!drag) return;
            if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) > 6) drag.moved = true;
            if (drag.moved) root.style.cssText = `left:${e.clientX - 20}px;top:${e.clientY - 14}px;`;
        });
        btn.addEventListener('pointerup', (e) => {
            const d = drag; drag = null;
            if (!d) return;
            if (d.moved) {
                ui.corner = (e.clientY < innerHeight / 2 ? 't' : 'b') + (e.clientX < innerWidth / 2 ? 'l' : 'r');
                saveUi(); place();
            } else if (ui.collapsed) { ui.collapsed = false; saveUi(); place(); }
            else if (panel.hidden) open(); else close();
        });
        btn.addEventListener('mousedown', (e) => e.preventDefault()); // keep the page selection
        root.querySelector('#dn-col').onclick = () => { close(); ui.collapsed = true; saveUi(); place(); };
    }

    return { KEY, FIELDS, TXT, lang, load, store, create, toCsv, parseCsv, merge, toMarkdown, widget };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = DevNotes;
else if (typeof window !== 'undefined') {
    window.DevNotes = DevNotes;
    if (!document.body || !document.body.hasAttribute('data-dn-page')) {
        if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', DevNotes.widget);
        else DevNotes.widget();
    }
}
