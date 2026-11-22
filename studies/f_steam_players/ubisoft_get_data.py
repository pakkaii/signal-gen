"""Downloads Ubisoft's own investor documents (studies/f_steam_players, Ubisoft part).

Run:  .venv/Scripts/python -I studies/f_steam_players/ubisoft_get_data.py index
      .venv/Scripts/python -I studies/f_steam_players/ubisoft_get_data.py pdfs

index   Fetches Ubisoft's investor page once (https://www.ubisoft.com/en-us/company/about-us/investors;
        robots.txt of www.ubisoft.com does not disallow it) and writes data/ubisoft/doc_index.csv:
        every document the page lists, with the title and the publication time the page itself records.
pdfs    Downloads the sales / earnings press releases named in the index (English versions) from
        staticctf.ubisoft.com, one at a time, 6 seconds apart. Files already saved are skipped.

Only one copy may run at a time. Generic User-Agent, no personal details.
"""
import csv
import pathlib
import re
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data" / "ubisoft"
PDFS = DATA / "pdf"
PDFS.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "research-script/1.0"}
PAGE = "https://www.ubisoft.com/en-us/company/about-us/investors"
PAUSE = 6

WANT = re.compile(r"reports (first|third|full|1st)|targets|trading|strategic update|strengthens strategic|reset|"
                  r"postponement|information relating|copies|sales records|biggest|breaching|key figures|"
                  r"IFRS 15|delivers massive|additional development time|release schedule|release date", re.I)
SKIP = re.compile(r"slideshow", re.I)


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def index():
    f = DATA / "investors.html"
    if not f.exists():
        f.write_bytes(get(PAGE))
    s = f.read_text(encoding="utf8")
    pat = re.compile(r'"firstPublishedAt":"([^"]*)"\},"title":"((?:[^"\\]|\\.)*)","publicationDate":"([^"]*)"'
                     r'.{0,400}?"category":"([^"]*)".{0,300}?"documentFile":\{"url":"([^"]*)"', re.S)
    seen, out = set(), []
    for m in pat.finditer(s):
        fp, title, pub, cat, url = m.groups()
        if url in seen:
            continue
        seen.add(url)
        out.append((pub, fp, cat, title, url))
    out.sort()
    with open(DATA / "doc_index.csv", "w", newline="", encoding="utf8") as fh:
        w = csv.writer(fh)
        w.writerow(["publication_date", "first_published", "category", "title", "url"])
        w.writerows(out)
    print(len(out), "documents indexed")


def pdfs():
    rows = list(csv.DictReader(open(DATA / "doc_index.csv", encoding="utf8")))
    todo, seen = [], set()
    for r in rows:
        if r["publication_date"] < "2013" or r["url"] in seen:
            continue
        if not (r["category"] == "Press Releases" or r["category"].startswith(("Earnings", "Key"))):
            continue
        if WANT.search(r["title"]) and not SKIP.search(r["title"]):
            seen.add(r["url"])
            todo.append(r)
    print(len(todo), "to fetch")
    for r in todo:
        name = r["publication_date"][:10] + "_" + re.sub(r"[^A-Za-z0-9_.-]", "_", r["url"].split("/")[-1])[-90:]
        f = PDFS / name
        if f.exists():
            continue
        try:
            f.write_bytes(get(r["url"]))
            print("ok", name)
        except Exception as e:           # noqa
            print("FAIL", name, e)
        time.sleep(PAUSE)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        {"index": index, "pdfs": pdfs}[a]()
