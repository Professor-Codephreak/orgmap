/* Injective developer map. A classic script, so index.html also opens straight from disk.
   Content comes from data/view.js, written by scripts/build_view.py. All text is added as
   text nodes, never as HTML, because titles and descriptions come from other people's pages. */
(() => {
  'use strict';
  const V = window.VIEW, $ = (s, root = document) => root.querySelector(s);
  const main = $('#main'), nav = $('#nav'), input = $('#q'), menu = $('.menu'), status = $('#status');
  if (!V) {
    main.textContent = 'data/view.js is missing. Run python3 scripts/build_view.py, then reload this page.';
    return;
  }

  const el = (tag, props = {}, ...kids) => {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(props)) {
      if (v === false || v == null) continue;
      if (k in node && k !== 'list') node[k] = v; else node.setAttribute(k, v);
    }
    node.append(...kids.flat(Infinity).filter(k => k != null));
    return node;
  };
  const slug = s => s.toLowerCase().replace(/[^\p{L}\p{N}_\- ]/gu, '').replace(/ /g, '-');
  const plain = s => s.replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').replace(/[*`]/g, '');
  const groups = items => {
    const out = new Map();
    for (const i of items) out.has(i.group) ? out.get(i.group).push(i) : out.set(i.group, [i]);
    return [...out];
  };

  /* Links: docs are green, code is rose, and links between guides stay in this view. */
  function link(href, ...kids) {
    if (!/^https?:/.test(href)) {
      const [, file, anchor] = href.match(/^(?:docs\/)?([\w-]+)\.md(?:#(.*))?$/) || [];
      if (file === 'docs-map') return el('a', { href: '#docs' + (anchor ? '/' + anchor : '') }, kids);
      if (V.guides.some(g => g.id === file)) return el('a', { href: '#' + file + (anchor ? '/' + anchor : '') }, kids);
      if (href[0] === '#') return el('a', { href: '#' + route().page + '/' + href.slice(1) }, kids);
      return el('a', { href: href.replace(/^\.\.\//, '') }, kids);
    }
    const host = new URL(href).hostname;
    const side = host === 'github.com' ? 'to-code' : /^(docs|api)\.injective\./.test(host) ? 'to-docs' : '';
    return el('a', { href, className: side, target: '_blank', rel: 'noopener' }, kids);
  }

  /* Markdown: only what the guides use. */
  const copyable = s => /^(https?|wss?):\/\/|^0x[0-9a-fA-F]{40}$|^[\w.-]+\.network:\d+$/.test(s);
  function inline(text, inTable) {
    const out = [], re = /`([^`]+)`|\*\*(.+?)\*\*|\[((?:`[^`]*`|[^\]])+)\]\(([^)\s]+)\)/g;
    let at = 0, m;
    while ((m = re.exec(text))) {
      out.push(text.slice(at, m.index));
      at = re.lastIndex;
      if (m[1] != null) out.push(inTable && copyable(m[1])
        ? el('button', { type: 'button', className: 'copy', title: 'Copy' }, m[1]) : el('code', {}, m[1]));
      else if (m[2] != null) out.push(el('strong', {}, inline(m[2], inTable)));
      else out.push(link(m[4], inline(m[3])));
    }
    out.push(text.slice(at));
    return out.filter(x => x !== '');
  }
  function markdown(md) {
    const out = [], lines = md.split('\n');
    const take = test => { const got = []; while (lines.length && test(lines[0])) got.push(lines.shift()); return got; };
    while (lines.length) {
      const line = lines[0];
      let m;
      if (!line.trim()) lines.shift();
      else if ((m = line.match(/^(#{1,3}) (.+)/))) {
        lines.shift();
        out.push(el('h' + m[1].length, { id: slug(plain(m[2])) }, inline(m[2])));
      } else if (line.startsWith('```')) {
        lines.shift();
        out.push(el('pre', { tabIndex: 0 }, el('code', {}, take(l => !l.startsWith('```')).join('\n'))));
        lines.shift();
      } else if (line[0] === '|') {
        const [head, , ...body] = take(l => l[0] === '|')
          .map(r => r.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim()));
        out.push(el('div', { className: 'scroll' }, el('table', {},
          el('thead', {}, el('tr', {}, head.map(c => el('th', { scope: 'col' }, inline(c))))),
          el('tbody', {}, body.map(r => el('tr', {}, r.map(c => el('td', {}, inline(c, true)))))))));
      } else if (line.startsWith('> ')) {
        out.push(el('blockquote', {}, el('p', {}, inline(take(l => l[0] === '>').map(l => l.slice(2)).join(' ')))));
      } else if (line.startsWith('- ')) {
        out.push(el('ul', {}, take(l => l.startsWith('- ')).map(l => el('li', {}, inline(l.slice(2))))));
      } else out.push(el('p', {}, inline(take(l => l.trim() && !/^(#|\||> |- |```)/.test(l)).join(' '))));
    }
    return out;
  }

  /* Pages. Each returns its content; `subs` lists the sections shown in the sidebar. */
  const hit = (text, words) => {
    if (!words) return [text];
    const re = new RegExp('(' + words.map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'gi');
    return text.split(re).map((s, i) => (i % 2 ? el('mark', {}, s) : s)).filter(s => s !== '');
  };
  const prose = (text, words) => text.split(/`([^`]+)`/).map((s, i) => (i % 2 ? el('code', {}, hit(s, words)) : hit(s, words)));
  const docRow = (d, words) => el('li', {}, link(d.url, hit(d.title, words)),
    el('div', {}, prose(d.desc, words), words && el('small', {}, d.group)));
  const repoRow = (r, words) => {
    const facts = [r.lang, 'updated ' + r.pushed, r.archived && 'archived',
      r.isFork && (r.fork ? 'fork of ' + r.fork : 'fork')].filter(Boolean).join(', ');
    const name = r.name.replace(/^InjectiveLabs\//, '');
    return el('li', {}, link(r.url, hit(name, words)),
      el('div', {}, prose(r.desc || 'No description', words), el('small', {}, facts[0].toUpperCase() + facts.slice(1))));
  };
  const listing = (items, row) => groups(items).flatMap(([name, list]) => [
    el('h2', { id: slug(name) }, name, el('span', { className: 'n' }, String(list.length))),
    el('ul', { className: 'rows' }, list.map(i => row(i)))]);

  const show = { forks: true, archived: true };
  const shownRepos = () => V.repos.filter(r => (show.forks || !r.isFork) && (show.archived || !r.archived));

  function home() {
    const side = (cls, text) => el('td', { className: cls }, inline(text));
    return [
      el('h1', {}, 'What are you building?'),
      el('div', { className: 'scroll' }, el('table', { className: 'book' },
        el('thead', {}, el('tr', {}, el('th', { className: 'd', scope: 'col' }, 'Read first'),
          el('th', { className: 'g', scope: 'col' }, 'Goal'), el('th', { className: 'c', scope: 'col' }, 'Start from'))),
        el('tbody', {}, V.goals.map(([goal, docs, code]) =>
          el('tr', {}, side('d', docs), el('th', { className: 'g', scope: 'row' }, goal), side('c', code)))))),
      el('h2', { id: 'before' }, 'Know before you start'),
      ...markdown(V.before),
    ];
  }
  function docs() {
    return [el('h1', {}, `All ${V.docs.length} docs pages`),
      el('p', {}, 'Every English page on docs.injective.network. Add .md to any address to get it as plain text.'),
      ...listing(V.docs, docRow)];
  }
  function repos() {
    const toggle = (key, label) => el('label', {}, el('input', {
      type: 'checkbox', checked: show[key],
      onchange: e => { show[key] = e.target.checked; draw(); $(`[data-key=${key}]`).focus(); }, 'data-key': key,
    }), label);
    const list = shownRepos();
    return [el('h1', {}, list.length === V.repos.length ? `All ${list.length} repositories` : `${list.length} of ${V.repos.length} repositories`),
      el('p', {}, 'Names without an owner belong to InjectiveLabs. See also the ',
        el('a', { href: 'maps/site/InjectiveLabs.html' }, 'tile map of InjectiveLabs'), '.'),
      el('fieldset', { className: 'toggles' }, el('legend', { className: 'hidden' }, 'Show'),
        toggle('forks', 'Show forks'), toggle('archived', 'Show archived')),
      ...listing(list, repoRow)];
  }

  /* Search: every word must match; title matches come first. */
  const sections = V.guides.flatMap(g => g.md.split(/^(?=#{1,2} )/m).map(part => {
    const [head, ...rest] = part.split('\n'), title = plain(head.replace(/^#+ /, ''));
    return { title, guide: g.label, href: '#' + g.id + (head.startsWith('## ') ? '/' + slug(title) : ''),
      text: plain(rest.join(' ')).replace(/[|\s]+|-{3,}/g, ' ') };
  }));
  function find(items, words, title, body) {
    return items.map(item => {
      const t = title(item).toLowerCase(), all = t + ' ' + body(item).toLowerCase();
      if (!words.every(w => all.includes(w))) return null;
      const score = words.reduce((n, w) => n + (t.includes(w) ? 2 : 0) + (t.split(/[^a-z0-9]+/).includes(w) ? 2 : 0), 0)
        + (t === words.join(' ') ? 5 : 0);
      return { item, score };
    }).filter(Boolean).sort((a, b) => b.score - a.score).map(x => x.item);
  }
  function search(q) {
    const words = q.toLowerCase().split(/\s+/).filter(Boolean), MAX = 25;
    const snippet = text => {
      const at = Math.max(0, Math.min(...words.map(w => text.toLowerCase().indexOf(w)).filter(i => i >= 0), text.length) - 60);
      return at >= text.length - 60 ? text.slice(0, 150) : (at ? '…' : '') + text.slice(at, at + 150).trim() + '…';
    };
    const found = [
      ['Guides', find(sections, words, s => s.title, s => s.guide + ' ' + s.text), s => el('li', {},
        el('a', { href: s.href }, hit(s.title, words)), el('div', {}, hit(snippet(s.text), words), el('small', {}, s.guide)))],
      ['Docs pages', find(V.docs, words, d => d.title, d => `${d.desc} ${d.group} ${d.url.slice(31)}`), d => docRow(d, words)],
      ['Repositories', find(V.repos, words, r => r.name, r => `${r.desc} ${r.lang} ${r.group} ${r.fork}`), r => repoRow(r, words)],
    ];
    const total = found.reduce((n, f) => n + f[1].length, 0);
    status.textContent = total === 1 ? '1 result' : `${total} results`;
    if (!total) return [el('h1', {}, `Nothing matches “${q}”`),
      el('p', {}, 'Try fewer or shorter words, or browse the ', el('a', { href: '#docs' }, 'docs pages'), ' and ',
        el('a', { href: '#repos' }, 'repositories'), '.')];
    return [el('h1', {}, `${total === 1 ? '1 result' : total + ' results'} for “${q}”`),
      ...found.filter(f => f[1].length).flatMap(([name, list, row]) => {
        const ul = el('ul', { className: 'rows' }, list.slice(0, MAX).map(row));
        const more = list.length > MAX && el('button', { type: 'button', className: 'more',
          onclick: () => { const rest = list.slice(MAX).map(row); ul.append(...rest); more.remove(); $('a', rest[0]).focus(); } },
        `Show ${list.length - MAX} more`);
        return [el('h2', { id: slug(name) }, name, el('span', { className: 'n' }, String(list.length))), ul, more || null];
      }).filter(Boolean)];
  }

  /* Routing: #page or #page/section, and #search/words. */
  function route() {
    let hash = location.hash.slice(1);
    try { hash = decodeURIComponent(hash); } catch { /* keep the raw text */ }
    const cut = hash.indexOf('/');
    return cut < 0 ? { page: hash || 'home', sub: '' } : { page: hash.slice(0, cut), sub: hash.slice(cut + 1) };
  }
  const titles = { home: 'What are you building?', docs: 'Docs pages', repos: 'Repositories', search: 'Search' };
  let current = null, spy = null;

  function drawNav(page) {
    const subs = page === 'home' || page === 'search' ? [] : [...main.querySelectorAll('h2')];
    const item = (id, label, n) => el('li', {},
      el('a', { href: '#' + id, 'aria-current': id === page && 'page' }, label, n && el('span', { className: 'n' }, String(n))),
      id === page && subs.length ? el('ul', {}, subs.map(h => {
        const n2 = $('.n', h), text = n2 ? h.firstChild.textContent : h.textContent;
        return el('li', {}, el('a', { href: `#${page}/${h.id}`, 'data-sub': h.id }, text, n2 && el('span', { className: 'n' }, n2.textContent)));
      })) : null);
    nav.replaceChildren(
      el('ul', {}, item('home', 'What are you building?'), item('docs', 'Docs pages', V.docs.length), item('repos', 'Repositories', V.repos.length)),
      el('ul', {}, V.guides.map(g => item(g.id, g.label))),
      el('p', { className: 'key' }, el('b', { className: 'd' }, 'Green'), ' links go to docs and ', el('b', { className: 'c' }, 'rose'),
        ' links go to code. Both open in a new tab.'),
      el('p', { className: 'key' }, `Checked ${V.checked}. Not made by Injective.`));
  }
  function watch() {
    if (spy) removeEventListener('scroll', spy);
    const heads = [...main.querySelectorAll('h2')], links = new Map([...nav.querySelectorAll('[data-sub]')].map(a => [a.dataset.sub, a]));
    let on = null, queued = false;
    const mark = () => {
      queued = false;
      const end = innerHeight + scrollY >= document.documentElement.scrollHeight - 2;
      const line = end ? innerHeight : 110;
      const wanted = end && heads.find(h => h.id === route().sub && h.getBoundingClientRect().top >= 0);
      const head = wanted || heads.filter(h => h.getBoundingClientRect().top <= line).pop();
      const next = head && links.get(head.id);
      if (next === on) return;
      if (on) on.removeAttribute('aria-current');
      if ((on = next)) {
        on.setAttribute('aria-current', 'true');
        const a = on.getBoundingClientRect(), box = nav.getBoundingClientRect();
        if (a.top < box.top || a.bottom > box.bottom) nav.scrollTop += a.top - box.top - box.height / 2;
      }
    };
    spy = () => { if (!queued) { queued = true; requestAnimationFrame(mark); } };
    addEventListener('scroll', spy, { passive: true });
    mark();
  }
  function draw() {
    const { page, sub } = route(), guide = V.guides.find(g => g.id === page);
    const body = guide ? markdown(guide.md) : page === 'docs' ? docs() : page === 'repos' ? repos()
      : page === 'search' && sub.trim() ? search(sub.trim()) : home();
    const known = guide || titles[page] ? page : 'home';
    main.replaceChildren(...body);
    drawNav(page === 'search' && !sub.trim() ? 'home' : known);
    watch();
    document.title = (known === 'home' ? '' : (guide ? guide.label : titles[known]) + ' | ') + 'Injective developer map';
  }
  function go(event) {
    const { page, sub } = route();
    if (page === 'main') { history.replaceState(null, '', '#' + (current ? current.key : 'home')); main.focus(); return; }
    const key = page === 'search' ? page + '/' + sub : page, fresh = !current || current.page !== key;
    if (fresh) { draw(); current = { page: key, key }; }
    current.key = location.hash.slice(1) || 'home';
    if (page !== 'search') { input.value = ''; status.textContent = ''; } else if (document.activeElement !== input) input.value = sub;
    nav.classList.remove('open'); menu.setAttribute('aria-expanded', 'false');
    const target = sub && page !== 'search' && document.getElementById(sub);
    if (target) target.scrollIntoView(); else if (fresh) scrollTo(0, 0);
    if (event && document.activeElement !== input) {
      if (target) { target.tabIndex = -1; target.focus({ preventScroll: true }); } else if (fresh) main.focus({ preventScroll: true });
    }
  }

  addEventListener('hashchange', go);
  $('.search').addEventListener('submit', e => { e.preventDefault(); const a = input.value.trim() && $('main .rows a'); if (a) a.focus(); });
  input.addEventListener('input', () => {
    const q = input.value, hash = q.trim() ? '#search/' + encodeURIComponent(q) : '#home';
    // The first letter adds a history entry, so Back returns to the page you searched from.
    if (route().page === 'search') history.replaceState(null, '', hash); else history.pushState(null, '', hash);
    go();
  });
  addEventListener('keydown', e => {
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName);
    if (e.key === '/' && !typing && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); input.focus(); input.select(); }
    if (e.key === 'Escape' && nav.classList.contains('open')) { menu.click(); menu.focus(); }
    if ((e.key === 'ArrowDown' || e.key === 'ArrowUp') && route().page === 'search') {
      const all = [input, ...main.querySelectorAll('.rows a')], at = all.indexOf(document.activeElement);
      const next = all[at + (e.key === 'ArrowDown' ? 1 : -1)];
      if (at >= 0 && next) { e.preventDefault(); next.focus(); }
    }
  });
  menu.addEventListener('click', () => menu.setAttribute('aria-expanded', String(nav.classList.toggle('open'))));
  main.addEventListener('click', async e => {
    const b = e.target.closest('.copy');
    if (!b) return;
    try {
      await navigator.clipboard.writeText(b.textContent);
      b.classList.add('done'); status.textContent = 'Copied';
      setTimeout(() => b.classList.remove('done'), 1200);
    } catch {
      getSelection().selectAllChildren(b); status.textContent = 'Selected. Press Ctrl+C to copy.';
    }
  });
  go();
})();
