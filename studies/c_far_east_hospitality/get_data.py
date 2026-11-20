"""Download the data for the Far East Hospitality Trust (FEHT) test.

1. Singapore hotel statistics, monthly (Singapore Tourism Board via data.gov.sg; the same table is
   SingStat Table Builder M550081). Saved as data/hotel_stats_monthly.json.
2. (visitor arrivals not used, see below)
3. FEHT's announcement list from its investor site (feht.listedcompany.com), and the PDF attachments
   of its results and business-update announcements, converted to text with pdftotext.

Rerunnable: files already on disk are skipped (the statistics are always refreshed).
"""
import html
import json
import os
import re
import shutil
import subprocess
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
PDF = os.path.join(DATA, "pdf")
os.makedirs(PDF, exist_ok=True)
BASE = "https://feht.listedcompany.com"


def get(url):
    with urllib.request.urlopen(url, timeout=90) as r:
        b = r.read()
    time.sleep(0.4)
    return b


def fetch(url, path, force=False):
    if os.path.exists(path) and not force:
        return
    b = get(url)
    with open(path, "wb") as f:
        f.write(b)


def datastore(resource_id, out):
    url = f"https://data.gov.sg/api/action/datastore_search?resource_id={resource_id}&limit=1000"
    d = json.loads(get(url))
    with open(os.path.join(DATA, out), "w", encoding="utf-8") as f:
        json.dump(d["result"], f)
    print(out, "rows", len(d["result"]["records"]), "columns", len(d["result"]["fields"]))


# 1. hotel statistics
datastore("d_8e62605f0c1c948702b6ea0fe45242d3", "hotel_stats_monthly.json")

# 2. Visitor arrivals were not used: SingStat shows them updated on the same day as the hotel
#    table (30 Oct 2026, both to Sep 2026), so they add no lead, and the hotel table measures
#    room income directly.

# 3. FEHT announcements
items = []
for y in range(2013, 2027):
    p = os.path.join(DATA, f"newsroom_{y}.html")
    fetch(f"{BASE}/newsroom.html/cat/7773/year/{y}", p, force=(y == 2026))
    h = open(p, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r'<a href="(/news.html/id/(\d+))">\s*<p class="ir_newsDate_home clearfix">(.*?)</p>\s*'
                         r'<p class="ir_newsTitle_home clearfix">(.*?)</p>', h, re.S):
        date = re.sub(r"<[^>]+>|&nbsp;", " ", m.group(3))
        date = " ".join(date.replace("'", "").split())
        items.append({"id": m.group(2), "date": date, "title": html.unescape(m.group(4)).strip()})
print("announcements listed:", len(items))

keep_re = re.compile(r"business update|financial statements|results|half year|full year|quarter", re.I)
skip_re = re.compile(r"notification for release|notice of|interest|record date|distribution|meeting|briefing", re.I)
keep = [x for x in items if keep_re.search(x["title"]) and not skip_re.search(x["title"])]
pdftotext = shutil.which("pdftotext") or r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
for x in keep:
    p = os.path.join(DATA, f"news_{x['id']}.html")
    fetch(f"{BASE}/news.html/id/{x['id']}", p)
    h = open(p, encoding="utf-8", errors="replace").read()
    x["pdfs"] = []
    for m in re.finditer(r'href="(/newsroom/[^"]+\.pdf)"[^>]*>\s*([^<]*)<', h):
        link, label = m.group(1), m.group(2).strip()
        name = link.rsplit("/", 1)[1].replace(" ", "_")
        fp = os.path.join(PDF, name)
        try:
            fetch(BASE + urllib.request.quote(link), fp)
        except Exception as e:
            print("failed", link, e)
            continue
        txt = fp[:-4] + ".txt"
        if not os.path.exists(txt):
            subprocess.run([pdftotext, "-layout", "-l", "40", fp, txt], check=False)
        x["pdfs"].append({"link": BASE + link, "label": label, "file": name})
with open(os.path.join(DATA, "announcements.json"), "w", encoding="utf-8") as f:
    json.dump(keep, f, indent=1)
print("results announcements kept:", len(keep))

