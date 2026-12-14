#!/usr/bin/env python3
"""Check every link in README.md and docs/*.md. Standard library only.

External links must answer below HTTP 400. Sites that refuse automated checks
(401, 403, 429, 999) are listed as not verifiable instead of passing. Local
links must point to a file that exists, and to a heading in it if they name one.
Exits 1 if anything is broken.
"""
import concurrent.futures as cf, re, sys, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0 (compatible; link-check/1.0)"}
REFUSED = {401, 403, 429, 999}


def slugs(path):
    out = set()
    for h in re.findall(r"^#+ (.+)$", path.read_text(), flags=re.M):
        h = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", h)
        out.add(re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-"))
    return out


def status(url):
    code = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=45) as r:
                return r.status
        except urllib.error.HTTPError as err:
            code = err.code
            if code not in (429, 500, 502, 503, 504):
                return code
        except Exception as err:
            code = f"{type(err).__name__}: {err}"
        time.sleep(3 * (attempt + 1))
    return code


def main():
    external, broken = {}, []
    for f in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        text = re.sub(r"```.*?```", "", f.read_text(), flags=re.S)
        for link in re.findall(r"\]\(([^)\s]+)\)", text):
            if link.startswith("http"):
                external.setdefault(link.split("#")[0], set()).add(f.name)
                continue
            target, _, anchor = link.partition("#")
            path = (f.parent / target).resolve() if target else f
            if not path.exists():
                broken.append((link, "missing file", {f.name}))
            elif anchor and path.suffix == ".md" and anchor not in slugs(path):
                broken.append((link, "missing heading", {f.name}))
    with cf.ThreadPoolExecutor(6) as pool:
        results = dict(zip(external, pool.map(status, external)))
    refused = [(u, s) for u, s in results.items() if s in REFUSED]
    broken += [(u, s, external[u]) for u, s in results.items()
               if s not in REFUSED and not (isinstance(s, int) and s < 400)]
    ok = sum(isinstance(s, int) and s < 400 for s in results.values())
    print(f"{len(external)} external links: {ok} OK, {len(refused)} not verifiable, "
          f"{len(external) - ok - len(refused)} broken")
    for u, s in refused:
        print(f"  not verifiable ({s}): {u}")
    for u, s, files in broken:
        print(f"  BROKEN ({s}): {u}  in {', '.join(sorted(files))}")
    print("OK: nothing broken" if not broken else f"{len(broken)} broken")
    sys.exit(bool(broken))


if __name__ == "__main__":
    main()
