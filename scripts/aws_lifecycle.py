#!/usr/bin/env python3
"""Is an AWS service still open to new customers? Read AWS's own lifecycle tables.

  python3 aws_lifecycle.py refresh                 # download the three AWS General Reference tables -> references/lifecycle.json
  python3 aws_lifecycle.py status "App Runner"     # lifecycle stage of every service whose name contains the words
  python3 aws_lifecycle.py list [--stage sunset]   # print a whole stage
  python3 aws_lifecycle.py check <file...>         # scan diagrams or text for services that are in maintenance, sunset or shutdown

Stages (AWS wording, https://aws.amazon.com/blogs/aws/introducing-the-aws-product-lifecycle-page-and-aws-service-availability-updates/):
  maintenance  closed to new customers; existing customers keep it; no new features
  sunset       an end-of-support date is announced (typically 12 months)
  shutdown     end of support reached; the service or feature is gone
Sources (AWS General Reference, markdown versions):
  https://docs.aws.amazon.com/general/latest/gr/maintenance_services.md
  https://docs.aws.amazon.com/general/latest/gr/sunset_services.md
  https://docs.aws.amazon.com/general/latest/gr/full_shutdown_services.md
Why: the AWS icon package still contains icons for services that are closed, sunset or shut down, so 'an icon exists' says
nothing about availability. AWS publishes lifecycle changes quarterly ('AWS Service Availability Updates'). Re-run 'refresh' before
each piece of work; the snapshot is dated."""
import argparse, datetime, json, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "references", "lifecycle.json"))
UA = {"User-Agent": "Mozilla/5.0 (architecture lifecycle check)"}
BASE = "https://docs.aws.amazon.com/general/latest/gr/"
PAGES = {"maintenance": "maintenance_services.md", "sunset": "sunset_services.md", "shutdown": "full_shutdown_services.md"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode("utf8", "ignore")


def parse_table(md):
    rows = []
    header = None
    for line in md.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if set("".join(cells)) <= set("- :"):
            continue
        if header is None:
            header = [c.lower() for c in cells]
            continue
        rows.append(dict(zip(header, cells)))
    return rows


def strip_md(s):
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def first_link(s):
    m = re.search(r"\]\((https?://[^)]+)\)", s or "")
    return m.group(1) if m else ""


def cmd_refresh(a):
    data = {"fetched_on": datetime.date.today().isoformat(), "sources": {}, "services": []}
    for stage, page in PAGES.items():
        md = get(BASE + page)
        data["sources"][stage] = BASE + page.replace(".md", ".html")
        for r in parse_table(md):
            name = strip_md(r.get("service", ""))
            if not name:
                continue
            ann = r.get("announcement date", "")
            eos = r.get("end of support date", "")
            data["services"].append({
                "service": name, "stage": stage,
                "announced": strip_md(ann), "end_of_support": strip_md(eos),
                "alternative": strip_md(r.get("recommended alternative", "")),
                "link": first_link(r.get("resources", "")) or first_link(r.get("recommended alternative", ""))})
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    c = {s: sum(1 for x in data["services"] if x["stage"] == s) for s in PAGES}
    print(f"{OUT}: {len(data['services'])} entries {c} (fetched {data['fetched_on']})")


def load():
    if not os.path.exists(OUT):
        sys.exit("No lifecycle snapshot. Run: python3 aws_lifecycle.py refresh")
    with open(OUT) as f:
        return json.load(f)


def fmt(x):
    d = x["end_of_support"] or x["announced"]
    when = f"end of support {x['end_of_support']}" if x["end_of_support"] else f"announced {x['announced']}"
    alt = f" | alternative: {x['alternative'][:140]}" if x.get("alternative") else ""
    return f"{x['stage'].upper():11} {x['service']} | {when}{alt}"


def words(s):
    return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in ("amazon", "aws", "the", "and")]


def cmd_status(a):
    d = load()
    w = words(a.name)
    hits = [x for x in d["services"] if w and all(t in re.sub(r"[^a-z0-9]", " ", x["service"].lower()) for t in w)]
    print(f"AWS lifecycle tables fetched {d['fetched_on']}.")
    for x in sorted(hits, key=lambda x: words(x["service"]) != w):
        exact = words(x["service"]) == w or re.sub(r"[^a-z0-9]", "", x["service"].lower()) == re.sub(r"[^a-z0-9]", "", a.name.lower())
        print(fmt(x) + ("" if exact else "   (partial name match: check this is the service you mean)"))
    if not hits:
        print(f"'{a.name}' is on none of the three lists (maintenance, sunset, shutdown): no lifecycle change announced as of {d['fetched_on']}.\n"
              "That is not proof of availability in every Region: check the service's Region table as well.")


def cmd_list(a):
    d = load()
    for x in d["services"]:
        if not a.stage or x["stage"] == a.stage:
            print(fmt(x))


def cmd_check(a):
    sys.path.insert(0, HERE)
    from _common import read_text
    d = load()
    text = "\n".join(read_text(f) for f in a.files)
    found = 0
    for x in d["services"]:
        base = re.split(r"\s+[–-]\s+", x["service"])[0]
        if len(base) < 6:
            continue
        if re.search(r"(?<![A-Za-z0-9])" + re.escape(base) + r"(?![A-Za-z0-9])", text, re.I):
            print(fmt(x)); found += 1
    print(f"\n{found} lifecycle hit(s) against the snapshot of {d['fetched_on']}." + (" Replace or justify each one." if found else ""))


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = ap.add_subparsers(dest="cmd", required=True)
p = sub.add_parser("refresh"); p.set_defaults(fn=cmd_refresh)
p = sub.add_parser("status"); p.add_argument("name"); p.set_defaults(fn=cmd_status)
p = sub.add_parser("list"); p.add_argument("--stage", choices=list(PAGES)); p.set_defaults(fn=cmd_list)
p = sub.add_parser("check"); p.add_argument("files", nargs="+"); p.set_defaults(fn=cmd_check)
a = ap.parse_args(); a.fn(a)
