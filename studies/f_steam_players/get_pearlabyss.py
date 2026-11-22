"""Downloads Pearl Abyss's own earnings releases (PDF) from its investor-relations pages.

Run:  .venv/Scripts/python -I studies/f_steam_players/get_pearlabyss.py [board ...]
      board = Performance (earnings releases, default), Data (IR releases), Letter (IR letters)

Source: https://www.pearlabyss.com/en-US/IR/Data/Performance (list, 10 per page) ->
        /Board/Detail?_boardNo=N (one page per release, with its date) -> /Download?_data=... (the PDF).
The site has no robots.txt (404 on 22 Nov 2026) and no terms link on the IR pages, so the default
of at least 6 seconds between requests is used. Files already in data/pearlabyss/ are not fetched again.
One process only: do not start a second copy while one is running.
"""
import csv
import html
import pathlib
import re
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "data" / "pearlabyss"
OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "research-script/1.0"}
BASE = "https://www.pearlabyss.com"
WAIT = 6
_last = [0.0]


def get(url):
    gap = time.time() - _last[0]
    if gap < WAIT:
        time.sleep(WAIT - gap)
    try:
        raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
    finally:
        _last[0] = time.time()
    return raw


def board(name):
    path = "/en-US/IR/Data" + ("" if name == "Data" else "/" + name)
    rows = []
    page = 1
    last_page = 1
    while page <= last_page:
        f = OUT / f"list_{name}_{page}.html"
        if not f.exists():
            f.write_bytes(get(f"{BASE}{path}?_pageNo={page}"))
        t = f.read_text(encoding="utf-8")
        pages = [int(x) for x in re.findall(r'data-page="(\d+)"', t)]
        last_page = max(pages + [1])
        for no, title, date in re.findall(
                r'Board/Detail\?_boardNo=(\d+)"[^>]*>([^<]*)</a>\s*</td>\s*<td class="roboto">([^<]*)</td>', t):
            rows.append((name, no, html.unescape(title).strip(), date.strip()))
        page += 1
    return rows


def detail(no):
    f = OUT / f"detail_{no}.html"
    if not f.exists():
        f.write_bytes(get(f"{BASE}/en-US/Board/Detail?_boardNo={no}"))
    t = f.read_text(encoding="utf-8")
    files = re.findall(r'<div class="file">([^<]*)</div>\s*<div class="download"><a href="([^"]+)"', t)
    got = []
    for i, (fname, href) in enumerate(files):
        ext = pathlib.Path(html.unescape(fname).strip()).suffix.lower() or ".bin"
        p = OUT / f"file_{no}_{i}{ext}"
        if not p.exists():
            p.write_bytes(get(BASE + html.unescape(href)))
        got.append((html.unescape(fname).strip(), p.name))
    return got


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    boards = sys.argv[1:] or ["Performance"]
    index = []
    for b in boards:
        for name, no, title, date in board(b):
            for fname, saved in detail(no) or [("", "")]:
                index.append([name, no, title, date, f"{BASE}/Board/Detail?_boardNo={no}", fname, saved])
                print(index[-1], flush=True)
    idx = OUT / ("index_" + "_".join(boards) + ".csv")
    with open(idx, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["board", "board_no", "title", "date", "page_url", "attachment", "saved_as"])
        w.writerows(index)


if __name__ == "__main__":
    main()
