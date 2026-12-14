#!/usr/bin/env python3
"""Rebuild data/docs.json, data/repos.json and docs/docs-map.md from live sources.

Standard library only; repository data comes from the `gh` CLI.

  python3 scripts/build_map.py              use cached pages where present
  python3 scripts/build_map.py --refresh    fetch everything again
  python3 scripts/build_map.py --no-repos   skip GitHub

Descriptions come from each page's own summary line. Pages that publish none
take one from data/descriptions.json, which is written by hand. The build fails
if any page has neither, so new pages are noticed rather than left blank.
"""
import argparse, concurrent.futures as cf, datetime as dt, json, os, re
import subprocess, sys, tempfile, time, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://docs.injective.network"
CACHE = Path(os.environ.get("INJ_MAP_CACHE", Path(tempfile.gettempdir()) / "injective-map-cache"))
UA = {"User-Agent": "docs-map-builder/1.0"}
LOCALES = ("ko", "jp", "cn")
ORGS = ("InjectiveLabs", "InjectiveFoundation", "injective-dev")
EXTRA_REPOS = tuple("Ninja-Labs-Devs/" + n for n in (
    "foundry-injective-template", "hardhat-injective-template", "react-injective-template",
    "injective-x402-tutorial", "n-days-of-injective"))
# (heading, path prefixes); the first matching prefix wins.
SECTIONS = [
    ("Start here", ("", "about", "build-index", "sdks-index", "resources-index", "references",
                    "glossary", "contributing", "add-network-to-wallet", "faq")),
    ("AI developers", ("developers-ai",)),
    ("EVM developers", ("developers-evm",)),
    ("CosmWasm developers", ("developers-cosmwasm",)),
    ("DeFi developers", ("developers-defi",)),
    ("General developer guides", ("developers",)),
    ("Native: overview, wallets, bridges, transactions", ("developers-native",)),
    ("Native: transaction examples", ("developers-native/examples",)),
    ("Native: chain queries", ("developers-native/query-chain",)),
    ("Native: indexer queries", ("developers-native/query-indexer",)),
    ("Native: indexer streams", ("developers-native/query-indexer-stream",)),
    ("Chain modules: Injective", ("developers-native/injective",)),
    ("Chain modules: Cosmos SDK core", ("developers-native/core",)),
    ("Infrastructure", ("infra",)),
    ("Infrastructure: mainnet validators and upgrades", ("infra/validator-mainnet",)),
    ("Testnet", ("testnet", "infra/validator-testnet")),
    ("DeFi and trading concepts", ("defi",)),
    ("Open Liquidity Program", ("defi/open-liquidity-program",)),
]


def fetch(url, name, refresh):
    path = CACHE / (name.replace("/", "__") or "index")
    if path.exists() and not refresh:
        return path.read_text()
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                text = r.read().decode("utf-8", "replace")
            path.write_text(text)
            return text
        except Exception as err:
            if attempt == 3:
                raise RuntimeError(f"{url}: {err}") from err
            time.sleep(2 ** attempt)


def section_for(path):
    best = ("Other", -1)
    for title, prefixes in SECTIONS:
        for p in prefixes:
            if (path == p or (p and path.startswith(p + "/"))) and len(p) > best[1]:
                best = (title, len(p))
    return best[0]


MODULES = {"auction": "Auction", "erc20": "ERC20", "evm": "EVM", "exchange": "Exchange",
           "insurance": "Insurance", "ocr": "OCR", "oracle": "Oracle", "peggy": "Peggy",
           "permissions": "Permissions", "tokenfactory": "TokenFactory", "wasmx": "Wasmx"}


def qualify(path, title):
    """Module sub-pages are titled just 'State' or 'Messages'; add the module name."""
    m = re.match(r"developers-native/injective/([a-z0-9]+)/", path)
    if title and m and not title.startswith(MODULES[m[1]]):
        return f"{MODULES[m[1]]}: {title}"
    return title


def parse_page(md):
    """Return (title, summary). Mintlify emits '# Title' then an optional '> summary'."""
    md = re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.S)
    md = re.sub(r"^> ## Documentation Index\n(?:>.*\n)*", "", md.lstrip(), flags=re.M)
    m = re.search(r"^# (.+)$", md, flags=re.M)
    if not m:
        return None, None
    s = re.match(r"\s*\n> (?!\[|#)(.+)", md[m.end():])
    return m[1].strip(), (s[1].strip() if s else None)


def collect_docs(refresh):
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    tree = ET.fromstring(fetch(f"{BASE}/sitemap.xml", "_sitemap.xml", refresh).encode())
    pages = {}
    for u in tree.findall("s:url", ns):
        path = u.findtext("s:loc", "", ns)[len(BASE):].strip("/")
        if path.split("/")[0] not in LOCALES:
            pages[path] = u.findtext("s:lastmod", "", ns)[:10]
    strip = lambda p: re.sub(r"(^|/)index$", "", p)
    llms = fetch(f"{BASE}/llms.txt", "_llms.txt", refresh)
    listed = {strip(p) for p in re.findall(r"\]\(([^)]+)\)", llms)}
    with cf.ThreadPoolExecutor(4) as pool:
        texts = dict(zip(pages, pool.map(
            lambda p: fetch(f"{BASE}/{p or 'index'}.md", p + ".md", refresh), pages)))
    written = {}
    if (ROOT / "data/descriptions.json").exists():
        written = json.loads((ROOT / "data/descriptions.json").read_text())
    out, missing = [], []
    for path, lastmod in pages.items():
        title, own = parse_page(texts[path])
        hand = written.get(path, {})
        rec = dict(url=f"{BASE}/{path}".rstrip("/"), path=path, section=section_for(path),
                   title=hand.get("title") or qualify(path, title), description=hand.get("description") or own,
                   description_source="written" if hand.get("description") else "page",
                   in_llms_txt=strip(path) in listed, lastmod=lastmod)
        if not rec["title"] or not rec["description"]:
            missing.append(path)
        out.append(rec)
    return out, missing, sorted(set(written) - set(pages))


def collect_repos():
    keep = ("full_name html_url description language stargazers_count pushed_at archived "
            "fork default_branch").split()
    def gh(route):
        raw = subprocess.run(["gh", "api", "--paginate", route], check=True,
                             capture_output=True, text=True).stdout
        return json.loads(raw)
    repos = [r for o in ORGS for r in gh(f"orgs/{o}/repos?per_page=100&type=public")]
    repos += [gh(f"repos/{r}") for r in EXTRA_REPOS]
    rows = {r["full_name"]: {k: r[k] for k in keep} | {"pushed_at": (r["pushed_at"] or "")[:10]}
            for r in repos}
    return [rows[k] for k in sorted(rows, key=str.lower)]


def render(docs, today):
    n_absent = sum(not d["in_llms_txt"] for d in docs)
    lines = ["# Injective docs map", "",
             f"All {len(docs)} English pages in the [docs sitemap]({BASE}/sitemap.xml), as of {today}. "
             f"Generated by `scripts/build_map.py`; edit `data/descriptions.json`, not this file.", "",
             f"- **†** marks the {n_absent} pages missing from the docs' own [`llms.txt`]({BASE}/llms.txt).",
             "- Append `.md` to any page address to get it as plain markdown.", "", "## Sections", ""]
    groups = [(t, [d for d in docs if d["section"] == t]) for t, _ in SECTIONS + [("Other", ())]]
    groups = [(t, g) for t, g in groups if g]
    slug = lambda t: re.sub(r"[^a-z0-9 -]", "", t.lower()).replace(" ", "-")
    lines += [f"- [{t}](#{slug(t)}) ({len(g)})" for t, g in groups]
    for t, g in groups:
        lines += ["", f"## {t}", ""]
        for d in sorted(g, key=lambda d: d["path"]):
            mark = "" if d["in_llms_txt"] else " †"
            lines.append(f"- [{d['title']}]({d['url']}){mark}: {d['description']}")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--no-repos", action="store_true")
    a = ap.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    docs, missing, stale = collect_docs(a.refresh)
    if stale:
        print("descriptions.json has entries for pages no longer published:", *stale, sep="\n  ")
    if missing:
        print(f"{len(missing)} pages need an entry in data/descriptions.json:", *missing, sep="\n  ")
        sys.exit(1)
    (ROOT / "data/docs.json").write_text(json.dumps(docs, indent=1, ensure_ascii=False) + "\n")
    (ROOT / "docs/docs-map.md").write_text(render(docs, dt.date.today().isoformat()))
    print(f"{len(docs)} docs pages written")
    if not a.no_repos:
        repos = collect_repos()
        (ROOT / "data/repos.json").write_text(json.dumps(repos, indent=1, ensure_ascii=False) + "\n")
        print(f"{len(repos)} repositories written")


if __name__ == "__main__":
    main()
