#!/usr/bin/env python3
"""Writes references/icon-map.md: service name -> icon file, plus the resource icons of each service and the group icons.

    python3 build_icon_map.py        (after fetch_icons.py download/reindex and build_catalogue.py)

The map is generated, never edited by hand: re-run it after every icon release."""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.normpath(os.path.join(HERE, "..", "assets", "icons"))
OUT = os.path.normpath(os.path.join(HERE, "..", "references", "icon-map.md"))
idx = json.load(open(os.path.join(ICONS, "index.json")))
cat = json.load(open(os.path.join(HERE, "catalogue.json")))["services"]
man = json.load(open(os.path.join(ICONS, "manifest.json")))["packs"]["aws"]
svc = {}
for e in idx["entries"]:
    if e["kind"] == "service" and (e["key"] not in svc or e["variant"] in (None, "light")):
        svc[e["key"]] = e
res = collections.defaultdict(list)
for e in idx["entries"]:
    if e["kind"] == "resource" and e["variant"] in (None, "light"):
        res[e["service"]].append(e)
by_icon = collections.defaultdict(list)
for s in cat:
    if s.get("icon"):
        by_icon[s["icon"]].append(s)
L = []
w = L.append
w(f"# Icon map: service name to icon file\n")
w(f"Generated from AWS Architecture Icons release **{man['release_date']}** ({man['version']}), downloaded {man['downloaded_on']}, and `scripts/catalogue.json`. "
  "Paths are relative to `assets/icons/`. Do not edit: run `python3 scripts/build_icon_map.py`. In a diagram spec, use the service name, an alias, "
  "the icon key (file name between `Arch_` and `_64`), or `res:<resource key>`.\n")
w("**An icon in this table does not mean the service is open to new customers.** The *Lifecycle* column copies AWS's own maintenance, sunset and shutdown tables "
  f"(references/lifecycle.json, fetched {json.load(open(os.path.join(HERE,'..','references','lifecycle.json')))['fetched_on']}); re-run `scripts/aws_lifecycle.py refresh` before use.\n")
cats = collections.defaultdict(list)
for k, e in svc.items():
    cats[e["category"]].append((e["name"], k, e))
w("## Service icons (64 px SVG)\n")
for c in sorted(cats):
    w(f"### {c}\n")
    w("| Service (icon name) | Catalogue name | Icon key | Lifecycle | Resource icons |")
    w("|---|---|---|---|---|")
    for name, k, e in sorted(cats[c]):
        entries = by_icon.get(k, [])
        cn = "; ".join(sorted({s["name"] for s in entries})) if entries else ""
        life = "; ".join(sorted({f"{s['lifecycle']['stage']}" for s in entries if s.get("lifecycle")}))
        svc_name = e["name"].replace("&", "&amp;")
        n_res = sum(len(v) for sn, v in res.items() if sn.replace(" ", "-").lower() == k.lower() or sn.lower() == name.lower())
        w(f"| {svc_name} | {cn} | `{k}` | {life} | {n_res or ''} |")
    w("")
w("## Services in the catalogue that use another service's icon, or a resource icon, or none\n")
w("| Catalogue name | Icon used | Kind | Note |")
w("|---|---|---|---|")
for s in cat:
    if not s.get("curated"):
        continue
    if s["icon_kind"] == "resource":
        w(f"| {s['name']} | `res:{s['icon']}` | resource icon | |")
    elif not s["icon"]:
        w(f"| {s['name']} | none | **no official icon**: plain labelled tile | |")
    elif sum(1 for t in by_icon[s["icon"]] if t["curated"]) > 1:
        w(f"| {s['name']} | `{s['icon']}` | shared service icon | other services share it: {', '.join(t['name'] for t in by_icon[s['icon']] if t['name'] != s['name'])[:120]} |")
w("")
w("## Resource icons by service (48 px SVG; Light variant; General Icons also have a Dark variant)\n")
for sn in sorted(res):
    items = sorted(res[sn], key=lambda e: e["name"])
    w(f"- **{sn}**: " + "; ".join(f"{e['name']} (`{e['key']}`)" for e in items))
w("")
w("## Group icons (32 px SVG) and category icons (64 px SVG)\n")
w("| Group | Border colour | Icon key |")
w("|---|---|---|")
for e in idx["entries"]:
    if e["kind"] == "group":
        w(f"| {e['name']} | {e.get('color','')} | `{e['key']}` |")
w("")
w("Category icons: " + "; ".join(e["name"] for e in idx["entries"] if e["kind"] == "category") + ".\n")
w("Group boxes that have no icon file in the package (Availability Zone, security group, generic group, Step Functions workflow, Elastic Beanstalk container) are "
  "drawn as plain bordered boxes by `build_diagram.py`: types `az`, `security-group`, `generic`.\n")
open(OUT, "w").write("\n".join(L))
print(f"wrote {OUT}: {len(svc)} service icons, {sum(len(v) for v in res.values())} resource icons")
