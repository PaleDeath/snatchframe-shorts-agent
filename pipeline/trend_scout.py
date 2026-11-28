# Trend Scout: what GTA 6 Shorts are winning THIS WEEK + what people type into YouTube search,
# ranked, so topic picks follow real demand. Writes research/TOPICS.md.
# Run with our tools venv (playwright installed there, drives system Chrome):
#   tools/.venv/Scripts/python pipeline/trend_scout.py   (Mac/Linux: tools/.venv/bin/python)
import json, re, sys, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
QUERIES = ["gta 6", "gta 6 secrets", "gta 6 details", "gta 6 kai cenat", "gta 6 ishowspeed", "gta 6 funny"]
WEEK_SHORTS = "EgQIAxAJ"  # search filter: uploaded this week + type Shorts
def views(s):
    m = re.match(r"([\d.]+)\s*([km]?)", s.lower().replace(",", ""))
    return int(float(m[1]) * {"k": 1e3, "m": 1e6, "": 1}[m[2]]) if m else 0


def scrape_shorts():
    seen = {}
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")  # system Chrome: no browser download
        pg = b.new_page(locale="en-US")
        for q in QUERIES:
            pg.goto(f"https://www.youtube.com/results?search_query={urllib.parse.quote(q)}&sp={WEEK_SHORTS}&hl=en")
            pg.wait_for_timeout(3000)
            for _ in range(4):
                pg.mouse.wheel(0, 5000)
                pg.wait_for_timeout(1200)
            for it in pg.locator("ytm-shorts-lockup-view-model").all():
                lines = [l.strip() for l in it.inner_text().split("\n") if l.strip() and l.strip() != "New"]
                link = it.locator("a").first.get_attribute("href") or ""
                if len(lines) >= 2 and "views" in lines[-1]:
                    seen[link] = {"title": lines[-2], "views": views(lines[-1]), "url": "https://youtube.com" + link, "q": q}
        b.close()
    return sorted(seen.values(), key=lambda x: -x["views"])


def suggestions():
    out = []
    for q in ["gta 6 ", "gta 6 how to ", "gta 6 secret ", "gta 6 kai cenat ", "gta 6 speed "]:
        u = "https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&q=" + urllib.parse.quote(q)
        out += json.loads(urllib.request.urlopen(u, timeout=15).read().decode("utf-8", "replace"))[1]
    return list(dict.fromkeys(out))


def main():
    shorts, sugg = scrape_shorts(), suggestions()
    assert shorts, "no Shorts scraped: YouTube layout changed? check selector ytm-shorts-lockup-view-model"
    md = [f"# Topics: {datetime.now():%Y-%m-%d %H:%M}", "", "## Top GTA 6 Shorts this week (by views)", ""]
    md += [f"- {s['views']:>10,}  {s['title']}  ({s['url']})" for s in shorts[:40]]
    md += ["", "## What people search (YouTube autocomplete)", "", ", ".join(sugg), "",
           "Next: pick topics that match a moment we have, then grep the transcripts (Grep on transcript.txt) for it."]
    out = ROOT / "research/TOPICS.md"; out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(md), encoding="utf-8")
    print(f"{len(shorts)} shorts, {len(sugg)} suggestions\nWROTE {out}")


if __name__ == "__main__":
    main()
