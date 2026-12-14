// Draws the accordions from reference.js. A classic script, so index.html also opens straight from disk.
(() => {
  'use strict';
  const D = window.REFERENCE, $ = s => document.querySelector(s), STEP = 150;
  const OWN = 1, PRIVATE = 2, ARCHIVED = 4;
  const el = (tag, cls, ...kids) => { const e = document.createElement(tag); if (cls) e.className = cls; e.append(...kids); return e; };
  const link = (url, text) => { const a = el('a', '', text); a.href = url; return a; };
  const num = n => n.toLocaleString('en-US');
  const item = (org, r, showOrg) => ({ org, r, showOrg, text: `${org}/${r[0]} ${r[1]} ${r[5]}`.toLowerCase() });

  // groups: { title, about, items } or { title, about, groups }
  const bankon = D.bankon.map(([title, refs]) => ({ title, items: refs.map(([o, i]) => item(o, D.orgs[o].rows[i], true)) }));
  const all = D.domains.map(([title, about, orgs]) => ({ title, about,
    groups: orgs.map(o => ({ title: o, about: D.orgs[o].about, url: `https://github.com/${o}`, list: D.orgs[o].list, items: D.orgs[o].rows.map(r => item(o, r, false)) })) }));
  const injective = D.injective.map(([title, rows]) => ({ title, items: rows.map(r => ({ r, text: `injective ${r[0]} ${r[1]} ${r[5]}`.toLowerCase() })) }));
  const rest = D.rest.map(([title, urls]) => ({ title, plain: true, items: urls.map(u => ({ url: u, text: u.toLowerCase() })) }));

  let words = [], ownOnly = false;
  const match = i => words.every(w => i.text.includes(w)) && (!ownOnly || (i.org && i.r[3] & OWN));
  const found = g => g.groups ? g.groups.flatMap(found) : g.items.filter(match);

  function repo({ org, r, showOrg }) {
    const [name, desc, url, flags, lang, up, code] = r, li = el('li', flags & OWN ? 'own' : '');
    const label = showOrg ? `${org}/${name}` : name;
    li.append(flags & PRIVATE ? el('b', '', `${label} 🔒`) : link(url, label));
    if (desc) li.append(el('p', '', desc));
    const m = el('p', 'm'), add = (...x) => { if (m.childNodes.length) m.append(', '); m.append(...x); };
    if (flags & PRIVATE) add('private until release');
    if (up) add('studies ', link(`https://github.com/${up}`, up));
    if (lang) add(lang);
    if (flags & ARCHIVED) add('archived, for reference');
    if (code && !(flags & PRIVATE)) add(link(code, 'browse code'));
    if (m.childNodes.length) li.append(m);
    return li;
  }

  function fill(box, g) {
    if (g.about || g.url) { const p = el('p', 'about', g.about || ''); if (g.url) p.append(g.about ? ' ' : '', link(g.url, g.url.slice(8))); if (g.list) p.append(', ', link(g.list, 'repositories on GitHub')); box.append(p); }
    if (g.groups) return draw(box, g.groups);
    const items = found(g), ul = el('ul', g.plain ? 'plain' : ''); let at = 0;
    const more = el('button', 'more'); more.type = 'button';
    const next = () => {
      const from = at; at = Math.min(at + STEP, items.length);
      ul.append(...items.slice(from, at).map(i => i.r ? repo(i) : el('li', '', link(i.url, i.url.slice(8)))));
      more.textContent = `Show ${num(Math.min(STEP, items.length - at))} more of ${num(items.length)}`; more.hidden = at >= items.length;
      if (from) { const a = ul.children[from].querySelector('a'); if (a) a.focus(); }
    };
    more.onclick = next; box.append(ul, more); next();
  }

  // A group's contents are drawn the first time it opens, so 11,000 links don't slow the page down.
  function draw(box, groups) {
    for (const g of groups) {
      const items = found(g); if (!items.length && (words.length || ownOnly)) continue;
      const own = items.filter(i => i.r && i.r[3] & OWN).length;
      const bar = el('span', g.plain ? '' : 'bar'); bar.setAttribute('aria-hidden', 'true');
      if (!g.plain) { const i = el('i'); i.style.width = `${100 * own / (items.length || 1)}%`; bar.append(i); bar.title = `${num(own)} original, ${num(items.length - own)} forks`; }
      const s = el('summary', '', el('span', 't', g.title), bar, el('span', 'n', num(items.length)));
      const d = el('details', '', s);
      d.addEventListener('toggle', () => { if (d.open && d.children.length === 1) { const b = el('div'); d.append(b); fill(b, g); } });
      box.append(d);
    }
  }

  function render() {
    const searching = words.length > 0; let hits = 0;
    for (const [id, groups] of [['bankon', bankon], ['all', all], ['injective', injective], ['rest', rest]]) {
      const box = $(`#${id} .list`); box.replaceChildren(); draw(box, groups);
      $(`#${id}`).hidden = !box.children.length;
      if (id !== 'bankon') hits += groups.flatMap(found).length;
      if (searching && box.children.length && box.children.length <= 3) box.firstElementChild.open = true;
    }
    $('#status').textContent = !searching && !ownOnly ? '' : hits ? `${num(hits)} ${hits === 1 ? 'match' : 'matches'}. Open a group to see them.` : 'No matches. Try fewer or shorter words.';
  }

  const count = all.flatMap(found).length;
  $('#intro').textContent = `${num(bankon.flatMap(found).length)} BANKON repositories by topic, then all ${num(count)} repositories by domain and organization, then ${num(injective.flatMap(found).length)} for Injective. The map holds ${num(D.links)} GitHub links. Each research fork names the project it studies.`;
  let timer;
  const read = () => { words = $('#q').value.toLowerCase().split(/\s+/).filter(Boolean); ownOnly = $('#own').checked; render(); };
  $('#q').addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => { history.replaceState(null, '', $('#q').value ? `#q=${encodeURIComponent($('#q').value)}` : location.pathname); read(); }, 150); });
  $('#own').addEventListener('change', read);
  $('#close').addEventListener('click', () => document.querySelectorAll('details[open]').forEach(d => { d.open = false; }));
  const m = location.hash.match(/^#q=(.*)/); if (m) { try { $('#q').value = decodeURIComponent(m[1]); } catch { /* not a valid search, so start empty */ } }
  read();
})();
