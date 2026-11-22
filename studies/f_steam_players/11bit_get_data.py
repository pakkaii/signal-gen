"""Downloads 11 bit studios' regulatory notices from the Warsaw Stock Exchange site (gpw.pl).

Run:  .venv/Scripts/python -I -X utf8 studies/f_steam_players/11bit_get_data.py index     (list of all notices)
      .venv/Scripts/python -I -X utf8 studies/f_steam_players/11bit_get_data.py periodic  (quarterly / half-year / annual notices)
      .venv/Scripts/python -I -X utf8 studies/f_steam_players/11bit_get_data.py notice <geru_id> [...]
      .venv/Scripts/python -I -X utf8 studies/f_steam_players/11bit_get_data.py attach <geru_id> <part of file name>

Source choice. The company's own investor site (ir.11bitstudios.com) answers a script with a bot check
(HTTP 403, robots.txt included), so it is NOT scripted. The exchange republishes every regulatory notice
the company files (the ESPI system, and EBI for the NewConnect years), with the filing time and the
attached reports. www.gpw.pl/robots.txt disallows only one unrelated folder and states no crawl delay,
so requests are made one at a time, 6 seconds apart. Files already saved are skipped.
Only one copy may run. Generic User-Agent, no personal details.
"""
import csv
import html
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data" / "11bit"
(DATA / "list").mkdir(parents=True, exist_ok=True)
(DATA / "notice").mkdir(parents=True, exist_ok=True)
(DATA / "attach").mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "research-script/1.0"}
PAUSE = 6
LIST = ("https://www.gpw.pl/ajaxindex.php?start=reportsTab&type=%s&gls_id=21417&%s"
        "&action=GPWListaSp&gls_isin=PL11BTS00015&format=html&lang=PL&offset=%d")
TARGET = {"e": "target_show_espi_page=raport_biezacy", "b": "target_show_ebi_page=spolka"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read()
    time.sleep(PAUSE)
    return body


def text_of(s):
    s = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", "", s)
    t = html.unescape(re.sub(r"<[^>]+>", "|", s))
    t = re.sub(r"[ \t\r\n\xa0]+", " ", t)
    return re.sub(r"(\| ?)+", "|", t)


def index(kind):
    # Past the last page the site repeats the final page, so the loop stops at the first page
    # that brings no notice not already seen. (The first run did not check this and asked for
    # about 115 pages too many before it was stopped; this is the corrected loop.)
    rows, seen, offset = [], set(), 0
    while True:
        f = DATA / "list" / ("%s_%04d.html" % (kind, offset))
        if not f.exists():
            f.write_bytes(get(LIST % (kind, TARGET[kind], offset)))
        s = f.read_text(encoding="utf8", errors="replace")
        items = re.findall(r'(?s)(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)(.*?)href="komunikat\?geru_id=(\d+)[^"]*"[^>]*>(.*?)</a>', s)
        fresh = [i for i in items if i[2] not in seen]
        if not fresh:
            f.unlink()
            break
        for ts, mid, gid, title in fresh:
            seen.add(gid)
            kind_no = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", mid))).strip()
            kind_no = kind_no.replace('<a target="_blank"', "").strip()
            title = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", title))).strip()
            rows.append((ts, kind, kind_no, title, gid))
        offset += 5
    with open(DATA / ("index_%s.csv" % kind), "w", newline="", encoding="utf8") as fh:
        w = csv.writer(fh)
        w.writerow(["filed", "system", "type_number", "title", "geru_id"])
        w.writerows(rows)
    print(kind, len(rows), "notices")


def notice(gid):
    f = DATA / "notice" / (gid + ".html")
    if not f.exists():
        f.write_bytes(get("https://www.gpw.pl/komunikat?geru_id=" + gid))
    return f.read_text(encoding="utf8", errors="replace")


def periodic():
    for kind in ("e", "b"):
        p = DATA / ("index_%s.csv" % kind)
        if not p.exists():
            continue
        for r in csv.DictReader(open(p, encoding="utf8")):
            if re.search(r"Kwartalny|P.?.roczny|Roczny", r["type_number"]) or r["title"].strip() == "RR":
                notice(r["geru_id"])
                print("saved", r["filed"], r["type_number"], r["geru_id"], flush=True)


def attach(gid, part):
    s = notice(gid)
    for a in sorted(set(re.findall(r'href="(attachment/[^"]+)"', s))):
        if part.lower() in a.lower():
            name = gid + "_" + re.sub(r"[^A-Za-z0-9_.-]", "_", a.split("/")[1].split(",")[0])[:120]
            out = DATA / "attach" / name
            if not out.exists():
                out.write_bytes(get("https://www.gpw.pl/" + urllib.parse.quote(html.unescape(a), safe="/,")))
            print("saved", out.name, out.stat().st_size, flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "index":
        index(sys.argv[2] if len(sys.argv) > 2 else "e")
    elif cmd == "periodic":
        periodic()
    elif cmd == "notice":
        for g in sys.argv[2:]:
            notice(g)
            print("saved", g, flush=True)
    elif cmd == "attach":
        attach(sys.argv[2], sys.argv[3])
