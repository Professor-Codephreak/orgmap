#!/usr/bin/env python3
"""Add named organizations to the map without re-fetching the whole account.

    python3 fetch_add.py <org> [<org> …]      then: python3 generate.py

fetch.py + fetch_detail.py + fetch_readme.py re-read every organization (~5,000 repositories). This reads only the
organizations named: their metadata and repositories (data.json), per-repo detail (detail.json), and the README
summaries their public repositories need (readme.json). Each still has to be filed in domains.json, or generate.py
lists it as unfiled.
"""
import json, subprocess, sys, base64
from fetch_detail import run                                   # the same GraphQL query fetch_detail.py uses
from fetch_readme import summary

KEEP = ('name','full_name','html_url','description','private','fork','archived','homepage','language','stargazers_count','pushed_at','default_branch','parent')

def gh(*a):
    p = subprocess.run(['gh','api','--paginate',*a], capture_output=True, text=True, check=True)
    return json.loads(p.stdout.replace('][', ',')) if p.stdout.strip() else []

orgs = sys.argv[1:]
if not orgs: raise SystemExit(__doc__)
data, detail = json.load(open('data.json')), json.load(open('detail.json'))
readme = json.load(open('readme.json'))
for o in orgs:
    meta = json.loads(subprocess.run(['gh','api',f'orgs/{o}'], capture_output=True, text=True, check=True).stdout)
    repos = gh(f'orgs/{o}/repos?per_page=100&type=all')
    data['orgs'][meta['login']] = {'meta': {k: meta.get(k) for k in ('name','description','blog','html_url','login')},
                                   'repos': [{k: r.get(k) for k in KEEP} for r in repos]}
    nodes = run('organization', meta['login'])
    detail[meta['login']] = {n['name']: n for n in nodes}
    need = [n for n in nodes if not n['isPrivate'] and not readme.get(f"{meta['login']}/{n['name']}")
            and (not n['isFork'] or not (n['description'] or (n['parent'] or {}).get('description')))]
    for n in need:
        full = f"{meta['login']}/{n['name']}"
        p = subprocess.run(['gh','api',f'repos/{full}/readme','--jq','.content'], capture_output=True, text=True)
        readme[full] = '' if p.returncode else summary(base64.b64decode(p.stdout).decode('utf-8','replace'), n['name'])
    print(f"{meta['login']}: {len(repos)} repos ({sum(r['private'] for r in repos)} private), {len(need)} readmes read")
json.dump(data, open('data.json','w'), indent=1)
json.dump(detail, open('detail.json','w'))
json.dump(readme, open('readme.json','w'), indent=0)
