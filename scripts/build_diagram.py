#!/usr/bin/env python3
"""Build an AWS architecture diagram (draw.io, PNG, PDF, SVG) from a JSON spec, using only the official AWS Architecture Icons.

  python3 build_diagram.py spec.json --out out/name [--export png,pdf,svg] [--scale 2] [--no-lint]
  python3 build_diagram.py --example > spec.json          # print a small example spec
  python3 build_diagram.py --icons "Amazon Bedrock"       # show how a name resolves to an icon

Output: <out>.drawio (editable, icons embedded, so the file is self-contained) and, with --export, <out>.png / .pdf / .svg made with
the draw.io desktop command line (`drawio` on the PATH, or /Applications/draw.io.app). Edges are drawn as explicit poly-lines, so
the picture is exactly what the spec says; if you move an icon in draw.io, move its arrows too.

Spec (JSON). Everything is optional except pages/title:
{ "title": "...answer-style title", "subtitle": "scope line", "page": "A3" | "A4" | {"w":1654,"h":1169},
  "footer": {"doc": "Document name", "ref": "Page ref", "version": "v1.0", "asof": "auto" | "2026-12-09"},
  "grid": {"dx": 150, "dy": 130, "pad": 28, "head": 48},              # default cell grid for nodes placed with "at": [col, row]
  "groups": [ {"id": "cloud", "type": "aws-cloud", "label": "AWS Cloud", "x": 40, "y": 110, "w": 900, "h": 600, "parent": null} ],
  "nodes":  [ {"id": "fn", "icon": "AWS Lambda", "label": "AWS Lambda", "sub": "validates input", "parent": "cloud", "at": [1, 0]},
              {"id": "user", "icon": "User", "label": "Customers", "x": 60, "y": 300},
              {"id": "x", "icon": "none", "label": "AWS Greenlight", "sub": "Preview", "x": 500, "y": 200} ],
  "edges":  [ {"from": "user", "to": "fn", "step": 1, "label": "HTTPS 443", "style": "solid|dashed|dotted", "both": false,
               "via": [[300, 320]], "from_side": "r", "to_side": "l", "note": "text for the data-flow key", "badge_t": 0.3} ],
  "legend": true, "steps_title": "Data flow", "notes": ["optional lines under the key"] }
Group types: aws-cloud (AWS logo variant, the deck's default), aws-cloud-china (cloud icon, for Regions where the AWS logo cannot be used), region, az, vpc, public-subnet, private-subnet, security-group, asg, account, corporate-dc, generic,
server-contents, ec2-contents, and "category:<AWS category>" (for example "category:Analytics") for a service-coloured group.
Icon names resolve, in order: exact icon key, 'res:<resource key or name>', catalogue name/alias/old name, General icon name
(User, Users, Client, Internet, Document ...). An unknown name is an ERROR with suggestions: never a silent guess. Use "none" for a
plain labelled tile when AWS has no official icon (the footer then says so)."""
import argparse, base64, datetime, html, json, math, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.normpath(os.path.join(HERE, "..", "assets", "icons"))
sys.path.insert(0, HERE)

FONT = "Arial"
TXT, SUB, LINE = "#232F3E", "#5F6B7A", "#232F3E"
PAGES = {"A3": (1587, 1123), "A4": (1123, 794)}
GROUPS = {  # type: (stroke, dashed, fill, group icon key)
    "aws-cloud": ("#242F3E", False, "none", "AWS-Cloud-logo"), "aws-cloud-china": ("#242F3E", False, "none", "AWS-Cloud"), "region": ("#00A4A6", True, "none", "Region"),
    "az": ("#00A4A6", True, "none", None), "vpc": ("#8C4FFF", False, "none", "Virtual-private-cloud-VPC"),
    "public-subnet": ("#7AA116", False, "#F7FAEE", "Public-subnet"), "private-subnet": ("#00A4A6", False, "#EAF7F7", "Private-subnet"),
    "security-group": ("#DD344C", True, "none", None), "asg": ("#ED7100", True, "none", "Auto-Scaling-group"),
    "account": ("#E7157B", False, "none", "AWS-Account"), "corporate-dc": ("#7D8998", False, "none", "Corporate-data-center"),
    "generic": ("#7D8998", True, "none", None), "server-contents": ("#7D8998", False, "none", "Server-contents"),
    "ec2-contents": ("#ED7100", False, "none", "EC2-instance-contents"),
}


# ----------------------------------------------------------------------------------------------- icons
class Icons:
    def __init__(self):
        p = os.path.join(ICONS, "index.json")
        if not os.path.exists(p):
            sys.exit("No icon index. Install the icons first: python3 scripts/fetch_icons.py download --yes (ask the person first).")
        self.idx = json.load(open(p))
        self.service = {}
        self.resource = {}
        self.general = {}
        self.group = {}
        self.category = {}
        for e in self.idx["entries"]:
            k = e["kind"]
            if k == "service" and (e["key"] not in self.service or e["variant"] in (None, "light")):
                self.service[e["key"]] = e
            elif k == "resource" and e["variant"] in (None, "light"):
                self.resource[e["key"]] = e
                if e["category"].lower().startswith("general"):
                    self.general[re.sub(r"[^a-z0-9]", "", e["name"].lower())] = e
            elif k == "group" and e["variant"] is None:
                self.group[e["key"]] = e
            elif k == "category":
                self.category[re.sub(r"[^a-z0-9]", "", e["name"].lower())] = e
        try:
            self.cat = json.load(open(os.path.join(HERE, "catalogue.json")))["services"]
        except Exception:
            self.cat = []
        self.byname = {}
        for s in self.cat:
            for n in [s["name"]] + s["aliases"] + s["old_names"] + s["label_aliases"]:
                self.byname.setdefault(self._n(n), s)
            self.byname.setdefault(self._n(re.sub(r"\s*\(.*?\)", "", s["name"])), s)

    @staticmethod
    def _n(s):
        return re.sub(r"[^a-z0-9]", "", s.lower())

    def resolve(self, q):
        """Return (entry, note) or (None, reason) when q == 'none'. Raises KeyError with suggestions."""
        if q is None or q.strip().lower() in ("none", "tile", ""):
            return None, "tile"
        if q in self.service:
            return self.service[q], ""
        if q.lower().startswith("res:"):
            r = q[4:].strip()
            if r in self.resource:
                return self.resource[r], ""
            n = self._n(r)
            for e in self.resource.values():
                if self._n(e["key"]) == n or self._n(e["service"] + e["name"]) == n or self._n(e["name"]) == n:
                    return e, ""
            raise KeyError(self._suggest(r, ("resource",)))
        s = self.byname.get(self._n(q))
        if s:
            ic = s.get("icon")
            if not ic:
                return None, f"{s['name']}: no official icon in this release"
            e = self.service.get(ic) or self.resource.get(ic)
            if e:
                return e, ""
        g = self.general.get(self._n(q))
        if g:
            return g, ""
        raise KeyError(self._suggest(q, ("service", "resource")))

    def _suggest(self, q, kinds):
        try:
            from fetch_icons import search
        except Exception:
            return f"icon '{q}' not found"
        hits = search(q, kinds, 5, self.idx)
        return f"icon '{q}' not found. Closest: " + "; ".join(f"{h['name'] if h['kind']=='service' else h['service']+' / '+h['name']}" for h in hits) + \
               ". Use the exact name, 'res:<name>', or \"none\" for a plain tile."

    def uri(self, entry):
        data = open(os.path.join(ICONS, entry["file"]), "rb").read()
        return "data:image/svg+xml," + base64.b64encode(data).decode()  # draw.io style syntax: no ';base64' (';' ends a style item)

    def group_uri(self, key):
        e = self.group.get(key)
        if not e:
            raise KeyError(f"group icon '{key}' not found")
        return self.uri(e)

    def category_color(self, cat):
        n = self._n(cat)
        for e in self.service.values():
            if self._n(e["category"]) == n or self._n(e["category"]).startswith(n):
                t = open(os.path.join(ICONS, e["file"]), encoding="utf8").read()
                m = re.search(r'Icon-Architecture-BG[^>]*fill="(#[0-9A-Fa-f]{6})"', t)
                if m:
                    return m.group(1)
        return "#7D8998"


# ----------------------------------------------------------------------------------------------- helpers
def esc(s):
    return html.escape(s, quote=True)


def text_w(s, size=12):
    return int(sum((0.62 if c.isupper() or c.isdigit() else 0.5) for c in s) * size) + 6


def wrap(s, width_px, size=12):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(t, size) <= width_px or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


class Canvas:
    def __init__(self, pid, name, w, h):
        self.pid, self.name, self.w, self.h = pid, name, w, h
        self.cells, self.n = [], 1
        self.boxes = {}  # id -> (x,y,w,h) of icon boxes for collision checks

    def nid(self):
        self.n += 1
        return f"{self.pid}-{self.n}"

    def vertex(self, x, y, w, h, value, style, parent="1", cid=None):
        cid = cid or self.nid()
        self.cells.append(f'<mxCell id="{cid}" value="{esc(value)}" style="{esc(style)}" vertex="1" parent="{parent}">'
                          f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/></mxCell>')
        return cid

    def text(self, x, y, w, h, value, size=12, color=TXT, align="left", valign="top", bold=False, italic=False, parent="1", extra=""):
        st = (f"text;html=1;whiteSpace=wrap;fontFamily={FONT};fontSize={size};fontColor={color};align={align};verticalAlign={valign};"
              f"spacing=0;spacingLeft=0;spacingRight=0;fontStyle={(1 if bold else 0) + (2 if italic else 0)};{extra}")
        return self.vertex(x, y, w, h, value, st, parent)

    def edge(self, pts, color=LINE, width=2, dashed=None, start=False, end=True):
        cid = self.nid()
        style = (f"html=1;rounded=0;endArrow={'open' if end else 'none'};endFill=0;endSize=8;startArrow={'open' if start else 'none'};"
                 f"startFill=0;startSize=8;strokeColor={color};strokeWidth={width};")
        if dashed == "dashed":
            style += "dashed=1;dashPattern=8 4;"
        elif dashed == "dotted":
            style += "dashed=1;dashPattern=2 4;"
        mid = "".join(f'<mxPoint x="{x:.1f}" y="{y:.1f}"/>' for x, y in pts[1:-1])
        geo = (f'<mxGeometry relative="1" as="geometry"><mxPoint x="{pts[0][0]:.1f}" y="{pts[0][1]:.1f}" as="sourcePoint"/>'
               f'<mxPoint x="{pts[-1][0]:.1f}" y="{pts[-1][1]:.1f}" as="targetPoint"/>'
               + (f'<Array as="points">{mid}</Array>' if mid else "") + "</mxGeometry>")
        self.cells.append(f'<mxCell id="{cid}" value="" style="{esc(style)}" edge="1" parent="1">{geo}</mxCell>')
        return cid

    def xml(self):
        return (f'<diagram id="{self.pid}" name="{esc(self.name)}"><mxGraphModel dx="0" dy="0" grid="0" gridSize="10" guides="1" tooltips="1" '
                f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.w}" pageHeight="{self.h}" math="0" shadow="0" background="#FFFFFF">'
                f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(self.cells) + "</root></mxGraphModel></diagram>")


# ----------------------------------------------------------------------------------------------- page builder
def build_page(spec, idx, icons, warnings):
    pw, ph = spec.get("page", "A3"), None
    if isinstance(pw, dict):
        pw, ph = pw["w"], pw["h"]
    else:
        pw, ph = PAGES.get(pw, PAGES["A3"])
    cv = Canvas(f"p{idx}", spec.get("name") or spec.get("title", f"Page {idx}")[:40], pw, ph)
    g = {"dx": 150, "dy": 130, "pad": 28, "head": 48}
    g.update(spec.get("grid", {}))
    ICON = int(spec.get("icon_size", 56))
    footer = spec.get("footer", {})
    asof = footer.get("asof", "auto")
    if asof == "auto":
        asof = datetime.date.today().isoformat()
    tiles = []

    # --- header
    cv.text(32, 22, pw - 64, 18, (spec.get("kicker") or "").upper(), size=12, color="#0972D3", bold=True)
    cv.text(32, 40, pw - 64, 32, esc(spec["title"]), size=22, bold=True)
    if spec.get("subtitle"):
        cv.text(32, 74, pw - 64, 20, esc(spec["subtitle"]), size=13, color=SUB)

    groups = {x["id"]: dict(x) for x in spec.get("groups", [])}
    nodes = {x["id"]: dict(x) for x in spec.get("nodes", [])}
    for gr in groups.values():
        gr.setdefault("type", "generic")
        if gr["type"] not in GROUPS and not gr["type"].startswith("category:"):
            raise SystemExit(f"group '{gr['id']}': unknown type '{gr['type']}'")

    def gdef(gr):
        t = gr["type"]
        if t.startswith("category:"):
            col = icons.category_color(t.split(":", 1)[1])
            return col, False, "none", None
        return GROUPS[t]

    # --- node geometry (grid placement relative to parent)
    def origin(parent):
        if parent and parent in groups:
            gx = groups[parent]
            gg = dict(g); gg.update(gx.get("grid", {}))
            return gx.get("x", 0) + gg["pad"], gx.get("y", 0) + gg["head"], gg
        return g["pad"], 110, g
    for n in nodes.values():
        if "x" not in n:
            if "at" not in n:
                raise SystemExit(f"node '{n['id']}': give x,y or at:[col,row]")
            ox, oy, gg = origin(n.get("parent"))
            n["x"] = ox + n["at"][0] * gg["dx"] + (gg["dx"] - ICON) / 2 - gg["pad"] / 2 + (n.get("dx", 0))
            n["y"] = oy + n["at"][1] * gg["dy"] + n.get("dy", 0)
        n.setdefault("size", ICON)

    # --- fit groups to children when w/h are missing
    def children_boxes(gid):
        bs = [(n["x"] - 6, n["y"] - 4, n["x"] + n["size"] + 6, n["y"] + n["size"] + 4 + 16 * (1 + (1 if n.get("sub") else 0)) + 14)
              for n in nodes.values() if n.get("parent") == gid]
        for c in groups.values():
            if c.get("parent") == gid:
                fit(c)
                bs.append((c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"]))
        return bs

    def fit(gr):
        if "w" in gr and "h" in gr:
            return
        bs = children_boxes(gr["id"])
        gg = dict(g); gg.update(gr.get("grid", {}))
        if "x" not in gr or "y" not in gr:
            raise SystemExit(f"group '{gr['id']}': give x and y")
        if bs:
            gr.setdefault("w", max(b[2] for b in bs) - gr["x"] + gg["pad"] / 2 + 8)
            gr.setdefault("h", max(b[3] for b in bs) - gr["y"] + gg["pad"] / 2 + 6)
        else:
            gr.setdefault("w", 200); gr.setdefault("h", 120)
    for gr in groups.values():
        fit(gr)

    # --- draw groups outermost first (z-order by nesting depth)
    def depth(gr):
        d, p = 0, gr.get("parent")
        while p:
            d += 1; p = groups[p].get("parent") if p in groups else None
        return d
    cv.boxes_groups = {}
    for gr in sorted(groups.values(), key=depth):
        col, dashed, fill, gicon = gdef(gr)
        st = f"rounded=0;html=1;whiteSpace=wrap;fillColor={fill};strokeColor={col};strokeWidth=1.5;" + ("dashed=1;dashPattern=6 4;" if dashed else "")
        cv.vertex(gr["x"], gr["y"], gr["w"], gr["h"], "", st, cid=f"g-{gr['id']}")
        lx = gr["x"] + 8
        if gicon:
            cv.vertex(gr["x"], gr["y"], 32, 32, "", f"shape=image;image={icons.group_uri(gicon)};aspect=fixed;imageAspect=0;html=1;")
            lx = gr["x"] + 40
        cv.text(lx, gr["y"] + (6 if gicon else 7), gr["w"] - (lx - gr["x"]) - 8, 20, esc(gr.get("label", "")), size=12, bold=False)
        cv.boxes_groups[gr["id"]] = (gr["x"], gr["y"], gr["w"], gr["h"])
        if gr.get("sub"):
            cv.text(lx, gr["y"] + 24 if gicon else gr["y"] + 25, gr["w"] - 16, 16, esc(gr["sub"]), size=12, color=SUB)

    # --- nodes
    label_boxes = {}
    for n in nodes.values():
        s = n["size"]
        entry, why = icons.resolve(n.get("icon"))
        label_w = int(n.get("label_w", max(s + 70, 120)))
        lines = wrap(n.get("label", ""), label_w - 4)
        if len(lines) > 2:
            warnings.append(f"node '{n['id']}': label wraps to {len(lines)} lines; AWS asks for two at most. Shorten it.")
        lab = "<b>" + "<br>".join(esc(l) for l in lines) + "</b>"
        if n.get("sub"):
            lab += f'<br><font color="{SUB}">' + "<br>".join(esc(l) for l in wrap(n["sub"], label_w - 4)) + "</font>"
        nlines = len(lines) + (len(wrap(n["sub"], label_w - 4)) if n.get("sub") else 0)
        if entry:
            cv.vertex(n["x"], n["y"], s, s, "", f"shape=image;image={icons.uri(entry)};aspect=fixed;imageAspect=0;html=1;", cid=f"n-{n['id']}")
        else:
            ws = [w for w in re.findall(r"[A-Za-z0-9]+", n.get("label", "?")) if w.lower() not in ("aws", "amazon")] or ["?"]
            ab = (ws[0][:2] if len(ws) == 1 else "".join(w[0] for w in ws[:3])).upper()
            cv.vertex(n["x"], n["y"], s, s, ab, f"rounded=1;arcSize=10;html=1;fillColor=#F2F3F3;strokeColor=#7D8998;dashed=1;dashPattern=4 3;"
                      f"fontFamily={FONT};fontSize=14;fontStyle=1;fontColor=#545B64;align=center;verticalAlign=middle;", cid=f"n-{n['id']}")
            tiles.append(n.get("label", n["id"]))
        lh = 15 * nlines + 4
        cv.text(n["x"] + s / 2 - label_w / 2, n["y"] + s + 3, label_w, lh, lab, size=12, align="center", valign="top")
        cv.boxes[n["id"]] = (n["x"], n["y"], s, s)
        label_boxes[n["id"]] = (n["x"] + s / 2 - label_w / 2, n["y"] + s + 3, label_w, lh)
        # containment check
        p = n.get("parent")
        if p and p in groups:
            gx, gy, gw, gh = cv.boxes_groups[p]
            if n["x"] < gx or n["y"] < gy or n["x"] + s > gx + gw or n["y"] + s + lh > gy + gh:
                warnings.append(f"node '{n['id']}' sticks out of group '{p}'")

    # --- edges
    def box_of(i):
        if i in nodes:
            x, y, w, h = cv.boxes[i]
            lx, ly, lw, lh = label_boxes[i]
            return x, y, w, h, ly + lh - (y + h)  # extra height for the label under the icon
        if i in groups:
            x, y, w, h = cv.boxes_groups[i]
            return x, y, w, h, 0
        raise SystemExit(f"edge refers to unknown id '{i}'")

    def anchor(i, side):
        x, y, w, h, lab = box_of(i)
        return {"r": (x + w, y + h / 2), "l": (x, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h + lab)}[side]

    def route(e):
        a, b = e["from"], e["to"]
        ax, ay, aw, ah, al = box_of(a)
        bx, by, bw, bh, bl = box_of(b)
        acx, acy, bcx, bcy = ax + aw / 2, ay + ah / 2, bx + bw / 2, by + bh / 2
        dx, dy = bcx - acx, bcy - acy
        fs, ts = e.get("from_side"), e.get("to_side")
        if not fs or not ts:
            if abs(dx) >= abs(dy):
                fs, ts = ("r", "l") if dx >= 0 else ("l", "r")
            else:
                fs, ts = ("b", "t") if dy >= 0 else ("t", "b")
        p0, p1 = anchor(a, fs), anchor(b, ts)
        pad = 4
        p0 = {"r": (p0[0] + pad, p0[1]), "l": (p0[0] - pad, p0[1]), "t": (p0[0], p0[1] - pad), "b": (p0[0], p0[1] + pad)}[fs]
        p1 = {"r": (p1[0] + pad + 2, p1[1]), "l": (p1[0] - pad - 2, p1[1]), "t": (p1[0], p1[1] - pad - 2), "b": (p1[0], p1[1] + pad + 2)}[ts]
        if e.get("via"):
            return [p0] + [tuple(v) for v in e["via"]] + [p1]
        horiz0, horiz1 = fs in "lr", ts in "lr"
        if horiz0 and horiz1:
            if abs(p0[1] - p1[1]) < 6:
                return [p0, (p1[0], p0[1])]
            mx = (p0[0] + p1[0]) / 2
            return [p0, (mx, p0[1]), (mx, p1[1]), p1]
        if not horiz0 and not horiz1:
            if abs(p0[0] - p1[0]) < 6:
                return [p0, (p0[0], p1[1])]
            my = (p0[1] + p1[1]) / 2
            return [p0, (p0[0], my), (p1[0], my), p1]
        return [p0, (p1[0], p0[1]), p1] if horiz0 else [p0, (p0[0], p1[1]), p1]

    def seg_hits_box(p, q, box, skip_pad=2):
        x, y, w, h = box
        x0, x1, y0, y1 = x + skip_pad, x + w - skip_pad, y + skip_pad, y + h - skip_pad
        if abs(p[0] - q[0]) < 0.5:  # vertical
            return x0 < p[0] < x1 and max(min(p[1], q[1]), y0) < min(max(p[1], q[1]), y1)
        if abs(p[1] - q[1]) < 0.5:
            return y0 < p[1] < y1 and max(min(p[0], q[0]), x0) < min(max(p[0], q[0]), x1)
        return False

    steps = []
    callouts = []
    for k, e in enumerate(spec.get("edges", [])):
        pts = route(e)
        style = e.get("style", "solid")
        cv.edge(pts, color=e.get("color", LINE), dashed=None if style == "solid" else style, start=e.get("both", False))
        for i in range(len(pts) - 1):
            for nid_, box in list(cv.boxes.items()) + list(label_boxes.items()):
                if nid_ in (e["from"], e["to"]) and box in (cv.boxes.get(nid_), ):
                    continue
                if nid_ in (e["from"], e["to"]):
                    continue
                if seg_hits_box(pts[i], pts[i + 1], box):
                    warnings.append(f"edge {e['from']}->{e['to']} runs through node/label '{nid_}': add via points or move nodes")
        lens = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        total = sum(lens) or 1
        def at(frac):
            d, acc = total * frac, 0
            for i, L in enumerate(lens):
                if acc + L >= d:
                    t = (d - acc) / (L or 1)
                    return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t, i)
                acc += L
            return (pts[-1][0], pts[-1][1], len(lens) - 1)
        li = max(range(len(lens)), key=lambda i: lens[i])
        last = len(lens) - 1

        def on_seg(i, t):
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t)
        # callout: on the last segment (different arrows fanning out of one icon then get different positions)
        bt = e.get("badge_t", 0.3 if lens[last] >= 60 else 0.5)
        if e.get("step") is not None:
            if "at" in e:
                fx, fy, _ = at(e["at"])
            else:
                fx, fy = on_seg(last, bt)
            callouts.append((fx, fy, e["step"]))
            steps.append((e["step"], e.get("note") or e.get("label") or ""))
        if e.get("label"):
            lt = 0.68 if (li == last and e.get("step") is not None) else 0.5
            mx, my = on_seg(li, lt)
            w = text_w(e["label"], 12) + 8
            vertical = abs(pts[li][0] - pts[li + 1][0]) < 0.5
            ox, oy = (0, 0) if e.get("label_on_line", True) else ((w / 2 + 8, 0) if vertical else (0, -12))
            cv.text(mx - w / 2 + ox, my - 8 + oy, w, 16, esc(e["label"]), size=12, color="#3B4A5A", align="center", valign="middle", italic=True,
                    extra="labelBackgroundColor=#FFFFFF;")
    for fx, fy, n in callouts:
        cv.vertex(fx - 11, fy - 11, 22, 22, str(n), f"ellipse;html=1;fillColor=#000000;strokeColor=#FFFFFF;strokeWidth=1.5;fontColor=#FFFFFF;fontSize=12;fontStyle=1;"
                  f"fontFamily={FONT};align=center;verticalAlign=middle;spacing=0;")

    # --- data-flow key, legend, footer
    H = ph
    top = H - 196
    uniq = {}
    for n_, note_ in sorted(steps, key=lambda t: (t[0], not t[1])):  # a non-empty note wins when a step number is shared
        uniq.setdefault(n_, note_)
    steps = sorted(uniq.items())
    kx, kw = 32, pw - 64
    legend_w = 330 if spec.get("legend", True) else 0
    if steps:
        bw = kw - legend_w - (16 if legend_w else 0)
        cv.vertex(kx, top, bw, 150, "", "rounded=0;html=1;fillColor=#FFFFFF;strokeColor=#D5D9DE;")
        cv.text(kx + 12, top + 8, 300, 18, "<b>" + esc(spec.get("steps_title", "Data flow")) + "</b>", size=13)
        cols = 2 if len(steps) > 4 else 1
        per = -(-len(steps) // cols)
        cw = (bw - 24 - (cols - 1) * 20) / cols
        rowh = min(26, (150 - 36) / per)
        for j, (n, note) in enumerate(steps):
            c, r = divmod(j, per)
            xx, yy = kx + 12 + c * (cw + 20), top + 34 + r * rowh
            cv.vertex(xx, yy + 1, 18, 18, str(n), f"ellipse;html=1;fillColor=#000000;strokeColor=#FFFFFF;fontColor=#FFFFFF;fontSize=12;fontStyle=1;fontFamily={FONT};"
                      f"align=center;verticalAlign=middle;spacing=0;")
            cv.text(xx + 26, yy, cw - 28, rowh, esc(note), size=12)
    if spec.get("legend", True):
        lx = kx + kw - legend_w
        cv.vertex(lx, top, legend_w, 150, "", "rounded=0;html=1;fillColor=#FFFFFF;strokeColor=#D5D9DE;")
        cv.text(lx + 12, top + 8, 200, 18, "<b>Key</b>", size=13)
        items = [("solid", "Request or data flow"), ("dashed", "Asynchronous or event"), ("dotted", "Control, identity or telemetry")]
        for j, (sty, txt) in enumerate(items):
            yy = top + 40 + j * 24
            cv.edge([(lx + 14, yy), (lx + 74, yy)], dashed=None if sty == "solid" else sty)
            cv.text(lx + 86, yy - 9, legend_w - 100, 18, esc(txt), size=12, valign="middle")
        cv.vertex(lx + 14, top + 108, 18, 18, "1", f"ellipse;html=1;fillColor=#000000;strokeColor=#FFFFFF;fontColor=#FFFFFF;fontSize=12;fontStyle=1;"
                  f"fontFamily={FONT};align=center;verticalAlign=middle;spacing=0;")
        cv.text(lx + 86, top + 108, legend_w - 100, 18, "Step, see Data flow", size=12, valign="middle")
        if tiles:
            cv.vertex(lx + 44, top + 128, 18, 18, "", "rounded=1;arcSize=10;html=1;fillColor=#F2F3F3;strokeColor=#7D8998;dashed=1;dashPattern=4 3;")
            cv.text(lx + 86, top + 128, legend_w - 100, 18, "No official icon", size=12, valign="middle")
    for j, ln in enumerate(spec.get("notes", [])):
        cv.text(32, top - 22 - 18 * (len(spec["notes"]) - 1 - j), pw - 64, 18, esc(ln), size=12, color=SUB)
    man = json.load(open(os.path.join(ICONS, "manifest.json")))["packs"]["aws"]
    cv.edge([(32, H - 38), (pw - 32, H - 38)], color="#D5D9DE", width=1, end=False)
    foot = " · ".join(x for x in [footer.get("doc", ""), footer.get("ref", ""), footer.get("version", ""), f"As of {asof}",
                                  f"Icons: AWS Architecture Icons, release {man['release_date']}"] if x)
    if tiles:
        foot += " · No official icon available for: " + ", ".join(sorted(set(tiles)))
    cv.text(32, H - 32, pw - 64, 28, esc(foot), size=10, color="#6B7480", extra="spacingTop=2;")
    return cv


# ----------------------------------------------------------------------------------------------- export + CLI
def find_drawio():
    for c in (shutil.which("drawio"), "/opt/homebrew/bin/drawio", "/Applications/draw.io.app/Contents/MacOS/draw.io",
              "/usr/local/bin/drawio", "C:/Program Files/draw.io/draw.io.exe"):
        if c and os.path.exists(c):
            return c
    return None


def export(path, fmts, scale, pages):
    exe = find_drawio()
    if not exe:
        print("draw.io desktop not found: open the .drawio in draw.io and use File > Export, or install it (brew install --cask drawio).")
        return
    base = os.path.splitext(path)[0]
    one_based = True  # draw.io desktop 27.0.2+ numbers pages from 1, older versions from 0
    try:
        v = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=60).stdout.strip().split(".")
        one_based = tuple(int(x) for x in (v + ["0", "0"])[:3]) >= (27, 0, 2)
    except Exception:
        pass
    for f in fmts:
        if f == "pdf":
            cmd = [exe, "-x", "-f", "pdf", "-a", "-o", base + ".pdf", path]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            print("pdf:", base + ".pdf" if os.path.exists(base + ".pdf") else r.stderr[-300:], flush=True)
            continue
        for i in range(pages):
            out = f"{base}.{f}" if pages == 1 else f"{base}-{i + 1}.{f}"
            cmd = [exe, "-x", "-f", f, "-p", str(i + (1 if one_based else 0)), "-b", "10", "-o", out, path] + (["-s", str(scale)] if f == "png" else [])
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            print(f"{f}:", out if os.path.exists(out) else r.stderr[-300:], flush=True)


EXAMPLE = {
    "title": "Customers reach a serverless API that stores and serves documents",
    "subtitle": "Single Region, example only",
    "footer": {"doc": "Example architecture", "ref": "Page 1", "version": "v0.1"},
    "groups": [{"id": "cloud", "type": "aws-cloud", "label": "AWS Cloud", "x": 220, "y": 110, "w": 820, "h": 330},
               {"id": "region", "type": "region", "label": "Region", "parent": "cloud", "x": 244, "y": 160, "w": 770, "h": 260}],
    "nodes": [{"id": "user", "icon": "User", "label": "Customers", "x": 80, "y": 250},
              {"id": "api", "icon": "Amazon API Gateway", "label": "Amazon API Gateway", "parent": "region", "x": 290, "y": 250},
              {"id": "fn", "icon": "AWS Lambda", "label": "AWS Lambda", "parent": "region", "x": 520, "y": 250},
              {"id": "s3", "icon": "Amazon S3", "label": "Amazon S3", "parent": "region", "x": 790, "y": 200},
              {"id": "ddb", "icon": "Amazon DynamoDB", "label": "Amazon DynamoDB", "parent": "region", "x": 790, "y": 320}],
    "edges": [{"from": "user", "to": "api", "step": 1, "label": "HTTPS", "note": "Customer calls the API over HTTPS."},
              {"from": "api", "to": "fn", "step": 2, "note": "API Gateway invokes the function."},
              {"from": "fn", "to": "s3", "step": 3, "note": "The function reads and writes document objects."},
              {"from": "fn", "to": "ddb", "step": 4, "note": "The function records metadata."}]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--out", help="output path without extension")
    ap.add_argument("--export", default="", help="comma list: png,pdf,svg")
    ap.add_argument("--scale", type=float, default=2)
    ap.add_argument("--no-lint", action="store_true")
    ap.add_argument("--example", action="store_true")
    ap.add_argument("--icons", help="show how a name resolves")
    a = ap.parse_args()
    if a.example:
        print(json.dumps(EXAMPLE, indent=1)); return
    icons = Icons()
    if a.icons:
        try:
            e, note = icons.resolve(a.icons)
            print(note or f"{e['kind']}: {e.get('service', '')} {e['name']}  {os.path.join(ICONS, e['file'])}")
        except KeyError as ex:
            print(ex.args[0])
        return
    if not a.spec or not a.out:
        ap.error("give a spec file and --out")
    spec = json.load(open(a.spec))
    pages = spec["pages"] if "pages" in spec else [spec]
    warnings, cvs = [], []
    try:
        for i, p in enumerate(pages, 1):
            for k in ("footer", "page", "grid"):
                if k in spec and k not in p and "pages" in spec:
                    p[k] = spec[k]
            cvs.append(build_page(p, i, icons, warnings))
    except KeyError as ex:
        sys.exit(f"ERROR: {ex.args[0]}")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    path = a.out + ".drawio"
    with open(path, "w", encoding="utf8") as f:
        f.write('<mxfile host="drawio" agent="aws-architecture-skill">' + "".join(c.xml() for c in cvs) + "</mxfile>")
    print(f"wrote {path} ({len(cvs)} page(s))", flush=True)
    for w in warnings:
        print("LAYOUT:", w, flush=True)
    if a.export:
        export(path, [x.strip() for x in a.export.split(",") if x.strip()], a.scale, len(cvs))
    if not a.no_lint:
        lint = os.path.join(HERE, "drawio_lint.py")
        subprocess.run([sys.executable, "-I", lint, path, "--min-font", "12"])


main()
