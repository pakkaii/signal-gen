"""Download data for the ADP pays-per-control test.

1. ADP (CIK 8670): every 8-K from 2014 on, from SEC EDGAR (keyless), with all its
   htm/txt documents (earnings release EX-99.1, and slides or prepared remarks when filed).
2. BLS private nonfarm payroll employment, CES series CES0500000001 (total private, all
   employees, thousands, seasonally adjusted), from the keyless BLS public API v1, and
   FRED's keyless CSV of the same series (USPRIV). ALFRED gives the series as it stood the
   day before each ADP release (first published values only).
   Small-business version: BLS's CES does not publish employment by firm size. The BLS
   Business Employment Dynamics (BED) firm-size tables do, but quarterly with a lag of
   about seven months, long after ADP reports, so they cannot be a timely signal.
   Checked and recorded in results.md; not downloaded.
3. US Treasury Fiscal Data, Daily Treasury Statement, table "Deposits and Withdrawals of
   Operating Cash", rows for "Taxes - Withheld Individual/FICA" (keyless API).
4. ADP National Employment Report history: see results.md for the terms check. Downloaded
   only if allowed (function ner()).

Rerunnable: files already in data/ are not downloaded again, except current BLS/FRED/DTS.
"""
import datetime as dt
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
REL = os.path.join(DATA, "releases")
ALF = os.path.join(DATA, "alfred")
DTS = os.path.join(DATA, "dts")
for d in (REL, ALF, DTS):
    os.makedirs(d, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
CIK = "8670"


def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


def save(path, content):
    with open(path, "wb") as f:
        f.write(content)


def edgar():
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    blocks = [sub["filings"]["recent"]]
    for extra in sub["filings"].get("files", []):
        blocks.append(json.loads(get("https://data.sec.gov/submissions/" + extra["name"])))
    filings = []
    for b in blocks:
        for i in range(len(b["form"])):
            if b["form"][i] in ("8-K", "8-K/A") and b["filingDate"][i] >= "2014-01-01":
                filings.append({"date": b["filingDate"][i], "acc": b["accessionNumber"][i],
                                "items": b["items"][i], "form": b["form"][i]})
    filings.sort(key=lambda x: x["date"])
    for fl in filings:
        acc = fl["acc"].replace("-", "")
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc}/"
        fl["base"] = base
        path_idx = os.path.join(REL, f"{fl['date']}_{acc}_index.json")
        if os.path.exists(path_idx):
            idx = json.load(open(path_idx))
        else:
            idx = json.loads(get(base + "index.json"))
            json.dump(idx, open(path_idx, "w"))
            time.sleep(0.15)
        names = [it["name"] for it in idx["directory"]["item"]]
        docs = [n for n in names if n.lower().endswith((".htm", ".html", ".txt"))
                and "index" not in n.lower() and not re.match(r"^r\d+\.htm", n.lower())
                and not n.lower().startswith("filingsummary") and n != f"{fl['acc']}.txt"]
        fl["docs"] = docs
        for n in docs:
            path = os.path.join(REL, f"{fl['date']}_{acc}_{n}")
            if not os.path.exists(path):
                try:
                    save(path, get(base + n))
                except urllib.error.HTTPError as e:
                    print("failed", e.code, base + n)
                time.sleep(0.15)
    with open(os.path.join(DATA, "filings.json"), "w") as f:
        json.dump(filings, f, indent=1)
    print("ADP", len(filings), "8-Ks", filings[0]["date"], filings[-1]["date"])
    return filings


def bls():
    rows = []
    for start, end in [(2005, 2014), (2015, 2024), (2025, 2026)]:  # v1 allows 10 years per call
        body = json.dumps({"seriesid": ["CES0500000001"], "startyear": str(start),
                           "endyear": str(end)}).encode()
        j = json.loads(get("https://api.bls.gov/publicAPI/v1/timeseries/data/", data=body,
                           headers={"Content-Type": "application/json"}))
        if j["status"] != "REQUEST_SUCCEEDED":
            print("BLS not refreshed:", j.get("message"))  # 25 requests a day per address
            return
        for d in j["Results"]["series"][0]["data"]:
            if d["period"].startswith("M") and d["period"] != "M13":
                rows.append((f"{d['year']}-{d['period'][1:]}-01", d["value"],
                             "P" if any(f.get("code") == "P" for f in d["footnotes"] if f) else ""))
        time.sleep(1)
    rows.sort()
    with open(os.path.join(DATA, "bls_private.csv"), "w") as f:
        f.write("month,value,preliminary\n")
        for r in rows:
            f.write(",".join(r) + "\n")
    print("BLS CES0500000001", len(rows), "months", rows[0][0], rows[-1][0])


def fred():
    save(os.path.join(DATA, "fred_uspriv.csv"),
         get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=USPRIV"))


# ALFRED series. USPRIV = BLS private payrolls. The ADP National Employment Report is
# carried by FRED (copyrighted, citation required: Automatic Data Processing, Inc., via FRED):
# NPPTTL = the old NER total (to April 2022), ADPMNUSNERSA = the relaunched NER (with
# Stanford, from August 2022), ADPMES1T19ENERSA / ADPMES20T49ENERSA = NER small establishments.
ALFRED_SERIES = ["USPRIV", "NPPTTL", "ADPMNUSNERSA", "ADPMES1T19ENERSA", "ADPMES20T49ENERSA"]


def alfred(release_dates):
    """Each series as it stood the day before every ADP earnings release."""
    for sid in ALFRED_SERIES:
        n = miss = 0
        for d in release_dates:
            vd = (dt.date.fromisoformat(d) - dt.timedelta(days=1)).isoformat()
            if sid == "NPPTTL" and vd > "2022-06-01":
                continue
            if sid.startswith("ADPM") and vd < "2022-08-31":
                continue
            path = os.path.join(ALF, f"{sid}_{vd}.csv")
            if os.path.exists(path):
                continue
            try:
                save(path, get(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={sid}&vintage_date={vd}"))
                n += 1
            except urllib.error.HTTPError as e:
                miss += 1
                print("ALFRED failed", sid, e.code, vd)
            time.sleep(0.5)
        print("ALFRED", sid, n, "new files,", miss, "failed")


def alfred_first_dates(quarter_ends):
    """Day the quarter's last month first appeared: USPRIV and the NER as they stood on each
    of the 12 days after quarter end (one request per series per quarter, 12 vintages)."""
    out = os.path.join(DATA, "alfred_daily")
    os.makedirs(out, exist_ok=True)
    for qe in quarter_ends:
        q = dt.date.fromisoformat(qe)
        days = [(q + dt.timedelta(days=k)).isoformat() for k in range(1, 13)]
        for sid in ("USPRIV", "NPPTTL" if qe < "2022-06-01" else "ADPMNUSNERSA"):
            if sid == "ADPMNUSNERSA" and qe < "2022-09-30":
                continue
            path = os.path.join(out, f"{sid}_{qe}.csv")
            if os.path.exists(path):
                continue
            url = ("https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=" + ",".join([sid] * 12)
                   + "&vintage_date=" + ",".join(days))
            try:
                save(path, get(url))
            except urllib.error.HTTPError as e:
                print("ALFRED daily failed", sid, e.code, qe)
            time.sleep(0.5)


def dts():
    """Daily Treasury Statement deposits: withheld individual income and employment taxes."""
    base = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/deposits_withdrawals_operating_cash"
    for year in range(2013, 2027):
        path = os.path.join(DTS, f"dts_{year}.json")
        if os.path.exists(path) and year < 2026:
            continue
        rows, page = [], 1
        while True:
            q = {"filter": f"record_date:gte:{year}-01-01,record_date:lte:{year}-12-31,"
                           "transaction_type:eq:Deposits",
                 "fields": "record_date,transaction_type,transaction_catg,transaction_catg_desc,"
                           "transaction_today_amt,transaction_mtd_amt,transaction_fytd_amt,table_nbr",
                 "page[size]": "10000", "page[number]": str(page)}
            j = json.loads(get(base + "?" + urllib.parse.urlencode(q)))
            rows += [r for r in j["data"] if (r["transaction_catg"] or "") == "Taxes - Withheld Individual/FICA"]
            if page >= j["meta"]["total-pages"]:
                break
            page += 1
            time.sleep(0.3)
        json.dump(rows, open(path, "w"))
        print("DTS table II", year, len(rows), "withheld rows")
        time.sleep(0.3)
    # Before the February 2023 redesign, withheld taxes appear only in Table IV (federal tax deposits)
    base4 = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/federal_tax_deposits"
    for year in range(2013, 2024):
        path = os.path.join(DTS, f"dts4_{year}.json")
        if os.path.exists(path):
            continue
        q = {"filter": f"record_date:gte:{year}-01-01,record_date:lte:{year}-12-31,"
                       "tax_deposit_type:eq:Withheld Income and Employment Taxes",
             "page[size]": "10000"}
        j = json.loads(get(base4 + "?" + urllib.parse.urlencode(q)))
        json.dump(j["data"], open(path, "w"))
        print("DTS table IV", year, len(j["data"]), "withheld rows")
        time.sleep(0.3)


if __name__ == "__main__":
    steps = sys.argv[1:] or ["edgar", "bls", "fred", "alfred", "dts"]
    filings = edgar() if "edgar" in steps else json.load(open(os.path.join(DATA, "filings.json")))
    rel = sorted({f["date"] for f in filings if "2.02" in f["items"] and f["date"] >= "2014-07-01"})
    if "bls" in steps:
        bls()
    if "fred" in steps:
        fred()
    if "alfred" in steps:
        alfred(rel)
    if "alfred" in steps:
        qes = []
        for d in rel:  # quarter end before each release
            r = dt.date.fromisoformat(d)
            m = ((r.month - 1) // 3) * 3
            qe = dt.date(r.year, m + 1, 1) - dt.timedelta(days=1) if m else dt.date(r.year, 1, 1) - dt.timedelta(days=1)
            qes.append(qe.isoformat())
        alfred_first_dates(qes)
    if "dts" in steps:
        dts()
    print("next: build_reported.py, then analyse.py")
