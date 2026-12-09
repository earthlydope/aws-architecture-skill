#!/usr/bin/env python3
"""Look up a service or feature in AWS's own announcements and report status wording with dates.

  python3 aws_lookup.py "S3 Vectors"                       # What's New posts, newest first, with status sentences
  python3 aws_lookup.py "Aurora DSQL" --since 2026-01-01 --limit 10
  python3 aws_lookup.py "AgentCore" --region "Europe (London)"     # posts that name that Region
  python3 aws_lookup.py --url https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors.html   # inspect a docs page

What it reads: the 'What's New' directory behind https://aws.amazon.com/new/ (the same feed AWS publishes), then the AWS
lifecycle tables (maintenance, sunset, shutdown) through aws_lifecycle.py. For each post it prints the date, title, link and the
sentences that say 'generally available', 'preview', 'now available in', 'formerly', 'renamed', 'end of support' or similar.
It does not decide the status for you: read the sentences, open the post or documentation page if unsure, and record status, URL
and today's date in the service register. No post found = Unknown, not GA. Status is per feature and per Region."""
import argparse, datetime, html, json, os, re, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (architecture status lookup)"}
PAT = re.compile(r"[^.]{0,200}\b(generally available|general availability|\bGA\b|preview|gated preview|formerly|renamed|is now (called|known)|"
                 r"now called|end of support|no longer|maintenance|sunset|deprecat\w*|now available in|expands? to|additional AWS Regions?)\b[^.]{0,220}\.", re.I)


def get(url, timeout=60):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read().decode("utf8", "ignore")


def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def whats_new(query, size=100):
    p = {"item.directoryId": "whats-new-v2", "sort_by": "item.additionalFields.postDateTime", "sort_order": "desc",
         "size": size, "item.locale": "en_US", "q": query}
    d = json.loads(get("https://aws.amazon.com/api/dirs/items/search?" + urllib.parse.urlencode(p), 90))
    out = []
    for it in d.get("items", []):
        i = it["item"]; f = i["additionalFields"]
        out.append({"date": (f.get("postDateTime") or i["dateCreated"])[:10], "title": strip(f.get("headline") or i["name"]),
                    "url": "https://aws.amazon.com" + f.get("headlineUrl", ""), "body": strip(f.get("postBody", ""))})
    return out


def inspect(url, maxhits):
    s = get(url)
    title = re.search(r"<title>([^<]+)", s)
    main = re.search(r"<main.*?</main>", s, re.S)
    body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", main.group(0) if main else s, flags=re.S)
    body = strip(body)
    hits, seen = [], set()
    for m in PAT.finditer(body):
        t = m.group(0).strip()
        if t.lower()[:100] not in seen:
            seen.add(t.lower()[:100]); hits.append(t)
        if len(hits) >= maxhits:
            break
    upd = re.search(r"(Last updated|Document history)[^<]{0,80}", s)
    return {"url": url, "title": strip(title.group(1)) if title else "", "last_updated_text": upd.group(0) if upd else "", "status_sentences": hits}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", nargs="?")
    ap.add_argument("--url", action="append", help="inspect this documentation page (repeatable)")
    ap.add_argument("--since", help="only posts on or after YYYY-MM-DD")
    ap.add_argument("--limit", type=int, default=12)
    ap.add_argument("--hits", type=int, default=3, help="status sentences per post")
    ap.add_argument("--region", help="keep posts whose text names this Region, e.g. 'Europe (London)'")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.query and not a.url:
        ap.error("give a query or --url")
    out = {"checked_on": datetime.date.today().isoformat(), "query": a.query, "posts": [], "pages": []}
    if a.query:
        words = [w for w in re.findall(r"[a-z0-9]+", a.query.lower()) if w not in ("amazon", "aws")] or re.findall(r"[a-z0-9]+", a.query.lower())
        try:
            posts = whats_new(a.query)
        except Exception as e:
            sys.exit(f"What's New search failed: {e}")
        for p in posts:
            hay = (p["title"] + " " + p["body"]).lower()
            if not all(w in hay for w in words):
                continue
            if a.since and p["date"] < a.since:
                continue
            if a.region and a.region.lower() not in hay:
                continue
            p["status_sentences"] = [m.group(0).strip()[:380] for m in PAT.finditer(p["body"])][: a.hits]
            del p["body"]
            out["posts"].append(p)
        out["posts"] = out["posts"][: a.limit]
    for u in a.url or []:
        try:
            out["pages"].append(inspect(u, a.hits * 2))
        except Exception as e:
            out["pages"].append({"url": u, "error": str(e)})
    if a.json:
        print(json.dumps(out, indent=1)); return
    if a.query:
        print(f"AWS What's New for '{a.query}' ({out['checked_on']}), newest first:")
        for p in out["posts"]:
            print(f"\n- {p['date']} | {p['title']}\n  {p['url']}")
            for s in p["status_sentences"]:
                print("  >", s)
        if not out["posts"]:
            print("  (no matching post: status Unknown. Try other words, drop --since/--region, or read the service's documentation page.)")
        lc = os.path.join(HERE, "aws_lifecycle.py")
        print("\nLifecycle tables (maintenance / sunset / shutdown):", flush=True)
        import subprocess
        subprocess.run([sys.executable, "-I", lc, "status", a.query])
    for p in out["pages"]:
        print(f"\n== {p.get('title','')}\n   {p['url']}\n   {p.get('last_updated_text','')}")
        if p.get("error"):
            print("   error:", p["error"])
        for t in p.get("status_sentences", []):
            print("   >", t[:400])
        if not p.get("error") and not p.get("status_sentences"):
            print("   (no preview / GA / lifecycle wording found on this page: not proof of GA; check What's New and the Region table)")
    print("\nRecord: status, source URL, post or page date and today's date in the service register.")


main()
