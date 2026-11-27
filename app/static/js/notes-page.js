/** DP-04: the dev-notes list page (notes.html). Shows nothing but the "how to turn it on" hint when the tool is off. */
(async () => {
    const root = document.getElementById('dn-page');
    const L = {
        ro: { title: 'Note de dezvoltare', off: 'Instrumentul este oprit pe acest site. Deschideți orice pagină cu', off2: 'ca să-l porniți (și cu ?devnotes=0 ca să-l opriți).',
              filter: 'Filtrează…', open: 'deschise', done: 'făcute', all: 'toate', exp: 'Export CSV', imp: 'Import CSV', md: 'Copiază ca Markdown',
              time: 'Data', page: 'Pagina', comment: 'Comentariu', sel: 'Selecție', status: 'Stare', toDone: 'Marchează făcut', toOpen: 'Redeschide',
              edit: 'Editează', del: 'Șterge', sure: 'Sigur?', yes: 'Da, șterge', no: 'Nu', save: 'Salvează', cancel: 'Anulează',
              empty: 'Nicio notă.', added: 'adăugate', copied: 'Copiat', notes: 'note', failw: 'Nu se poate scrie în stocarea browserului.' },
        en: { title: 'Dev notes', off: 'The tool is off on this site. Open any page with', off2: 'to turn it on (and ?devnotes=0 to turn it off).',
              filter: 'Filter…', open: 'open', done: 'done', all: 'all', exp: 'Export CSV', imp: 'Import CSV', md: 'Copy as Markdown',
              time: 'Time', page: 'Page', comment: 'Comment', sel: 'Selection', status: 'Status', toDone: 'Mark done', toOpen: 'Reopen',
              edit: 'Edit', del: 'Delete', sure: 'Sure?', yes: 'Yes, delete', no: 'No', save: 'Save', cancel: 'Cancel',
              empty: 'No notes.', added: 'added', copied: 'Copied', notes: 'notes', failw: 'Cannot write to browser storage.' },
    };
    // Imported CSV is untrusted: only http(s) links, never javascript: or data:.
    const safeUrl = (u) => { try { const x = new URL(String(u), location.href); return /^https?:$/.test(x.protocol) ? x.href : '#'; } catch { return '#'; } };
    const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const DN = window.devNotesLoad ? await window.devNotesLoad() : null;
    const t = L[DN ? DN.lang() : (new URLSearchParams(location.search).get('lang') === 'en' ? 'en' : 'ro')];
    if (!DN) {
        root.innerHTML = `<div class="dn-off"><h1>${t.title}</h1><p>${t.off} <code>?devnotes=1</code> ${t.off2}</p></div>`;
        return;
    }
    let notes = DN.load(), q = '', st = 'open', editing = null, confirming = null, msg = '';
    const commit = () => { if (!DN.store(notes)) msg = t.failw; render(); };
    const fmt = (iso) => (iso || '').replace('T', ' ').slice(0, 16);

    function render() {
        const ql = q.toLowerCase();
        const rows = notes.filter((n) => (st === 'all' || n.status === st)
            && (!ql || [n.comment, n.selection, n.title, n.url].join(' ').toLowerCase().includes(ql)))
            .sort((a, b) => (b.created > a.created ? 1 : -1));
        const body = rows.map((n) => {
            const comment = editing === n.id
                ? `<textarea data-ed="${esc(n.id)}">${esc(n.comment)}</textarea><div class="acts"><button data-a="esave" data-id="${esc(n.id)}">${t.save}</button><button data-a="ecancel">${t.cancel}</button></div>`
                : esc(n.comment).replace(/\n/g, '<br>');
            const del = confirming === n.id
                ? `${t.sure} <button data-a="dyes" data-id="${esc(n.id)}">${t.yes}</button><button data-a="dno">${t.no}</button>`
                : `<button data-a="del" data-id="${esc(n.id)}">${t.del}</button>`;
            return `<tr class="${n.status === 'done' ? 'done' : ''}"><td class="nw">${esc(fmt(n.created))}<br><span class="quote">${esc(n.viewport)}</span></td>
<td><a href="${esc(safeUrl(n.url))}">${esc(n.title || n.url)}</a><br><span class="quote">${esc(n.url)}</span></td>
<td>${comment}</td><td class="quote">${esc(n.selection)}</td><td class="nw">${esc(n.status === 'done' ? t.done : t.open)}</td>
<td><div class="acts"><button data-a="tog" data-id="${esc(n.id)}">${n.status === 'done' ? t.toOpen : t.toDone}</button><button data-a="edit" data-id="${esc(n.id)}">${t.edit}</button>${del}</div></td></tr>`;
        }).join('');
        const sel = (v, l) => `<option value="${v}"${st === v ? ' selected' : ''}>${l}</option>`;
        root.innerHTML = `<h1>${t.title} <span class="dn-status">${notes.length} ${t.notes}</span></h1>
<div class="dn-bar"><input type="search" id="dn-q" placeholder="${t.filter}" value="${esc(q)}">
<select id="dn-st" aria-label="${t.status}">${sel('open', t.open)}${sel('done', t.done)}${sel('all', t.all)}</select>
<button data-a="exp">${t.exp}</button><button data-a="imp">${t.imp}</button><button data-a="md">${t.md}</button>
<input type="file" id="dn-file" accept=".csv,text/csv" hidden><span class="dn-status" id="dn-msg">${esc(msg)}</span></div>
<div class="dn-wrap">${rows.length ? `<table><thead><tr><th>${t.time}</th><th>${t.page}</th><th>${t.comment}</th><th>${t.sel}</th><th>${t.status}</th><th></th></tr></thead><tbody>${body}</tbody></table>` : `<p>${t.empty}</p>`}</div>`;
        const qi = document.getElementById('dn-q');
        qi.oninput = () => { q = qi.value; const pos = qi.selectionStart; render(); const n = document.getElementById('dn-q'); n.focus(); n.setSelectionRange(pos, pos); };
        document.getElementById('dn-st').onchange = (e) => { st = e.target.value; render(); };
        document.getElementById('dn-file').onchange = async (e) => {
            const f = e.target.files[0]; if (!f) return;
            const r = DN.merge(notes, DN.parseCsv(await f.text()));
            notes = r.notes; msg = `${r.added} ${t.added}`; commit();
        };
    }

    root.addEventListener('click', (e) => {
        const b = e.target.closest('button[data-a]'); if (!b) return;
        const id = b.dataset.id, n = notes.find((x) => x.id === id);
        msg = '';
        switch (b.dataset.a) {
            case 'tog': n.status = n.status === 'done' ? 'open' : 'done'; commit(); break;
            case 'edit': editing = id; render(); break;
            case 'ecancel': editing = null; render(); break;
            case 'esave': n.comment = root.querySelector(`textarea[data-ed="${id}"]`).value.trim() || n.comment; editing = null; commit(); break;
            case 'del': confirming = id; render(); break;
            case 'dno': confirming = null; render(); break;
            case 'dyes': notes = notes.filter((x) => x.id !== id); confirming = null; commit(); break;
            case 'imp': document.getElementById('dn-file').click(); break;
            case 'exp': {
                const a = document.createElement('a');
                a.href = URL.createObjectURL(new Blob([DN.toCsv(notes)], { type: 'text/csv;charset=utf-8' }));
                a.download = `devnotes-${location.hostname}-${new Date().toISOString().slice(0, 10)}.csv`;
                document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
                break;
            }
            case 'md': {
                const text = DN.toMarkdown(notes.filter((x) => st === 'all' || x.status === st));
                (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(() => { msg = t.copied; render(); }, () => { msg = text; render(); });
                break;
            }
        }
    });
    render();
})();
