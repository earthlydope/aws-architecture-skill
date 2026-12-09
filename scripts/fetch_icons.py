#!/usr/bin/env python3
"""Find, download, index and search the latest official AWS Architecture Icons.

  python3 fetch_icons.py check                       # read the official page: newest release, file, size; compare with installed
  python3 fetch_icons.py download --yes              # download + unzip SVGs into assets/icons/aws/<release>/ (ASK FIRST)
  python3 fetch_icons.py reindex                     # rebuild assets/icons/index.json from the installed files
  python3 fetch_icons.py find "S3 Vectors"           # search icons by service name, alias or resource name
  python3 fetch_icons.py list --kind group           # list icons of one kind: service, resource, category, group

Downloading is a file download from aws.amazon.com: get the person's agreement first, quoting the file name, source and
size that 'check' prints. AWS releases icon packages quarterly (end of Jan, Apr, Jul; none in Q4), so 'check' normally
shows the July release in Q4 and the January release from February on.

Kept from the package (SVG only, scalable): service icons at 64 px, resource icons at 48 px (Light and Dark where both
exist), category icons at 64 px, group icons at 32 px. PNG files and the other sizes are dropped; they add no information."""
import argparse, datetime, hashlib, html, io, json, os, re, sys, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.normpath(os.path.join(HERE, "..", "assets", "icons"))
MANIFEST = os.path.join(ICONS, "manifest.json")
INDEX = os.path.join(ICONS, "index.json")
PAGE = "https://aws.amazon.com/architecture/icons/"
UA = {"User-Agent": "Mozilla/5.0 (architecture icons check)"}
ZIP_RX = re.compile(r"https://[^\"'\s<>]+?/Icon-package_(\d{2})(\d{2})(\d{4})\.[0-9a-f]+\.zip")
PPTX_RX = re.compile(r"https://[^\"'\s<>]+?/Microsoft-PPTx-toolkits_(\d{2})(\d{2})(\d{4})\.[0-9a-f]+\.zip")


def get(url, binary=False, timeout=120):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    return data if binary else data.decode("utf8", "ignore")


def head_size(url):
    try:
        req = urllib.request.Request(url, headers=UA, method="HEAD")
        with urllib.request.urlopen(req, timeout=30) as r:
            n = r.headers.get("Content-Length")
            return int(n) if n else None
    except Exception:
        return None


def discover():
    s = get(PAGE)
    zips = sorted({m.group(0): (m.group(3), m.group(1), m.group(2)) for m in ZIP_RX.finditer(s)}.items(), key=lambda kv: kv[1])
    if not zips:
        sys.exit(f"No Icon-package zip link found on {PAGE}. The page layout may have changed: open it and look for 'Icon package'.")
    url, (yyyy, mm, dd) = zips[-1][0], zips[-1][1]
    pptx = sorted({m.group(0) for m in PPTX_RX.finditer(s)})
    return {"url": url, "release_date": f"{yyyy}-{mm}-{dd}", "package": f"Icon-package_{mm}{dd}{yyyy}",
            "pptx_url": pptx[-1] if pptx else None}


def load_manifest():
    if os.path.exists(MANIFEST):
        with open(MANIFEST) as f:
            return json.load(f)
    return {"packs": {}}


def cmd_check(a):
    d = discover()
    size = head_size(d["url"])
    man = load_manifest().get("packs", {}).get("aws", {})
    inst = man.get("release_date")
    state = "not installed" if not inst else ("installed, current" if inst == d["release_date"] else f"installed {inst}: OUT OF DATE")
    print(f"Official AWS Architecture Icons, checked {datetime.date.today()}:")
    print(f"- newest release on the page: {d['release_date']} ({d['package']}) | {state}")
    print(f"    page: {PAGE}")
    print(f"    file: {os.path.basename(d['url'])} | source: {d['url']}" + (f" | size: {size/1e6:.1f} MB" if size else " | size: unknown"))
    if d["pptx_url"]:
        print(f"    PowerPoint toolkit (guidelines deck, not needed for draw.io): {d['pptx_url']}")
    print("\nTo install, ask the person first (file, source, size above), then: fetch_icons.py download --yes")


def keep(path):
    """Decide whether a zip member is kept, returning the relative target path or None."""
    p = path.replace("\\", "/")
    if p.startswith("/") or ".." in p.split("/") or "__MACOSX" in p or p.endswith("/") or not p.lower().endswith(".svg"):
        return None
    parts = p.split("/")
    top = parts[0]
    if top.startswith("Architecture-Service-Icons") and len(parts) >= 4 and parts[2] == "64":
        return p
    if top.startswith("Resource-Icons") and re.search(r"_48(_Light|_Dark)?\.svg$", parts[-1], re.I):
        return p
    if top.startswith("Category-Icons") and len(parts) >= 3 and parts[1].endswith("_64"):
        return p
    if top.startswith("Architecture-Group-Icons"):
        return p
    return None


def cmd_download(a):
    if not a.yes:
        sys.exit("Refusing to download without --yes. Ask the person first: this downloads a ~14 MB file from aws.amazon.com.")
    d = discover()
    data = get(d["url"], binary=True, timeout=600)
    sha = hashlib.sha256(data).hexdigest()
    dest = os.path.join(ICONS, "aws", d["package"])
    if os.path.isdir(dest):
        import shutil
        shutil.rmtree(dest)
    n = 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in z.namelist():
            rel = keep(name)
            if not rel:
                continue
            out = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "wb") as f:
                f.write(z.read(name))
            n += 1
    man = load_manifest()
    man["packs"]["aws"] = {
        "title": "AWS Architecture Icons", "release_date": d["release_date"], "version": d["package"],
        "source": d["url"], "page": PAGE, "downloaded_on": datetime.date.today().isoformat(),
        "sha256": sha, "path": os.path.relpath(dest, ICONS), "files_kept": n,
        "kept": "SVG only: service 64 px, resource 48 px (Light/Dark), category 64 px, group 32 px"}
    os.makedirs(ICONS, exist_ok=True)
    with open(MANIFEST, "w") as f:
        json.dump(man, f, indent=1)
    print(f"aws {d['release_date']} -> {dest} ({n} SVG files kept, sha256 {sha[:16]}...)")
    cmd_reindex(a)


def human(s):
    return s.replace("-", " ").replace("_", " ").strip()


def build_index(root):
    entries = []
    for dp, _, fs in os.walk(root):
        for f in sorted(fs):
            if not f.lower().endswith(".svg"):
                continue
            rel = os.path.relpath(os.path.join(dp, f), ICONS)
            top = os.path.relpath(dp, root).split(os.sep)[0]
            stem = f[:-4]
            if top.startswith("Architecture-Service-Icons"):
                m = re.match(r"Arch_(.+?)_64$", stem)
                if not m:
                    continue
                key = m.group(1)
                variant = None
                mv = re.match(r"(.+?)_(Light|Dark)$", key)
                if mv:
                    key, variant = mv.group(1), mv.group(2).lower()
                cat = human(top_cat(dp)).replace("Arch ", "")
                entries.append({"kind": "service", "category": cat, "key": key, "name": human(key), "variant": variant, "file": rel})
            elif top.startswith("Resource-Icons"):
                m = re.match(r"Res_(.+?)_48(?:_(Light|Dark))?$", stem)
                if not m:
                    continue
                body, variant = m.group(1), (m.group(2) or "").lower() or None
                svc, _, res = body.partition("_")
                cat = human(top_cat(dp)).replace("Res ", "")
                entries.append({"kind": "resource", "category": cat, "key": body, "service": human(svc), "name": human(res or svc),
                                "variant": variant, "file": rel})
            elif top.startswith("Category-Icons"):
                m = re.match(r"Arch-Category_(.+?)_64$", stem)
                if m:
                    entries.append({"kind": "category", "category": human(m.group(1)), "key": m.group(1), "name": human(m.group(1)), "variant": None, "file": rel})
            elif top.startswith("Architecture-Group-Icons"):
                m = re.match(r"(.+?)_32(_Dark)?$", stem)
                if m:
                    color = ""
                    try:
                        c = re.search(r'<rect[^>]*fill="(#[0-9A-Fa-f]{6})"', open(os.path.join(dp, f), encoding="utf8").read())
                        color = c.group(1) if c else ""
                    except Exception:
                        pass
                    entries.append({"kind": "group", "category": "Group", "key": m.group(1) + ("_Dark" if m.group(2) else ""),
                                    "name": human(m.group(1)) + (" (dark)" if m.group(2) else ""), "variant": "dark" if m.group(2) else None,
                                    "file": rel, "color": color})
    entries.sort(key=lambda e: (e["kind"], e["category"], e["key"]))
    return entries


def top_cat(dp):
    for part in dp.split(os.sep):
        if part.startswith(("Arch_", "Res_")):
            return part
    return ""


def cmd_reindex(a):
    man = load_manifest().get("packs", {}).get("aws")
    if not man:
        sys.exit("No icon pack installed. Run 'check', ask the person, then 'download --yes'.")
    root = os.path.join(ICONS, man["path"])
    entries = build_index(root)
    counts = {}
    for e in entries:
        counts[e["kind"]] = counts.get(e["kind"], 0) + 1
    out = {"release_date": man["release_date"], "package": man["version"], "counts": counts, "entries": entries}
    with open(INDEX, "w") as f:
        json.dump(out, f, indent=0)
    print(f"index: {INDEX}  {counts}")


def load_index():
    if not os.path.exists(INDEX):
        sys.exit("No icon index. Run 'download --yes' (after asking) or 'reindex'.")
    with open(INDEX) as f:
        return json.load(f)


def _stem(w):
    w = w.lower()
    for suf in ("ies", "es", "s"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)] + ("y" if suf == "ies" else "")
    return w


def search(query, kinds=("service", "resource"), limit=8, idx=None):
    """Rank icons by query words in name/service; the catalogue's aliases (EKS, ALB, SQS ...) are expanded first."""
    idx = idx or load_index()
    words = [w for w in re.findall(r"[a-z0-9]+", query.lower()) if w not in ("amazon", "aws", "the", "and", "icon")]
    expanded = set(words)
    try:
        cat = json.load(open(os.path.join(HERE, "catalogue.json")))["services"]
        q = query.strip().lower()
        for s in cat:
            names = [s["name"]] + s.get("aliases", []) + s.get("label_aliases", [])
            if any(n.lower() == q for n in names) and s.get("icon"):
                expanded |= {w for w in re.findall(r"[a-z0-9]+", s["icon"].lower()) if w not in ("amazon", "aws")}
    except Exception:
        pass
    if not words:
        words = re.findall(r"[a-z0-9]+", query.lower())
    full = "".join(words)
    need = max(1, len(words) - 1)
    hits = []
    for e in idx["entries"]:
        if e["kind"] not in kinds:
            continue
        hay = re.sub(r"[^a-z0-9]", "", (e["key"] + " " + e["name"]).lower())
        score = sum(1 for w in words if _stem(w) in hay)
        if score < need and not all(_stem(w) in hay for w in expanded if w):
            continue
        if full in hay:
            score += 2
        if e["name"].lower() == query.lower():
            score += 3
        rank = (-score, 0 if e["kind"] == "service" else 1, 1 if e.get("variant") == "dark" else 0, len(e["key"]))
        hits.append((rank, e))
    hits.sort(key=lambda x: x[0])
    return [e for _, e in hits[:limit]]


def cmd_find(a):
    idx = load_index()
    res = search(a.name, tuple(a.kind.split(",")), a.limit, idx)
    for e in res:
        extra = f" [{e['variant']}]" if e.get("variant") else ""
        label = e["name"] if e["kind"] != "resource" else f"{e['service']} / {e['name']}"
        print(f"{e['kind']:8} {e['category'][:26]:26} {label}{extra}\n         {os.path.join(ICONS, e['file'])}")
    if not res:
        print("No match. Try other words: icon names follow service names (e.g. 'Elastic Load Balancing', 'Route 53').")


def cmd_list(a):
    idx = load_index()
    for e in idx["entries"]:
        if e["kind"] == a.kind:
            print(f"{e['category']} | {e['key']} | {e['file']}" + (f" | {e['color']}" if e.get("color") else ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.set_defaults(fn=cmd_check)
    p = sub.add_parser("download"); p.add_argument("--yes", action="store_true"); p.set_defaults(fn=cmd_download)
    p = sub.add_parser("reindex"); p.set_defaults(fn=cmd_reindex)
    p = sub.add_parser("find"); p.add_argument("name"); p.add_argument("--limit", type=int, default=8)
    p.add_argument("--kind", default="service,resource", help="comma list: service,resource,category,group"); p.set_defaults(fn=cmd_find)
    p = sub.add_parser("list"); p.add_argument("--kind", default="group", choices=["service", "resource", "category", "group"]); p.set_defaults(fn=cmd_list)
    a = ap.parse_args(); a.fn(a)
