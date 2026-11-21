"""Download the data for the Vale test.

1. Comex Stat (Brazil's foreign-trade statistics, keyless API at api-comexstat.mdic.gov.br):
   monthly exports of heading 2601 (iron ores and concentrates) by state of origin of the
   product ("UF do produto"), customs unit of dispatch (URF, which identifies the port) and
   8-digit NCM code, in kg and US$ FOB, January 2013 to the latest month. One JSON per year.
   Also the API's "last updated" stamp.
2. SEC EDGAR (keyless): Vale S.A. (CIK 917851) filing lists, then the first 40 kB of the main
   document of every 6-K / 6-K/A filed from October 2014 on (to classify it), then the full main
   document of every 6-K that is a production report, a production-and-sales report, a
   quarterly results release or another long text about iron ore. When the main document is
   only a cover page, the filing index is read and its HTML exhibits are handled the same way.
3. IMF PortWatch daily port calls for Tubarao, Ponta da Madeira/Itaqui (see portwatch()).

Rerunnable: files already on disk are not downloaded again, except the latest Comex Stat year,
the API's update stamp and the EDGAR filing lists.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
HEAD = os.path.join(DATA, "6k_head")
FULL = os.path.join(DATA, "6k")
for d in (DATA, HEAD, FULL):
    os.makedirs(d, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
CIK = "917851"
LAST_YEAR = 2026


def get(url, data=None, headers=None, timeout=180):
    h = dict(UA)
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise
        except urllib.error.URLError:
            if attempt == 4:
                raise
        time.sleep(5 * (attempt + 1))


def save(path, b):
    with open(path, "wb") as f:
        f.write(b)


# ---------------------------------------------------------------- Comex Stat
def comex():
    save(os.path.join(DATA, "comex_updated.json"),
         get("https://api-comexstat.mdic.gov.br/general/dates/updated"))
    for y in range(2013, LAST_YEAR + 1):
        p = os.path.join(DATA, f"comex_2601_{y}.json")
        if os.path.exists(p) and y != LAST_YEAR:
            continue
        body = {"flow": "export", "monthDetail": True,
                "period": {"from": f"{y}-01", "to": f"{y}-12"},
                "filters": [{"filter": "heading", "values": ["2601"]}],
                "details": ["state", "urf", "ncm"],
                "metrics": ["metricKG", "metricFOB"]}
        b = get("https://api-comexstat.mdic.gov.br/general", data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json"})
        assert json.loads(b)["success"], b[:300]
        save(p, b)
        time.sleep(2)
    print("Comex Stat 2013-%d saved" % LAST_YEAR)


# ---------------------------------------------------------------- EDGAR
def edgar_lists():
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    save(os.path.join(DATA, "submissions.json"), json.dumps(sub).encode())
    blocks = [sub["filings"]["recent"]]
    for f in sub["filings"]["files"]:
        p = os.path.join(DATA, f["name"])
        if not os.path.exists(p):
            save(p, get("https://data.sec.gov/submissions/" + f["name"]))
        blocks.append(json.load(open(p)))
    rows = set()
    for b in blocks:
        for i in range(len(b["form"])):
            if b["form"][i] in ("6-K", "6-K/A") and b["filingDate"][i] >= "2014-10-01":
                rows.add((b["filingDate"][i], b["accessionNumber"][i], b["form"][i],
                          b["primaryDocument"][i]))
    rows = sorted(rows)
    with open(os.path.join(DATA, "6k_list.json"), "w") as f:
        json.dump(rows, f)
    print(len(rows), "6-K filings since Oct 2014")
    return rows


def url_of(acc, doc):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


def text_of(b):
    t = b.decode("utf-8", "ignore")
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"&#160;|&nbsp;|&#xa0;", " ", t)
    return re.sub(r"\s+", " ", t)


KEEP = re.compile(r"production and sales|production in [1-4]Q|production report|"
                  r"performance in [1-4]Q|[1-4]Q\d\d (?:production|results|performance)|"
                  r"production (?:in|for) (?:the )?(?:first|second|third|fourth)|"
                  r"iron ore (?:fines )?(?:production|sales)", re.I)
KEEP2 = re.compile(r"[1-4]Q\d\d|quarter", re.I)


def keep(t):
    """A production report, a results release, or any long 6-K that mentions iron ore and a
    quarter (the full text is later searched for figures and guidance)."""
    return bool(KEEP.search(t[:6000]) or
                (len(t) > 15000 and re.search(r"iron ore", t, re.I) and KEEP2.search(t)))


def fetch(date, acc, doc, tag, kept, form):
    """Head of one document; the full document if keep() says so. Returns the head text."""
    hp = os.path.join(HEAD, f"{date}_{acc}{tag}.htm")
    if not os.path.exists(hp):
        save(hp, get(url_of(acc, doc), headers={"Range": "bytes=0-40000"}))
        time.sleep(0.15)
    t = text_of(open(hp, "rb").read())
    if keep(t):
        kept.append((date, acc, form, doc))
        fp = os.path.join(FULL, f"{date}_{acc}{tag}.htm")
        if not os.path.exists(fp):
            save(fp, get(url_of(acc, doc)))
            time.sleep(0.15)
    return t


def edgar_docs(rows):
    """Main document of every 6-K; when the main document is only a cover page (common from
    2022), the filing index is read and each HTML exhibit is treated the same way."""
    kept = []
    for date, acc, form, doc in rows:
        if not doc.lower().endswith((".htm", ".html", ".txt")):
            continue
        t = fetch(date, acc, doc, "", kept, form)
        if len(t) >= 2500:
            continue
        ip = os.path.join(HEAD, f"{date}_{acc}_index.json")
        if not os.path.exists(ip):
            save(ip, get(f"https://www.sec.gov/Archives/edgar/data/{CIK}/"
                         f"{acc.replace('-', '')}/index.json"))
            time.sleep(0.15)
        for it in json.load(open(ip))["directory"]["item"]:
            n = it["name"]
            if n != doc and n.lower().endswith((".htm", ".html")) and "index" not in n.lower():
                fetch(date, acc, n, "__" + re.sub(r"[^\w.-]", "_", n)[:-4], kept, form)
    with open(os.path.join(DATA, "6k_kept.json"), "w") as f:
        json.dump(kept, f)
    print(len(kept), "production / results documents saved in full")


# Production-and-sales reports that EDGAR holds only as page images (no text). Their figures are
# rebuilt in build_reported.py from the next quarter's report; this optional step ("images")
# would save the first pages to data/images/, but SEC refused it (see below).
IMAGE_REPORTS = ["2022-07-20_0001292814-22-003103", "2023-04-14_0001292814-23-001557",
                 "2023-04-20_0001292814-23-001666", "2023-10-18_0001292814-23-004223",
                 "2025-01-28_0001292814-25-000174", "2025-07-23_0001292814-25-002715"]


def image_pages(n=2):
    d = os.path.join(DATA, "images")
    os.makedirs(d, exist_ok=True)
    for key in IMAGE_REPORTS:
        date, acc = key.split("_")
        items = json.load(open(os.path.join(HEAD, f"{key}_index.json")))["directory"]["item"]
        jpgs = sorted(i["name"] for i in items if i["name"].lower().endswith(".jpg"))
        for name in jpgs[:n]:
            p = os.path.join(d, f"{key}_{name}")
            if not os.path.exists(p):
                save(p, get(url_of(acc, name)))
                time.sleep(0.2)
    print("image pages saved for", len(IMAGE_REPORTS), "reports")


# ---------------------------------------------------------------- IMF PortWatch
def portwatch():
    """Daily port calls from the IMF PortWatch ArcGIS feature service (keyless)."""
    base = ("https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/"
            "Daily_Ports_Data/FeatureServer/0/query")
    for name, pid in PORTS.items():
        p = os.path.join(DATA, f"portwatch_{name}.json")
        feats, off = [], 0
        while True:
            q = urllib.parse.urlencode({"where": f"portid='{pid}'", "outFields": "date,portid,portname,portcalls_dry_bulk,export_dry_bulk,portcalls",
                                        "orderByFields": "date", "resultOffset": off,
                                        "resultRecordCount": 1000, "f": "json"})
            d = json.loads(get(base + "?" + q))
            fs = d.get("features", [])
            feats += fs
            if not fs or not d.get("exceededTransferLimit"):
                break
            off += len(fs)
            time.sleep(0.5)
        save(p, json.dumps(feats).encode())
        print("PortWatch", name, len(feats), "days")


# Port ids from the PortWatch ports database (country = Brazil): Vale's Tubarao (Espirito Santo),
# Itaqui (PortWatch's point for the Sao Luis complex, which includes Vale's Ponta da Madeira),
# and Guaiba Island (Vale's southern-system terminal). Itaguai is shared with CSN and others.
PORTS = {"tubarao": "port1328", "itaqui": "port506", "guaiba": "port422", "itaguai": "port2045"}

if __name__ == "__main__":
    steps = sys.argv[1:] or ["comex", "edgar", "portwatch"]
    if "comex" in steps:
        comex()
    if "edgar" in steps:
        edgar_docs(edgar_lists())
    if "images" in steps:
        # SEC answers 403 ("undeclared automated tool") for these images unless the User-Agent
        # carries contact details; this study does not send any, so the step only reports it
        try:
            image_pages()
        except urllib.error.HTTPError as e:
            print("image pages not downloaded:", e)
    if "portwatch" in steps and PORTS:
        portwatch()
