#!/usr/bin/env python3
"""Build the org map from data.json (written by fetch.py)."""
import json, os, re
from datetime import datetime, timezone

d = json.load(open('data.json'))
# private-orgs.json: logins that must never be published, as a JSON list. It stays out of git, and the build
# stops without it so that an organization kept private cannot be published by accident. Use [] for none.
if not os.path.exists('private-orgs.json'):
    raise SystemExit('private-orgs.json is missing: list the organizations to leave out, or write [] for none')
HIDE = {o.lower() for o in json.load(open('private-orgs.json'))}
for g in d.values():
    for login in [l for l in g if l.lower() in HIDE]: del g[login]

# Private repositories never reach the public map. Their name, description and address go to privatemap/,
# which stays out of git here and is pushed to the private PrivateMap/privatemap repository; then they are dropped.
PRIV = {kind: {login: [{'name': r['name'], 'description': r['description'], 'url': r['html_url'], 'pushed_at': r.get('pushed_at')}
                      for r in v['repos'] if r['private']] for login, v in g.items()} for kind, g in d.items()}
PRIV = {kind: {l: rs for l, rs in g.items() if rs} for kind, g in PRIV.items()}
os.makedirs('privatemap', exist_ok=True)
json.dump(PRIV, open('privatemap/privatemap.json', 'w'), indent=1, ensure_ascii=False)
P = ['# privatemap', '', 'Private repositories kept off the public orgmap: name, description and address.', '']
for kind, g in PRIV.items():
    for login, rs in sorted(g.items(), key=lambda x: x[0].lower()):
        P += [f'## {login}', '', '| Repository | Description |', '|---|---|']
        P += [f"| [{r['name']}]({r['url']}) | {(r['description'] or '').replace('|', '\\|').replace(chr(10), ' ')} |" for r in rs] + ['']
open('privatemap/README.md', 'w').write('\n'.join(P))
for g in d.values():
    for v in g.values(): v['repos'] = [r for r in v['repos'] if not r['private']]
GH = 'https://github.com'
os.makedirs('map', exist_ok=True)

def esc(s):
    return (s or '').replace('|', '\\|').replace('\n', ' ').replace('<', '&lt;').strip()

def brief(s, n=100):
    s = esc(s)
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '…'

def rbrief(s, n=100):
    s = ' '.join((s or '').split())
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '…'

def url(u):
    u = (u or '').strip().split()[0] if (u or '').strip() else ''
    if not u: return ''
    if not re.match(r'^https?://', u): u = 'https://' + u
    return u

# Websites set on GitHub that no browser can open (checked 2026-12-13): shown as text, not as links.
# .dao and .crypto are blockchain names, 0x… is an address, the rest no longer exist in DNS.
DEAD_SITES = {'deltav.exchange', 'deltav.world', 'dmg.finance', 'brobot.dmg.finance', 'awesome.ipfs.io', 'glmr.pythai.net'}

# bankon.me is retired for good and out of the owner's hands, so it is never linked; the work continues here.
RETIRED = {'bankon.me': 'https://bankon.pythai.net'}

def retired(u):
    host = re.sub(r'^https?://(www\.)?', '', u).split('/')[0].lower()
    return f"`{host}` (retired) → [{RETIRED[host].split('//')[1]}]({RETIRED[host]})" if host in RETIRED else None

def opens(u):
    host = re.sub(r'^https?://', '', u).split('/')[0].lower()
    return host not in DEAD_SITES and not host.endswith(('.dao', '.crypto')) and '.' in host

def slug(name):
    return name.lower()

DET = json.load(open('detail.json')) if os.path.exists('detail.json') else {}
RDM = json.load(open('readme.json')) if os.path.exists('readme.json') else {}
DOM = json.load(open('domains.json'))['domains']
for x in DOM: x['orgs'] = [o for o in x['orgs'] if o.lower() not in HIDE]
# maps of an account's public repositories made with repomapper, by login
REPOMAP = {'Professor-Codephreak': 'https://github.com/Professor-Codephreak/repomapper/blob/main/codephreak/README.md'}
DOMAIN_OF = {o: x for x in DOM for o in x['orgs']}

def odesc(login, meta):
    """The map's description of an organization: its domain's override, else its GitHub description."""
    return (DOMAIN_OF.get(login) or {}).get('descriptions', {}).get(login) or meta.get('description')

def ologo(login):
    """An organization's logo: the official one its domain names, else its GitHub avatar. None for accounts."""
    official = (DOMAIN_OF.get(login) or {}).get('logos', {}).get(login)
    if official: return {**official, 'source': 'official'}
    if login in d['users']: return None
    return {'src': f'{GH}/{login}.png?size=400', 'source': 'github'}

def oshots(login):
    """An organization's published screenshots from its domain, or None."""
    return (DOMAIN_OF.get(login) or {}).get('screenshots', {}).get(login)

def logo_img(l):
    return f'<img src="{ologo(l)["src"]}" width="20" alt=""> ' if ologo(l) else ''

def det(login, r):
    return DET.get(login, {}).get(r['name'], {})

def studies(login, r):
    """The upstream a public research fork studies, or None."""
    up = (det(login, r).get('parent') or None) if r['fork'] and not r['private'] else None
    return None if up and up['owner']['login'].lower() in HIDE else up

def hidden_upstream(login, r):
    return ((det(login, r).get('parent') or {}).get('owner') or {}).get('login', '').lower() in HIDE

def about(login, r):
    """Best description of a public repo: its own, the upstream's for forks, else a README summary."""
    up = studies(login, r) or {}
    own = (r['description'] or '').strip()
    if r['fork']:
        return (up.get('description') or '').strip() or own or RDM.get(r['full_name'], '')
    return own or RDM.get(r['full_name'], '')

def lang_link(kind, login, lang):
    if not lang: return '—'
    q = lang.lower().replace(' ', '+')
    return f"[{lang}]({GH}/{login}?tab=repositories&language={q})" if kind == 'user' else f"[{lang}]({GH}/orgs/{login}/repositories?language={q})"

def counter(items, n):
    c = {}
    for i in items:
        if i: c[i] = c.get(i, 0) + 1
    return sorted(c.items(), key=lambda x: (-x[1], x[0].lower()))[:n]

def page(kind, login, v):
    repos = v['repos']
    m = v['meta']
    dom = DOMAIN_OF.get(login)
    originals = sorted((r for r in repos if not r['fork']), key=lambda r: (r['private'], r['archived'], -(r['stargazers_count'] or 0), r['name'].lower()))
    forks = [r for r in repos if r['fork']]
    pub_forks = [r for r in forks if not r['private']]
    ups = [(studies(login, r) or {}).get('owner', {}).get('login') for r in pub_forks]
    topics = [t['topic']['name'] for r in repos if not r['private'] for t in det(login, r).get('repositoryTopics', {}).get('nodes', [])]
    langs = [r['language'] for r in originals if not r['private']]

    L = [f"# [{login}]({GH}/{login})", '']
    if ologo(login): L += [f'<p align="center"><a href="{GH}/{login}"><img src="{ologo(login)["src"]}" width="200" alt="{login} logo"></a></p>', '']
    nav = [f"[← master index](../README.md)", f"[concept archive](../ARCHIVE.md#{dom['key']})" if dom else '',
           f"[profile]({GH}/{login})",
           f"[repositories]({GH}/{login}?tab=repositories)" if kind == 'user' else f"[repositories]({GH}/orgs/{login}/repositories)",
           f"[repository map by category]({REPOMAP[login]})" if login in REPOMAP else '']
    L += [' · '.join(x for x in nav if x), '']
    if m.get('description'): L += [f"> {esc(m['description'])}", '']
    if odesc(login, m) != m.get('description'): L += [f"**Description:** {esc(odesc(login, m))}", '']
    facts = []
    if dom: facts.append(f"**Domain:** [{dom['title']}](../ARCHIVE.md#{dom['key']})" + (f" · `{dom['name']}`" if dom.get('name') else ''))
    if login in (dom or {}).get('reference', {}):
        facts.append(f"**Reference for** `{dom.get('name') or dom['key']}`: {dom['reference'][login]}")
    if login in (dom or {}).get('roles', {}):
        facts.append(f"**Role in** `{dom.get('name') or dom['key']}`: {dom['roles'][login]}")
    if ologo(login) and ologo(login).get('branding'):
        facts.append(f"**Branding:** [logo and guide]({ologo(login)['branding']})" + (f" · [SVG]({ologo(login)['svg']})" if ologo(login).get('svg') else ''))
    if m.get('blog'):
        b = url(m['blog'])
        facts.append(f"**Website:** {retired(b)}" if retired(b) else f"**Website:** <{b}>" if opens(b) else f"**Website:** `{re.sub(r'^https?://', '', b).rstrip('/')}`")
    if kind == 'related': facts.append('**Held outside the Professor-Codephreak account.** Public repositories only.')
    if facts: L += [' · '.join(facts), '']
    n = len(repos); p = sum(r['private'] for r in repos)
    L += [f"**{n}** repos · **{len(originals)}** original works · **{len(forks)}** research forks", '']

    if oshots(login):
        sh = oshots(login)
        L += ['## Screenshots', '', f"Published screens, explained in [the walkthrough]({sh['gallery']}).", '']
        for im in sh['images']:
            L += [f'<a href="{sh["gallery"]}"><img src="{im["src"]}" width="640" alt="{esc(im["caption"])}"></a>', '', f"*{esc(im['caption'])}*", '']

    # the concept, read from the structure of the archive
    if repos:
        L += ['## Concept', '']
        if langs: L.append('- **Original work is written in:** ' + ', '.join(f'{l} ({c})' for l, c in counter(langs, 6)))
        if topics: L.append('- **Topics:** ' + ', '.join(f'`{t}`' for t, _ in counter(topics, 12)))
        if any(ups): L.append('- **Research studies the work of:** ' + ', '.join(f'[{o}]({GH}/{o}) ({c})' for o, c in counter(ups, 10)))
        L.append('')

    L += [f'## Original works ({len(originals)})', '']
    if not originals: L += ['_None._', '']
    for r in originals:
        if r['private']:
            L.append(f"- **[{r['name']}]({r['html_url']})** 🔒 {brief(r['description']) or ''} · `{r['html_url'].replace('https://', '')}`".rstrip())
            continue
        dd = det(login, r)
        meta = [lang_link(kind, login, r['language']) if r['language'] else '', f"★ {r['stargazers_count']}" if r['stargazers_count'] else '',
                (dd.get('licenseInfo') or {}).get('spdxId') or '', '📦 archived' if r['archived'] else '',
                f"[site]({url(r['homepage'])})" if url(r['homepage']) and opens(url(r['homepage'])) and not retired(url(r['homepage'])) else '', f"[code]({r['html_url']}/tree/{r['default_branch']})"]
        L.append(f"- **[{r['name']}]({r['html_url']})** · " + ' · '.join(x for x in meta if x and x != 'NOASSERTION'))
        txt = about(login, r)
        if txt: L.append(f"  {esc(txt)}")
        tps = [t['topic']['name'] for t in dd.get('repositoryTopics', {}).get('nodes', [])]
        if tps: L.append('  ' + ' '.join(f'`{t}`' for t in tps))
    L.append('')

    L += [f'## Research forks ({len(forks)})', '']
    if not forks: L += ['_None._', '']
    else:
        L += ['Each fork is research into the work of its upstream project. Sorted by the upstream studied.', '',
              '| Research fork | Studies | What the work is | Upstream ★ | Language |', '|---|---|---|--:|---|']
        def fkey(r):
            u = studies(login, r) or {}
            return (r['private'], (u.get('nameWithOwner') or '~').lower(), r['name'].lower())
        for r in sorted(forks, key=fkey):
            if r['private']:
                L.append(f"| [{r['name']}]({r['html_url']}) 🔒 | | {brief(r['description'])} · `{r['html_url'].replace('https://', '')}` | | |")
                continue
            u = studies(login, r)
            st = f"[{u['nameWithOwner']}]({u['url']})" + (' 📦' if u.get('isArchived') else '') if u else '_upstream not public_' if hidden_upstream(login, r) else '_upstream no longer available_'
            ustars = f"{u['stargazerCount']:,}" if u else ''
            lang = r['language'] or ((u or {}).get('primaryLanguage') or {}).get('name') or '—'
            L.append(f"| [{r['name']}]({r['html_url']}){' 📦' if r['archived'] else ''} | {st} | {brief(about(login, r), 220) or '—'} | {ustars} | {lang} |")
        L.append('')
    L += ['---', '', 'Public repositories only. 📦 archived', '']
    open(f"map/{slug(login)}.md", 'w').write('\n'.join(L))
    return n, p

rows = {'org': [], 'user': [], 'related': []}
for kind, grp in (('org', d['orgs']), ('user', d['users']), ('related', d.get('related', {}))):
    for login, v in grp.items():
        n, p = page(kind, login, v)
        rows[kind].append((login, v['meta'], n, p))

RAW = 'https://raw.githubusercontent.com/Professor-Codephreak/orgmap/main'
SITES = [
    ('pythai.net', 'PYTHAI home'),
    ('ai.pythai.net', 'Transparent Augmented Intelligence'),
    ('rage.pythai.net', 'RAGE: Retrieval Augmented Generative Engine'),
    ('gpt.pythai.net', 'GPT4 augmentation agents'),
    ('mindx.pythai.net', 'mindX'),
    ('mastermind.pythai.net', 'the Boardroom and war council'),
    ('deltaverse.pythai.net', 'DeltaVerse'),
    ('agenticplace.pythai.net', 'AgenticPlace'),
    ('luv.pythai.net', 'SHAMBA LUV'),
]

def site_link(m):
    b = url(m.get('blog'))
    if not b: return '—'
    if retired(b): return retired(b)
    name = re.sub(r'^https?://', '', b).rstrip('/')
    return f"[{name}]({b})" if opens(b) else f"`{name}`"

def stats(v):
    rs = v['repos']
    return {'repos': len(rs), 'private': sum(r['private'] for r in rs),
            'originals': sum(not r['fork'] for r in rs), 'forks': sum(r['fork'] for r in rs)}

groups = {'user': d['users'], 'org': d['orgs'], 'related': d.get('related', {})}
S = {k: {login: stats(v) for login, v in g.items()} for k, g in groups.items()}
DSTAT = {l: x for k in S for l, x in S[k].items()}
def tot(kinds, key): return sum(x[key] for k in kinds for x in S[k].values())
own = ('user', 'org')
total, priv, orig, forks = (tot(own, k) for k in ('repos', 'private', 'originals', 'forks'))
rel = tot(('related',), 'repos')
now = datetime.now(timezone.utc).strftime('%Y-%m-%d')

pub_originals = [r for k in own for v in groups[k].values() for r in v['repos'] if not r['private'] and not r['fork'] and not r['archived']]
recent = sorted(pub_originals, key=lambda r: r['pushed_at'] or '', reverse=True)[:15]
langs = {}
for r in pub_originals:
    if r['language']: langs[r['language']] = langs.get(r['language'], 0) + 1
langs = sorted(langs.items(), key=lambda x: -x[1])[:10]
largest = sorted(((l, x) for l, x in S['org'].items()), key=lambda t: -t[1]['originals'])[:10]

R = ['# orgmap', '',
     "**The master archivist's file mapping.**", '',
     f'> The organizations and repositories of **[Professor Codephreak]({GH}/Professor-Codephreak)**, Software Engineer and Platform Architect, mapped from the GitHub API. '
     'Each organization is an archive of one concept, holding original works and research forks of the upstream projects it studies.', '',
     f'**{len(groups["org"])} organizations** · **{len(groups["user"])} accounts** · **{total:,} repositories** · '
     f'**{len(groups["related"])} related organizations** · updated {now}', '',
     '**Browse it live:** [BANKON reference](https://professor-codephreak.github.io/orgmap/), with every repository and over 11,000 GitHub links by topic and domain, with search · '
     '[Injective developer map](https://professor-codephreak.github.io/orgmap/injective/)', '',
     '**Contents:** [At a glance](#at-a-glance) · [Concept domains](#concept-domains) · [How to read this map](#how-to-read-this-map) · [Sites](#sites) · '
     '[Accounts](#accounts) · [Organizations](#organizations) · [Related organizations](#related-organizations) · '
     '[Recently active](#recently-active) · [For agents](#for-agents) · [Regenerate](#regenerate)', '',
     '## At a glance', '',
     '| | Count |', '|---|--:|',
     f'| Organizations (on the Professor-Codephreak account) | {len(groups["org"])} |',
     f'| Accounts | {len(groups["user"])} |',
     f'| Repositories | {total:,} |',
     f'| &nbsp;&nbsp;original | {orig:,} |',
     f'| &nbsp;&nbsp;research forks | {forks:,} |',
     f'| Related organizations (held by other accounts) | {len(groups["related"])} |',
     f'| &nbsp;&nbsp;their public repositories | {rel:,} |', '',
     'Forks are research: each one studies the work of its upstream project, and together they form the research library behind the original work.', '',
     '**Top languages** (public original repos): ' + ' · '.join(f'{l} {n}' for l, n in langs), '',
     '**Most original work:** ' + ' · '.join(f'[{l}](map/{slug(l)}.md) {x["originals"]}' for l, x in largest), '',
     '## Concept domains', '',
     f'The organizations fall into {len(DOM)} concept domains. The full [concept archive](ARCHIVE.md) describes each one and every organization in it.', '',
     '| Domain | Concept | Organizations | Original works | Research forks |', '|---|---|--:|--:|--:|',
     *[f"| [{x['title']}](ARCHIVE.md#{x['key']}){' · `' + x['name'] + '`' if x.get('name') else ''} | {x['concept']} | {len(x['orgs'])} | {sum(DSTAT[o]['originals'] for o in x['orgs'])} | {sum(DSTAT[o]['forks'] for o in x['orgs'])} |" for x in DOM], '',
     '## How to read this map', '',
     '| Path | What it holds |', '|---|---|',
     '| `README.md` | this index: every account and organization with counts and links |',
     '| `index.html` | the BANKON reference: BANKON by topic, then everything by domain, then Injective, with search ([live](https://professor-codephreak.github.io/orgmap/)) |',
     '| `injective/` | the [Injective developer map](https://professor-codephreak.github.io/orgmap/injective/): goals, 418 docs pages, 212 repositories, networks and modules ([README](injective/README.md)) |',
     '| `ARCHIVE.md` | the concept archive: the domains, and what each organization holds and studies |',
     '| `map/<name>.md` | one page per account or organization: its concept, every original work described, every research fork with the upstream it studies |',
     '| `orgmap.json` | the same data as JSON, for scripts and agents |',
     '| `llms.txt`, `llm.txt` | a short, link-first guide for language models (same text under both names) |',
     '| `domains.json` | the concept domains; edit it to refile an organization |',
     '| `fetch*.py`, `generate.py` | rebuild everything from the GitHub API |', '',
     'On each `map/` page, repositories are sorted with original work first, then by stars. Each public repository links to its **code** on the default branch, its **issues**, its **site** where it has one, and a filter for its **language**.', '',
     ''
     '| Mark | Meaning |', '|---|---|',
     '| 🍴 | research fork: a study of the upstream project\'s work |', '| 📦 | archived |', '',
     '## Sites', '',
     '| Site | What |', '|---|---|']
R += [f'| [{h}](https://{h}) | {w} |' for h, w in SITES]
R += ['', '## Accounts', '',
      '| Account | Repos | Original | Research forks | Map |', '|---|--:|--:|--:|---|']
for login in groups['user']:
    x = S['user'][login]
    R.append(f"| [{login}]({GH}/{login}) | [{x['repos']}]({GH}/{login}?tab=repositories) | {x['originals']} | {x['forks']} | [map](map/{slug(login)}.md){f' · [by category]({REPOMAP[login]})' if login in REPOMAP else ''} |")

orgs = sorted(groups['org'], key=str.lower)
letters = sorted({o[0].upper() for o in orgs})
R += ['', '## Organizations', '',
      f'{len(orgs)} organizations, A to Z. Jump: ' + ' · '.join(f'[{c}](#{c.lower()})' for c in letters), '']
for c in letters:
    R += [f'### {c}', '', '| Organization | Description | Website | Repos | Original | Map |', '|---|---|---|--:|--:|---|']
    for login in (o for o in orgs if o[0].upper() == c):
        m, x = groups['org'][login]['meta'], S['org'][login]
        R.append(f"| {logo_img(login)}[{login}]({GH}/{login}) | {esc(m.get('description')) or '—'} | {site_link(m)} | [{x['repos']}]({GH}/orgs/{login}/repositories) | {x['originals']} | [map](map/{slug(login)}.md) |")
    R.append('')

R += ['## Related organizations', '',
      'Estate organizations held outside the Professor-Codephreak account. Public repositories only.', '',
      '| Organization | Description | Website | Repos | Original | Map |', '|---|---|---|--:|--:|---|']
for login in sorted(groups['related'], key=str.lower):
    m, x = groups['related'][login]['meta'], S['related'][login]
    R.append(f"| {logo_img(login)}[{login}]({GH}/{login}) | {esc(m.get('description')) or '—'} | {site_link(m)} | [{x['repos']}]({GH}/orgs/{login}/repositories) | {x['originals']} | [map](map/{slug(login)}.md) |")

R += ['', '## Recently active', '', 'The 15 public original repositories pushed most recently.', '',
      '| Repository | Description | Language | Last push |', '|---|---|---|---|']
for r in recent:
    R.append(f"| [{r['full_name']}]({r['html_url']}) | {brief(r['description'], 90) or '—'} | {r['language'] or '—'} | {(r['pushed_at'] or '')[:10]} |")

R += ['', '## For agents', '',
      f'- Start with [`llms.txt`](llms.txt) ([raw]({RAW}/llms.txt)). `llm.txt` is the same file.',
      f'- Load [`orgmap.json`](orgmap.json) ([raw]({RAW}/orgmap.json)) rather than parsing these tables.',
      f'- Every page is at `{RAW}/map/<name>.md`, where `<name>` is the lowercase login.',
      '- Only public repositories are listed.', '',
      '## Regenerate', '', '```sh', 'python3 fetch.py          # data.json: orgs and repos; needs an authenticated gh',
      'python3 fetch_detail.py   # detail.json: upstream of each research fork, topics, licences',
      'python3 fetch_add.py <org> …   # or: add only new organizations, without re-reading the account',
      'python3 fetch_readme.py   # readme.json: README summaries where a description is missing', 'python3 generate.py   # writes README.md, map/, orgmap.json, llms.txt, llm.txt', '```', '',
      '## License', '', '[BANKON](LICENSE): this map is [MIT](LICENSE.MIT). The BANKON name and marks are reserved. The mapped',
      'repositories are not covered; each keeps its own licence.', '']
open('README.md', 'w').write('\n'.join(R))

# ARCHIVE.md: the concept archive, read from the organization of the archives
ALL = {**groups['user'], **groups['org'], **groups['related']}
KIND = {**{l: 'user' for l in groups['user']}, **{l: 'org' for l in groups['org']}, **{l: 'related' for l in groups['related']}}
def upstream_owners(logins):
    return counter([(studies(l, r) or {}).get('owner', {}).get('login') for l in logins for r in ALL[l]['repos'] if r['fork'] and not r['private']], 12)
def notable(logins, n):
    rs = [(l, r) for l in logins for r in ALL[l]['repos'] if not r['fork'] and not r['private'] and not r['archived']]
    return sorted(rs, key=lambda t: (-(t[1]['stargazers_count'] or 0), -(int((t[1]['pushed_at'] or '0')[:10].replace('-', '') or 0))))[:n]

A = ['# Concept archive', '',
     "Part of the master archivist's file mapping. [← master index](README.md)", '',
     f'The {len(ALL) - len(groups["user"])} organizations are filed in {len(DOM)} concept domains. Each organization holds one concept: '
     'its **original works** express it, and its **research forks** study the upstream projects it learns from. '
     'The domains below are read from that structure: the organization descriptions, the work, and what the research studies.', '',
     'Domains: ' + ' · '.join(f"[{x['title']}](#{x['key']})" for x in DOM), '']
for x in DOM:
    o = x['orgs']
    A += [f'<a id="{x["key"]}"></a>', '', f"## {x['title']}", '', f"> {x['concept']}", '']
    if x.get('name'): A += [f"**Concept name:** `{x['name']}`", '']
    if x.get('reference'):
        A += ['**Reference organizations**', '']
        A += [f"- {logo_img(l)}[{l}](map/{slug(l)}.md) · [GitHub]({GH}/{l}): {role}" for l, role in x['reference'].items()]
        A.append('')
    if x.get('roles'):
        A += ['**Roles**', '']
        A += [f"- {logo_img(l)}[{l}](map/{slug(l)}.md) · [GitHub]({GH}/{l}): {role}" for l, role in x['roles'].items()]
        A.append('')
    if x.get('screenshots'):
        A += ['**Screenshots**: ' + ' · '.join(f"[{l}]({sh['gallery']}) ({len(sh['images'])} screens)" for l, sh in x['screenshots'].items()), '']
    A += [f"**{len(o)}** organizations · **{sum(DSTAT[l]['originals'] for l in o)}** original works · **{sum(DSTAT[l]['forks'] for l in o)}** research forks", '',
          '| Organization | Its concept | Original | Research | Studies most |', '|---|---|--:|--:|---|']
    for l in sorted(o, key=lambda l: (-DSTAT[l]['originals'], l.lower())):
        top = upstream_owners([l])[:3]
        rel = ' _(related)_' if KIND[l] == 'related' else ''
        A.append(f"| {logo_img(l)}[{l}](map/{slug(l)}.md){rel} | {esc(odesc(l, ALL[l]['meta'])) or '—'} | {DSTAT[l]['originals']} | {DSTAT[l]['forks']} | "
                 + (', '.join(f'[{u}]({GH}/{u})' for u, _ in top) or '—') + ' |')
    A.append('')
    nb = notable(o, 8)
    if nb:
        A += ['**Notable original works**', '']
        A += [f"- [{l}/{r['name']}]({r['html_url']}){' · ★ ' + str(r['stargazers_count']) if r['stargazers_count'] else ''}: {brief(about(l, r), 160) or '—'}" for l, r in nb]
        A.append('')
    uo = upstream_owners(o)
    if uo:
        A += ['**The research studies:** ' + ', '.join(f'[{u}]({GH}/{u}) ({c})' for u, c in uo), '']

A += ['## Personal accounts', '',
      '| Account | Original | Research | Studies most |', '|---|--:|--:|---|']
for l in groups['user']:
    A.append(f"| [{l}](map/{slug(l)}.md) | {DSTAT[l]['originals']} | {DSTAT[l]['forks']} | " + (', '.join(f'[{u}]({GH}/{u})' for u, _ in upstream_owners([l])[:3]) or '—') + ' |')
A.append('')
glob = counter([(studies(l, r) or {}).get('owner', {}).get('login') for l in ALL for r in ALL[l]['repos'] if r['fork'] and not r['private']], 30)
A += ['## Most-studied upstreams', '', 'The upstream owners whose work the archive researches most, across every organization.', '',
      '| Upstream | Research forks |', '|---|--:|'] + [f'| [{u}]({GH}/{u}) | {c} |' for u, c in glob] + ['']
open('ARCHIVE.md', 'w').write('\n'.join(A))

# orgmap.json: private repos reduced to name, description and url
LOGIN_OF = {r['full_name']: l for g in groups.values() for l, v in g.items() for r in v['repos']}
def rj(r):
    if r['private']:
        return {'name': r['name'], 'description': rbrief(r['description']), 'url': r['html_url'], 'private': True}
    return {'name': r['name'], 'description': r['description'], 'url': r['html_url'], 'private': False,
            'fork': r['fork'], 'archived': r['archived'], 'language': r['language'], 'stars': r['stargazers_count'],
            'homepage': url(r['homepage']) or None, 'default_branch': r['default_branch'], 'pushed_at': r['pushed_at'],
            'about': about(LOGIN_OF[r['full_name']], r) or None,
            'studies': ({'repo': u['nameWithOwner'], 'url': u['url'], 'description': u.get('description')} if (u := studies(LOGIN_OF[r['full_name']], r)) else None)}
J = {'generated': now, 'owner': 'Professor-Codephreak',
     'totals': {'organizations': len(groups['org']), 'accounts': len(groups['user']), 'repositories': total,
                'originals': orig, 'forks': forks, 'private': priv, 'related_organizations': len(groups['related']),
                'related_repositories': rel},
     'sites': [f'https://{h}' for h, _ in SITES],
     'domains': [{'key': x['key'], 'name': x.get('name'), 'title': x['title'], 'concept': x['concept'], 'organizations': x['orgs'],
                  'reference': x.get('reference') or None, 'roles': x.get('roles') or None} for x in DOM]}
for key, kind in (('accounts', 'user'), ('organizations', 'org'), ('related_organizations', 'related')):
    J[key] = [{'login': login, 'url': f'{GH}/{login}', 'description': groups[kind][login]['meta'].get('description'),
               'map_description': odesc(login, groups[kind][login]['meta']),
               'logo': ologo(login),
               'screenshots': oshots(login),
               'domain': DOMAIN_OF[login]['key'] if login in DOMAIN_OF else None,
               'website': url(groups[kind][login]['meta'].get('blog')) or None, 'map': f'map/{slug(login)}.md',
               **S[kind][login], 'repositories': [rj(r) for r in groups[kind][login]['repos']]}
              for login in sorted(groups[kind], key=str.lower)]
open('orgmap.json', 'w').write(json.dumps(J, ensure_ascii=False, separators=(',', ':')) + '\n')

# llm.txt, following the llms.txt layout: title, summary, then link lists
T = ['# orgmap', '',
     f'> Map of the {len(groups["org"])} GitHub organizations, {len(groups["user"])} accounts and {total:,} repositories '
     f'({orig:,} original, {forks:,} research forks) of Professor Codephreak, plus {len(groups["related"])} related '
     f'organizations held by other accounts. Generated {now} from the GitHub API. '
     "This is the master archivist's file mapping: each organization is an archive of one concept, "
     'holding original works and research forks of the upstream projects it studies.', '',
     'Rules for reading it:',
     '- Only public repositories are listed. Private work is not mapped here.',
     '- Related organizations are held outside the Professor-Codephreak account; only their public repositories are listed.',
     '- Forks are research: each one studies the work of its upstream project. In orgmap.json, `fork: false` is original work and `fork: true` is the research library.', '',
     '## Data', '',
     f'- [orgmap.json]({RAW}/orgmap.json): everything, as JSON. Keys: totals, sites, domains, accounts, organizations, related_organizations. Each organization has a domain and a repositories list; public repos carry about (a description) and, for research forks, studies (the upstream)',
     f'- [README.md]({RAW}/README.md): the human index',
     f'- [ARCHIVE.md]({RAW}/ARCHIVE.md): the concept archive, domain by domain',
     f'- [domains.json]({RAW}/domains.json): which domain each organization is filed under',
     f'- [injective/README.md]({RAW}/injective/README.md): the Injective developer map, with guides in injective/docs/ and data in injective/data/',
     '- Each map page lists its original works with descriptions, and every research fork with the upstream it studies', '',
     '## Sites', '']
T += [f'- [{h}](https://{h}): {w}' for h, w in SITES]
T += ['', '## Accounts', '']
T += [f"- [{l}]({RAW}/map/{slug(l)}.md): {S['user'][l]['repos']} repos, {S['user'][l]['originals']} original" + (f". [Public repositories by category]({REPOMAP[l]}), made with repomapper" if l in REPOMAP else '') for l in groups['user']]
for x in DOM:
    T += ['', f"## {x['title']}", '', x['concept'] + (f" Concept name: `{x['name']}`." if x.get('name') else ''), '']
    T += [f"- Reference: [{l}]({GH}/{l}): {role}" for l, role in (x.get('reference') or {}).items()]
    T += [f"- Role: [{l}]({GH}/{l}): {role}" for l, role in (x.get('roles') or {}).items()]
    T += [f"- Logo: [{l}]({lg['src']})" + (f", branding: {lg['branding']}" if lg.get('branding') else '') for l, lg in (x.get('logos') or {}).items()]
    T += [f"- Screenshots: [{l}]({sh['gallery']}): " + '; '.join(im['caption'] for im in sh['images']) for l, sh in (x.get('screenshots') or {}).items()]
    T += [f"- [{l}]({RAW}/map/{slug(l)}.md): {esc(odesc(l, ALL[l]['meta'])) or 'no description'} ({DSTAT[l]['originals']} original, {DSTAT[l]['forks']} research){' · related, held outside the account' if KIND[l] == 'related' else ''}" for l in x['orgs']]
T += ['', '## Optional', '', '- [README.md]({RAW}/README.md): also lists the related organizations with their websites'.replace('{RAW}', RAW)]
T.append('')
for name in ('llm.txt', 'llms.txt'):  # llms.txt is the conventional name; both carry the same text
    open(name, 'w').write('\n'.join(T))

import subprocess, sys
subprocess.run([sys.executable, 'build_reference.py'], check=True)  # reference.js, for index.html

print('orgs', len(groups['org']), 'users', len(groups['user']), 'repos', total, 'private', priv, 'related', len(groups['related']))
