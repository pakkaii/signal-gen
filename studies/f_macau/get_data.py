"""Download the data for the pooled Macau operators test (studies/f_macau).

1. DICJ (Macau gaming regulator): monthly gross gaming revenue (one XML per year) and the
   quarterly tables by game type (VIP baccarat, mass baccarat, slots), one XML per year.
2. SEC EDGAR (keyless): earnings-release 8-Ks (item 2.02) of Wynn Resorts (CIK 1174922)
   and MGM Resorts (CIK 789570) from October 2014.
3. HKEX: SJM Holdings (00880) announcement list and its quarterly / interim / annual
   results PDFs, converted to text with pdftotext (ships with Git for Windows).
4. Wikimedia pageviews API: monthly views (people only) of each property's article,
   English and Chinese, from July 2015.
5. Hong Kong Immigration Department daily passenger traffic by control point (data.gov.hk).
6. Macau statistics service (DSEC) visitor arrivals: see dsec() for what was reachable.

Sands China, Galaxy and Melco figures were collected in the three solo tests; their
reported files are copied into this folder (solo_*.csv) by build_panel.py.

Rerunnable: files already on disk are not downloaded again, except current-year tables.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
THIS_YEAR = 2026


def get(url, ua=True):
    req = urllib.request.Request(url, headers=UA if ua else {})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


def save(path, b):
    with open(path, "wb") as f:
        f.write(b)


def fetch(url, path, force=False, pause=0.3, ua=True):
    if os.path.exists(path) and not force:
        return True
    try:
        save(path, get(url, ua))
    except Exception as e:
        print("failed", url, e)
        return False
    time.sleep(pause)
    return True


def dicj():
    for y in range(2010, THIS_YEAR + 1):
        fetch(f"https://www.dicj.gov.mo/web/en/information/DadosEstat_mensal/{y}/report_en.xml",
              os.path.join(DATA, f"dicj_{y}.xml"), force=(y == THIS_YEAR))
    for y in range(2012, THIS_YEAR + 1):
        fetch(f"https://www.dicj.gov.mo/web/en/information/DadosEstat/{y}/report_en.xml",
              os.path.join(DATA, f"dicjq_{y}.xml"), force=(y == THIS_YEAR))
    print("DICJ monthly and quarterly tables saved")


def edgar(cik, tag):
    d = os.path.join(DATA, "8k_" + tag)
    os.makedirs(d, exist_ok=True)
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"))
    blocks = [sub["filings"]["recent"]]
    for f in sub["filings"].get("files", []):
        p = os.path.join(d, f["name"])
        fetch("https://data.sec.gov/submissions/" + f["name"], p)
        blocks.append(json.load(open(p)))
    filings, seen = [], set()
    for b in blocks:
        for i in range(len(b["form"])):
            if (b["form"][i] == "8-K" and b["filingDate"][i] >= "2014-10-01"
                    and "2.02" in b.get("items", [""] * len(b["form"]))[i] and b["accessionNumber"][i] not in seen):
                seen.add(b["accessionNumber"][i])
                filings.append({"date": b["filingDate"][i], "acc": b["accessionNumber"][i],
                                "accepted": b["acceptanceDateTime"][i]})
    filings.sort(key=lambda x: x["date"])
    for fl in filings:
        acc = fl["acc"].replace("-", "")
        base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/"
        pidx = os.path.join(d, f"{fl['date']}_{acc}_index.json")
        if not fetch(base + "index.json", pidx, pause=0.15):
            continue
        idx = json.load(open(pidx))
        docs = [it["name"] for it in idx["directory"]["item"]
                if it["name"].lower().endswith((".htm", ".html", ".txt"))
                and not re.match(r"^r\d", it["name"].lower()) and "index" not in it["name"].lower()
                and not re.match(r"^\d{10}-\d{2}-\d{6}\.txt$", it["name"])]
        fl["base"], fl["docs"] = base, docs
        for n in docs:
            fetch(base + n, os.path.join(d, f"{fl['date']}_{acc}_{n}"), pause=0.15)
    json.dump(filings, open(os.path.join(d, "filings.json"), "w"), indent=1)
    print(tag, len(filings), "earnings 8-Ks", filings[0]["date"], filings[-1]["date"])


def hkex(stock_id, tag, pattern):
    d = os.path.join(DATA, "hkex_" + tag)
    os.makedirs(d, exist_ok=True)
    lst = os.path.join(d, "list.json")
    url = ("https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime"
           f"&category=0&market=SEHK&stockId={stock_id}&documentType=-1&fromDate=20140101&toDate=20261122"
           "&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=4000&lang=E")
    fetch(url, lst, force=True, ua=False)
    rows = json.loads(json.load(open(lst, encoding="utf-8"))["result"])
    keep = [x for x in rows if re.search(pattern, x["TITLE"], re.I) and x["FILE_LINK"].lower().endswith(".pdf")]
    json.dump([{"date": x["DATE_TIME"], "title": x["TITLE"], "link": x["FILE_LINK"]} for x in keep],
              open(os.path.join(d, "announcements.json"), "w", encoding="utf-8"), indent=1)
    pdftotext = shutil.which("pdftotext") or r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
    for x in keep:
        name = x["FILE_LINK"].rsplit("/", 1)[1]
        p = os.path.join(d, name)
        if fetch("https://www1.hkexnews.hk" + x["FILE_LINK"], p, pause=0.5, ua=False):
            if not os.path.exists(p[:-4] + ".txt"):
                subprocess.run([pdftotext, "-layout", "-l", "12", p, p[:-4] + ".txt"], check=False)
    print(tag, len(rows), "announcements,", len(keep), "kept")


if __name__ == "__main__":
    what = sys.argv[1:] or ["dicj", "wynn", "mgm", "sjm", "wiki", "hk", "dsec"]
    if "dicj" in what:
        dicj()
    if "wynn" in what:
        edgar("1174922", "wynn")
    if "mgm" in what:
        edgar("789570", "mgm")
    if "sjm" in what:
        hkex(21374, "sjm", r"key performance|unaudited|quarter|interim results|annual results|final results")
    if "wiki" in what or "hk" in what or "dsec" in what:
        sys.path.insert(0, HERE)
        import get_alt
        get_alt.main(what)
