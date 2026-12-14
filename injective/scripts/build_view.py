#!/usr/bin/env python3
"""Bundle the guides, docs list and repositories into data/view.js for index.html.

Offline, standard library only. Run it after changing anything in README.md, docs/ or data/.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDES = [("solutions", "Solutions"), ("injective-ts", "TypeScript SDK"), ("source-map", "Source code"),
          ("modules", "Modules and precompiles"), ("networks", "Networks and endpoints"),
          ("dev-page", "injective.com/dev"), ("findings", "Known problems")]


def load(path):
    return json.loads((ROOT / path).read_text())


def repos(source_map):
    # The hand-written "Use it for" text fills in where GitHub has no description.
    uses = {m[1].lower(): m[2] for m in re.finditer(
        r"^\| \[[^\]]+\]\(https://github\.com/([\w.-]+/[\w.-]+)[^)]*\) \| (.*?) \|", source_map, flags=re.M)}
    plain = lambda s: re.sub(r"\[([^\]]+)\]\([^)]*\)|[*`]", lambda m: m[1] or "", s)
    mapped = {"InjectiveLabs/" + r["n"]: r for r in load("maps/site/data/InjectiveLabs.json")}
    order = [c["name"] for c in load("maps/InjectiveLabs/repomapper.json")["categories"]]
    out = []
    for r in load("data/repos.json"):
        name, m = r["full_name"], mapped.get(r["full_name"], {})
        out.append({"name": name, "url": r["html_url"], "lang": r["language"] or "",
                    "desc": r["description"] or plain(uses.get(name.lower(), "")),
                    "group": m.get("c") or name.split("/")[0], "pushed": r["pushed_at"][:10],
                    "fork": m.get("u", "") if r["fork"] else "", "isFork": r["fork"], "archived": r["archived"]})
    rank = lambda r: (order.index(r["group"]) if r["group"] in order else len(order), r["group"],
                      r["archived"], r["isFork"], r["name"].lower())
    return sorted(out, key=rank)


def main():
    readme = (ROOT / "README.md").read_text()
    part = lambda title: re.search(rf"^## {re.escape(title)}\n(.*?)(?=^## |\Z)", readme, flags=re.M | re.S)[1].strip()
    goals = [[c.strip() for c in row.strip("|").split("|")] for row in part("What do you want to build?").split("\n")[2:]]
    guides = [{"id": i, "label": label, "md": (ROOT / "docs" / f"{i}.md").read_text()} for i, label in GUIDES]
    view = {
        "checked": re.search(r"Checked (\d{4}-\d\d-\d\d)", readme)[1],
        "goals": goals, "before": part("Know before you start"), "guides": guides,
        "docs": [{"title": d["title"], "url": d["url"], "desc": d["description"], "group": d["section"]}
                 for d in load("data/docs.json")],
        "repos": repos((ROOT / "docs/source-map.md").read_text()),
    }
    (ROOT / "data/view.js").write_text("window.VIEW = " + json.dumps(view, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print(f"data/view.js: {len(goals)} goals, {len(guides)} guides, {len(view['docs'])} docs pages, {len(view['repos'])} repositories")


if __name__ == "__main__":
    main()
