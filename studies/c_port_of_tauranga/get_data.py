"""Download everything the Port of Tauranga test needs.

Steps (run all, or name some):  .venv/Scripts/python -I studies/c_port_of_tauranga/get_data.py [pot] [portwatch] [statsnz] [releases]

pot       Port of Tauranga's own news posts (media releases) from its WordPress REST API
          (www.port-tauranga.co.nz/wp-json/wp/v2/posts). robots.txt allows it; the site's
          disclaimer has no clause on scripts or copying.
portwatch IMF PortWatch daily port calls and estimated import/export tonnes for Tauranga
          (port1278), keyless ArcGIS feature service. Attribute: PortWatch.
statsnz   Stats NZ overseas merchandise trade "HS10 by country by port" yearly zips (monthly rows,
          value and gross weight by NZ port), 2015 to 2026. Licence: CC BY 4.0 (Stats NZ).
releases  Stats NZ "Overseas merchandise trade: <month>" information-release pages, to record
          when each month was first published (crawl delay 10 s, as robots.txt asks).
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/0.1 (python urllib)"}


def get(url, timeout=300):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def save(path, b):
    with open(path, "wb") as fh:
        fh.write(b)


# ---------------------------------------------------------------- company posts
def pot():
    base = "https://www.port-tauranga.co.nz/wp-json/wp/v2/posts"
    out, page = [], 1
    while True:
        q = urllib.parse.urlencode({"per_page": 100, "page": page,
                                    "_fields": "id,date,link,title,content"})
        try:
            d = json.loads(get(base + "?" + q))
        except urllib.error.HTTPError as e:
            if e.code == 400:  # past the last page
                break
            raise
        if not d:
            break
        out += d
        page += 1
        time.sleep(2)
    save(os.path.join(DATA, "pot_posts.json"), json.dumps(out).encode())
    print("POT posts:", len(out), out[-1]["date"], "..", out[0]["date"])


# ---------------------------------------------------------------- IMF PortWatch
def portwatch():
    base = ("https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/"
            "Daily_Ports_Data/FeatureServer/0/query")
    feats, off = [], 0
    while True:
        q = urllib.parse.urlencode({"where": "portid='port1278'", "outFields": "*",
                                    "orderByFields": "date ASC", "resultOffset": off,
                                    "resultRecordCount": 1000, "returnGeometry": "false",
                                    "f": "json"})
        d = json.loads(get(base + "?" + q))
        fs = d.get("features", [])
        feats += [f["attributes"] for f in fs]
        if not fs or (len(fs) < 1000 and not d.get("exceededTransferLimit")):
            break
        off += len(fs)
        time.sleep(1)
    for r in feats:
        if isinstance(r.get("date"), (int, float)):
            r["date"] = time.strftime("%Y-%m-%d", time.gmtime(r["date"] / 1000))
    save(os.path.join(DATA, "portwatch_tauranga.json"), json.dumps(feats).encode())
    print("PortWatch Tauranga:", len(feats), "days", feats[0]["date"], "..", feats[-1]["date"])


# ---------------------------------------------------------------- Stats NZ by port
def statsnz():
    d = os.path.join(DATA, "statsnz")
    os.makedirs(d, exist_ok=True)
    for y in range(2015, 2027):
        p = os.path.join(d, f"{y}_HS10_by_Country_by_Port.zip")
        if os.path.exists(p) and y < 2026:
            continue
        url = f"https://www3.stats.govt.nz/HS10_by_country/{y}_HS10_by_Country_by_Port.zip"
        save(p, get(url, timeout=900))
        print("Stats NZ", y, os.path.getsize(p))
        time.sleep(10)


MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august",
          "september", "october", "november", "december"]


def releases():
    """Publication dates of the monthly overseas merchandise trade release (period-end months
    that matter for the lead: March, June, September, December), 2015 to 2026."""
    d = os.path.join(DATA, "statsnz_releases")
    os.makedirs(d, exist_ok=True)
    wanted = [(y, m) for y in range(2015, 2027) for m in (3, 6, 9, 12)] + [(2026, 10)]
    for y, m in wanted:
        slug = f"overseas-merchandise-trade-{MONTHS[m - 1]}-{y}"
        p = os.path.join(d, slug + ".html")
        if os.path.exists(p):
            continue
        try:
            save(p, get(f"https://www.stats.govt.nz/information-releases/{slug}/", 120))
            print("release page", slug, flush=True)
        except urllib.error.HTTPError as e:
            print("release page", slug, "HTTP", e.code, flush=True)
        time.sleep(10)


REPORTS = """
wp-content/uploads/dlm_uploads/2019/03/2015-Annual-Report-Full-Report.pdf
wp-content/uploads/dlm_uploads/2019/03/2016-Annual-Report.pdf
wp-content/uploads/dlm_uploads/2019/03/2016-Interim-Report.pdf
wp-content/uploads/dlm_uploads/2019/03/2017-Annual-Report.pdf
wp-content/uploads/dlm_uploads/2019/03/2017-Interim-Report.pdf
wp-content/uploads/dlm_uploads/2019/03/Annual-Report-2018-Editorial-Only-1.pdf
wp-content/uploads/POTL-Interim-Report-30-Dec-2018.pdf
wp-content/uploads/2019/08/Presentation-Analysts-Aug19.pdf
wp-content/uploads/2019/09/Annual-Report-Editorial-2019.pdf
wp-content/uploads/POTL-Integrated-Annual-Report-2020-editorial-only-1.pdf
wp-content/uploads/2020-Annual-Meeting-Presentation.pdf
wp-content/uploads/Analysts-Presentation-February-2021.pdf
wp-content/uploads/POT26113-Interim-Report-2021-FA2-4.pdf
wp-content/uploads/Analysts-Presentation-August-2021.pdf
wp-content/uploads/2021-Integrated-AR-Editorial-4-1.pdf
wp-content/uploads/2021-Annual-Meeting-Presentation.pdf
wp-content/uploads/Analysts-presentation-February-2022.pdf
wp-content/uploads/Analysts-Presentation-August-2022.pdf
wp-content/uploads/POTJ200323-Integrated-Report-2022_-WEB-FA2.pdf
wp-content/uploads/Annual-Meeting-2022-presentation.pdf
wp-content/uploads/Analysts-Presentation-February-2023.pdf
wp-content/uploads/POT-Interim-Report-Market-Update-Feb-2023.pdf
wp-content/uploads/Analysts-Presentation-August-2023.pdf
wp-content/uploads/POT-Integrated-Annual-Report-2023-ID-9233.pdf
wp-content/uploads/Annual-Meeting-presentation-PDF-ID-9510-ID-9511.pdf
wp-content/uploads/Analysts-Presentation-February-2024.pdf
wp-content/uploads/Analysts-Presentation-August-2024.pdf
wp-content/uploads/Annual-Meeting-presentation.pdf
wp-content/uploads/Analysts-Presentation-February-2025.pdf
wp-content/uploads/POT-Interim-Report-Market-Update-February-2025-ID-12652.pdf
wp-content/uploads/Analysts-Presentation-August-2025.pdf
wp-content/uploads/POT-Integrated-Annual-Report-2025.pdf
wp-content/uploads/Annual-Meeting-presentation-2025.pdf
wp-content/uploads/POTJ201484-Interim-Report-2026-FA.pdf
wp-content/uploads/Analyst-Presentation-February-2026.pdf
wp-content/uploads/POT-2026-Integrated-Annual-Report-ID-15046.pdf
wp-content/uploads/Port-of-Tauranga-Analyst-Presentation-August-2026.pdf
""".split()


def reports():
    """Company reports and presentations (PDF) from its own site, for exact volumes."""
    d = os.path.join(DATA, "pot_reports")
    os.makedirs(d, exist_ok=True)
    for path in REPORTS:
        p = os.path.join(d, os.path.basename(path))
        if os.path.exists(p):
            continue
        try:
            save(p, get("https://www.port-tauranga.co.nz/" + path, 600))
            print("report", os.path.basename(path), os.path.getsize(p))
        except urllib.error.HTTPError as e:
            print("report", path, "HTTP", e.code)
        time.sleep(2)


if __name__ == "__main__":
    steps = sys.argv[1:] or ["pot", "portwatch", "statsnz", "releases"]
    for s in steps:
        globals()[s]()
