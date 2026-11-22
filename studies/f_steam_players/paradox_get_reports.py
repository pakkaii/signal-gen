"""Download Paradox Interactive's own report pages (company investor site).

Source: https://www.paradoxinteractive.com/investors/financial-reports
robots.txt (read 22 Nov 2026) allows everything except two unrelated paths and states no
crawl delay, so this waits 6 seconds between requests. One process only: do not start a
second copy. Pages already saved are skipped, so the script can be rerun.

Usage:  python -I paradox_get_reports.py
Writes: data/paradox/reports_list.json, data/paradox/pages/<slug>.html
"""
import json
import os
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "paradox")
PAGES = os.path.join(OUT, "pages")
BASE = "https://www.paradoxinteractive.com"
UA = {"User-Agent": "research-script/1.0"}
WAIT = 6


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    os.makedirs(PAGES, exist_ok=True)
    lst = os.path.join(OUT, "reports_list.json")
    if not os.path.exists(lst):
        raw = get(BASE + "/api/cision/articles?type=financial-reports&pageIndex=0&pageSize=100&language=en")
        open(lst, "wb").write(raw)
        time.sleep(WAIT)
    items = json.load(open(lst, encoding="utf8"))["items"]
    for it in items:
        if it["informationType"] not in ("RPT", "KMK"):
            continue  # skip annual-report notices
        dest = os.path.join(PAGES, it["slug"] + ".html")
        if os.path.exists(dest) and os.path.getsize(dest) > 10000:
            continue
        try:
            raw = get(BASE + it["href"])
            open(dest, "wb").write(raw)
            print("ok", it["slug"], len(raw), flush=True)
        except Exception as e:  # noqa
            print("FAIL", it["slug"], e, flush=True)
        time.sleep(WAIT)


if __name__ == "__main__":
    main()
