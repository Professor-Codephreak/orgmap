#!/usr/bin/env python3
"""Build reference.js, the data behind index.html. generate.py runs this last; it can also be run alone.

BANKON repositories are filed with the topics of the bankonme map (bankon-topics.json, from cryptoAGI/repomapper);
everything is also filed by the domains in domains.json. Stops if a GitHub link in map/*.md would be left out.
"""
import json, re, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOMES = ['BANKONPYTHAI', 'bankonvault', 'parsec-wallet', 'bankonme', 'bankonmecoin', 'cryptocurrent']
# Topics for what came after bankonme; tried on names only, before the bankonme topics.
NEWER = [
    ('BANKON vault, login, OS & tools', r'bankon|login333|pay2play'),
    ('PARSEC Wallet', r'parsec'),
    ('Smart Contracts, Ethereum & DeFi', r'solidity|erc-?\d|eip-?\d|uniswap|evm|ethers|web3|viem|wagmi|safe-|swap|contract|foundry|hardhat|defi|staking|metamask|algorand|qubic|oracle|solana|anchor|x402'),
    ('Vaults, Secrets & Key Management', r'vault|secret|keystore|kms|hsm|openbao|passkey|webauthn'),
]

org = json.load(open(ROOT / 'orgmap.json'))
links = set()
for f in (ROOT / 'map').glob('*.md'):
    text = f.read_text()
    for u in re.findall(r'\]\(([^)\s]+)\)', text) + re.findall(r'<(https?://[^>\s]+)>', text):
        if re.match(r'https://(github|raw\.githubusercontent)\.com/', u): links.add(u.split('#')[0])
links = sorted(links, key=str.lower)
cfg = json.load(open(ROOT / 'bankon-topics.json'))
groups = {o['login']: o for k in ('accounts', 'organizations', 'related_organizations') for o in org[k]}

def topic(login, r):
    name, desc = r['name'].lower(), (r.get('description') or '').lower()
    if login != 'bankonme':                       # bankonme keeps the filing it already has
        for t, p in NEWER:
            if re.search(p, name): return t
    for c in cfg['categories']:
        if r['name'] in c.get('repos', []) and login == 'bankonme': return c['name']
    for field in (name, desc):
        for c in cfg['categories']:
            if field is desc and c.get('describe') is False: continue
            if c.get('pattern') and re.search(c['pattern'], field): return c['name']
    return cfg['default_category']

used = set()
def row(login, r):
    """[name, description, url, flags (1 own work, 2 private, 4 archived), language, upstream, code url]"""
    s = r.get('studies') or {}
    code = f"{r['url']}/tree/{r.get('default_branch')}"
    code = code if code in LINKS else ''
    used.update(x for x in (r['url'], s.get('url'), code) if x)
    desc = r.get('about') or r.get('description') or ''
    flags = (not r.get('fork')) | bool(r.get('private')) * 2 | bool(r.get('archived')) * 4
    return [r['name'], desc[:260], r['url'], int(flags), r.get('language') or '', s.get('repo') or '', code]

LINKS = set(links)
orgs, bankon = {}, collections.defaultdict(list)
for login, o in groups.items():
    rows = [row(login, r) for r in o['repositories']]
    home = f'https://github.com/{login}'
    used.update((home, f'https://github.com/orgs/{login}/repositories'))  # both shown under the organization
    listing = f'https://github.com/orgs/{login}/repositories'
    orgs[login] = {'about': o.get('description') or '', 'list': listing if listing in LINKS else '', 'rows': rows}
    for i, r in enumerate(o['repositories']):
        if login in HOMES or 'bankon' in r['name'].lower(): bankon[topic(login, r)].append([login, i])

for refs in bankon.values():  # public before private, original work before forks
    refs.sort(key=lambda x: (orgs[x[0]]['rows'][x[1]][3] & 2, not orgs[x[0]]['rows'][x[1]][3] & 1))
# Told from the bankon.me perspective: its home, its topics in its own order, then the work that followed.
names = [c['name'] for c in cfg['categories']]
order = names[:1] + [NEWER[0][0]] + names[1:] + [t for t, _ in NEWER[1:]] + [cfg['default_category']]
bankon = [[t.replace('bankonme Home', 'BANKON home'), bankon[t]] for t in dict.fromkeys(order) if bankon.get(t)]

domains = [[d['title'], d['concept'], [l for l in d['orgs'] if l in orgs]] for d in json.load(open(ROOT / 'domains.json'))['domains']]
filed = {l for d in domains for l in d[2]}
domains.append(['Personal accounts', 'The Professor Codephreak account and the user accounts beside it.', [l for l in orgs if l not in filed]])

rest = collections.defaultdict(list)
for u in links:
    if u in used: continue
    p = u.split('/')[3:]
    kind = 'People and organizations upstream' if len(p) == 1 else 'Upstream repositories' if len(p) == 2 else 'Files, folders and lists'
    rest[kind].append(u)

# Injective: the repositories of the developer map in injective/, in its own categories.
view = json.loads((ROOT / 'injective/data/view.js').read_text().removeprefix('window.VIEW = ').rstrip().rstrip(';'))
injective = {}
for r in view['repos']:
    flags = (not r['isFork']) | bool(r['archived']) * 4
    injective.setdefault(r['group'], []).append([r['name'], r['desc'][:260], r['url'], int(flags), r['lang'], r['fork'], ''])
injective = list(injective.items())

out = {'generated': org['generated'], 'links': len(links), 'homes': HOMES, 'bankon': bankon, 'injective': injective, 'domains': domains, 'orgs': orgs, 'rest': sorted(rest.items())}
shown = used | {u for v in rest.values() for u in v}
missing = LINKS - shown
if missing: raise SystemExit(f'{len(missing)} links left out, e.g. {sorted(missing)[:3]}')
text = json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
(ROOT / 'reference.js').write_text('window.REFERENCE = ' + text + ';\n')
print(f"{len(links)} links, all included · {sum(len(v) for _, v in bankon)} BANKON repositories in {len(bankon)} topics · {len(domains)} domains · {sum(len(v) for _, v in injective)} Injective repositories · {sum(map(len, rest.values()))} other links · {len(text) // 1024} KB")
