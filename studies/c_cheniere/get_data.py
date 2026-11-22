"""Downloads for the Cheniere deep test (studies/c_cheniere). One downloader at a time: run this once.

  .venv/Scripts/python -I studies/c_cheniere/get_data.py [doe] [doepdf] [eia] [sec] [portwatch] [weekly]

doe        US Department of Energy, "Natural Gas Imports and Exports Monthly" and the older "LNG Monthly"
           (energy.gov, keyless, US government work). Saves the yearly listing pages, the newest
           "U.S. LNG Exports and Re-Exports Details" workbook (every LNG cargo since January 2016 with its
           departure date, tanker, terminal and volume) and writes doe_publication_dates.csv from the dates
           the site prints beside each monthly file.
doepdf     The monthly report PDFs for 2023 on, only to read the creation date stored inside each
           (the site re-uploaded many of them in June 2026, so the printed date is not the first one).
eia        EIA keyless workbook "U.S. Liquefied Natural Gas Exports by Point of Exit" (monthly, million cubic feet).
sec        Cheniere Energy (CIK 3570) earnings releases: every .htm document of each 8-K with item 2.02, from SEC EDGAR.
portwatch  IMF PortWatch daily tanker calls and tanker export tonnes for the ports Sabine Pass, Corpus Christi and
           Port Aransas (keyless ArcGIS service; attribute "IMF PortWatch").
weekly     The current EIA Natural Gas Weekly Update page (today's copy only; EIA's robots file bars its archive).

Not fetched: MarineCadastre ship-tracking files (very large; see deep_results.md), AISStream (needs a key),
EIA's open-data API (needs a registered key).
"""
import csv
import html
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "study-script/1.0 (python urllib)"}      # no personal details
DOE = "https://www.energy.gov"
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"


def get(url, timeout=180, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404) or k == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if k == tries - 1:
                raise
        time.sleep(5 * (k + 1))


# ---------------------------------------------------------------- DOE
def doe_pages():
    y1 = time.gmtime().tm_year
    return ([f"natural-gas-imports-and-exports-monthly-{y}" for y in range(2023, y1 + 1)]
            + [f"lng-monthly-{y}" for y in (2021, 2022, 2023)] + [f"lng-annual-report-{y}" for y in range(2016, 2021)])


def doe_links(page_html):
    """[(file path on energy.gov, date printed beside it)] from one listing page."""
    t = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", "", page_html, flags=re.S)
    i, j = t.find("<main"), t.find("Follow Us")
    t = html.unescape(re.sub(r"<a [^>]*href=\"([^\"]+)\"[^>]*>", r" [\1] ", t[i:j]))
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))
    out = {}
    for m in re.finditer(r"\[(/sites/default/files/[^\]]+)\][^\[]*?((?:%s) \d{1,2}, \d{4})" % MONTHS, t):
        out[m.group(1)] = m.group(2)
    return list(out.items())


def doe():
    d = DATA / "doe_pages"
    d.mkdir(exist_ok=True)
    rows, newest = [], None
    this = f"natural-gas-imports-and-exports-monthly-{time.gmtime().tm_year}"
    for pg in doe_pages():
        p = d / (pg + ".html")
        if not p.exists() or pg == this:
            try:
                p.write_bytes(get(f"{DOE}/hgeo/articles/{pg}"))
            except urllib.error.HTTPError as e:
                print("DOE page", pg, "HTTP", e.code)
                continue
            time.sleep(1)
        for path, printed in doe_links(p.read_text(encoding="utf-8", errors="replace")):
            name = urllib.parse.unquote(path.rsplit("/", 1)[1])
            folder = re.search(r"/files/(\d{4})[-/](\d{2})/", path)
            m = re.search(r"(?:LNG Monthly|Imports and Exports Monthly) (%s) (\d{4})" % MONTHS, name)
            m2 = re.search(r"- ?(\w{3}) (\d{4})\)", name)
            if m:
                dm = time.strftime("%Y-%m", time.strptime(m.group(1) + " " + m.group(2), "%B %Y"))
            elif m2:
                dm = time.strftime("%Y-%m", time.strptime(m2.group(1) + " " + m2.group(2), "%b %Y"))
            else:
                dm = ""
            rows.append({"data_month": dm, "file": name, "printed_date": time.strftime("%Y-%m-%d", time.strptime(printed, "%B %d, %Y")),
                         "upload_folder": f"{folder.group(1)}-{folder.group(2)}" if folder else "", "page": f"{DOE}/hgeo/articles/{pg}",
                         "url": DOE + path})
            if pg == this and "LNG Exports and Re-Exports Details" in name:
                newest = DOE + path
    with open(HERE / "doe_publication_dates.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["data_month"], r["file"])))
    print("DOE: files listed", len(rows))
    if newest:
        (DATA / "doe_lng_details_latest.xlsx").write_bytes(get(newest))
        (DATA / "doe_lng_details_latest.url.txt").write_text(newest + "\nfetched " + time.strftime("%Y-%m-%d"))
        print("DOE cargo workbook:", urllib.parse.unquote(newest))
    # one old-style monthly workbook, to check that the month in its title is the newest month of data inside it
    old = [r for r in rows if r["file"].startswith("LNG Monthly August 2023") and r["file"].endswith(".xlsx")]
    if old and not (DATA / "doe_lng_monthly_2023-08.xlsx").exists():
        time.sleep(1)
        (DATA / "doe_lng_monthly_2023-08.xlsx").write_bytes(get(old[0]["url"]))


def doepdf():
    """Creation date inside each monthly PDF (2023 on) -> doe_pdf_dates.csv."""
    d = DATA / "doe_pdf"
    d.mkdir(exist_ok=True)
    with open(HERE / "doe_publication_dates.csv", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["file"].endswith(".pdf") and r["data_month"] >= "2021-01"]
    out = []
    for r in rows:
        p = d / (r["data_month"] + "_" + re.sub(r"[^A-Za-z0-9.]+", "_", r["file"]))
        if not p.exists():
            try:
                p.write_bytes(get(r["url"]))
            except urllib.error.HTTPError as e:
                print("PDF", r["file"], "HTTP", e.code)
                continue
            time.sleep(1.5)
        b = p.read_bytes()
        c = re.search(rb"/CreationDate\s*\(D:(\d{8})", b)
        m = re.search(rb"/ModDate\s*\(D:(\d{8})", b)
        x = re.search(rb"<xmp:CreateDate>(\d{4}-\d{2}-\d{2})", b)
        fmt = lambda v: f"{v[:4]}-{v[4:6]}-{v[6:8]}" if v else ""
        out.append({"data_month": r["data_month"], "file": r["file"], "printed_date": r["printed_date"],
                    "pdf_created": fmt(c.group(1).decode()) if c else (x.group(1).decode() if x else ""),
                    "pdf_modified": fmt(m.group(1).decode()) if m else ""})
        print(out[-1], flush=True)
    with open(HERE / "doe_pdf_dates.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)


# ---------------------------------------------------------------- EIA
def eia():
    b = get("https://www.eia.gov/dnav/ng/xls/NG_MOVE_POE2_A_EPG0_ENG_MMCF_M.xls")
    (DATA / "eia_poe2_exports_lng.xls").write_bytes(b)
    print("EIA LNG exports by point of exit", len(b), "bytes")


def weekly():
    b = get("https://www.eia.gov/naturalgas/weekly/")
    (DATA / f"eia_ngwu_{time.strftime('%Y-%m-%d')}.html").write_bytes(b)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b.decode("utf-8", "replace")))
    for m in re.finditer(r"[^.]*LNG vessels[^.]*\.[^.]*\.", t):
        print("EIA weekly:", m.group(0).strip()[:700])
    m = re.search(r"for week ending ([A-Za-z]+ \d+, \d{4})[^R]*Release date: ([A-Za-z]+ \d+, \d{4})", t)
    print("EIA weekly header:", m.groups() if m else t[t.find("Release"):][:200])


# ---------------------------------------------------------------- SEC EDGAR
CIK = "3570"


def sec():
    d = DATA / "sec"
    d.mkdir(exist_ok=True)
    subs = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    blocks = [subs["filings"]["recent"]]
    for f in subs["filings"].get("files", []):
        time.sleep(0.3)
        blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
    rows = sorted({(b["filingDate"][i], b["accessionNumber"][i]) for b in blocks for i, form in enumerate(b["form"])
                   if form == "8-K" and "2.02" in b["items"][i] and b["filingDate"][i] >= "2016-04-01"})
    index = []
    for fdate, acc in rows:
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/"
        done = d / f"_complete_{fdate}.txt"
        if done.exists():
            docs = [x.name[len(fdate) + 1:] for x in sorted(d.glob(f"{fdate}_*"))]
        else:
            time.sleep(0.3)
            idx = json.loads(get(base + "index.json"))
            docs = [x["name"] for x in idx["directory"]["item"]
                    if x["name"].lower().endswith((".htm", ".html")) and "index" not in x["name"].lower()]
            for doc in docs:
                time.sleep(0.3)
                (d / f"{fdate}_{doc}").write_bytes(get(base + doc))
            done.write_text(acc)
            print("SEC", fdate, len(docs), "documents", flush=True)
        for doc in docs:
            index.append({"filing_date": fdate, "accession": acc, "doc": doc, "url": base + doc, "file": f"{fdate}_{doc}"})
    (DATA / "sec_index.json").write_text(json.dumps(index, indent=1))
    print("SEC: filings", len(rows), "documents", len(index))


# ---------------------------------------------------------------- IMF PortWatch
PW = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/"
PORTS = {"port2388": "Sabine Pass", "port264": "Corpus Christi", "port932": "Port Aransas"}


def portwatch():
    out = DATA / "portwatch"
    out.mkdir(exist_ok=True)
    fields = "date,portid,portname,portcalls_tanker,import_tanker,export_tanker,portcalls"
    for pid in PORTS:
        feats, off = [], 0
        while True:
            q = urllib.parse.urlencode({"where": f"portid='{pid}'", "outFields": fields, "orderByFields": "date ASC",
                                        "resultOffset": off, "resultRecordCount": 1000, "returnGeometry": "false", "f": "json"})
            dd = json.loads(get(PW + "Daily_Ports_Data/FeatureServer/0/query?" + q))
            fs = dd.get("features", [])
            feats += [f["attributes"] for f in fs]
            if not fs or (len(fs) < 1000 and not dd.get("exceededTransferLimit")):
                break
            off += len(fs)
            time.sleep(1)
        for r in feats:
            if isinstance(r.get("date"), (int, float)):
                r["date"] = time.strftime("%Y-%m-%d", time.gmtime(r["date"] / 1000))
        (out / f"{pid}.json").write_text(json.dumps(feats))
        print("PortWatch", pid, PORTS[pid], len(feats), "days", feats[0]["date"] if feats else "", "..",
              feats[-1]["date"] if feats else "", "fetched", time.strftime("%Y-%m-%d"), flush=True)


STEPS = {"doe": doe, "doepdf": doepdf, "eia": eia, "sec": sec, "portwatch": portwatch, "weekly": weekly}

if __name__ == "__main__":
    for name in (sys.argv[1:] or list(STEPS)):
        STEPS[name]()
