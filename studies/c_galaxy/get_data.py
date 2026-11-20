"""Download the data for the Galaxy Entertainment test.

1. DICJ (Macau gaming regulator) monthly gross gaming revenue, one XML file per year.
2. Galaxy's HKEX announcement list, and the PDFs of its quarterly KPI announcements
   and interim/annual results (which carry the Q2 and Q4 figures).
3. Converts each PDF to text with pdftotext (ships with Git for Windows).

Rerunnable: files already on disk are not downloaded again.
"""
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


def fetch(url, path, force=False):
    if os.path.exists(path) and not force:
        return
    with urllib.request.urlopen(url, timeout=90) as r:
        b = r.read()
    with open(path, "wb") as f:
        f.write(b)
    time.sleep(0.5)


# 1. DICJ monthly GGR. Each year's page holds that year and the year before.
for y in range(2010, 2027):
    url = f"https://www.dicj.gov.mo/web/en/information/DadosEstat_mensal/{y}/report_en.xml"
    fetch(url, os.path.join(DATA, f"dicj_{y}.xml"), force=(y == 2026))

# 2. HKEX announcement list for stock 00027 (HKEX internal id 38).
lst = os.path.join(DATA, "hkex_list.json")
url = ("https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime"
       "&category=0&market=SEHK&stockId=38&documentType=-1&fromDate=20140101&toDate=20261120"
       "&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=3000&lang=E")
fetch(url, lst)
rows = json.loads(json.load(open(lst, encoding="utf-8"))["result"])
keep = []
for x in rows:
    t = x["TITLE"]
    if re.search(r"selected unaudited key performance|interim results for the six months|annual results for the year", t, re.I):
        keep.append(x)
with open(os.path.join(DATA, "announcements.json"), "w", encoding="utf-8") as f:
    json.dump([{"date": x["DATE_TIME"], "title": x["TITLE"], "link": x["FILE_LINK"]} for x in keep], f, indent=1)

pdftotext = shutil.which("pdftotext") or r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
for x in keep:
    link = x["FILE_LINK"]
    name = link.rsplit("/", 1)[1]
    p = os.path.join(PDF, name)
    fetch("https://www1.hkexnews.hk" + link, p)
    txt = p[:-4] + ".txt"
    if not os.path.exists(txt):
        subprocess.run([pdftotext, "-layout", "-l", "12", p, txt], check=False)
print("announcements:", len(keep))
