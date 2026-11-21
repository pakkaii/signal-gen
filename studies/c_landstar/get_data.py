"""Download data for the Landstar truck revenue per load and truck loads test.

1. Landstar System (CIK 853816): exhibit 99 (and other exhibits) of every 8-K from 2014 on,
   from SEC EDGAR. Quarterly earnings releases and any mid-quarter updates.
2. BLS producer price index, general freight trucking, long-distance truckload
   (series PCU484121484121), monthly, from the BLS public API v1 (no key).
   FRED's keyless CSV copy of the same series is saved too, as a cross-check.
3. Cass Freight Index: Shipments (FRED series FRGSHPUSM649NCIS), monthly, from FRED's
   keyless CSV. Cass's own website forbids robots, so it is not read directly.

DAT Trendlines is NOT downloaded: its terms forbid automated access and its free page
shows only 12 months of history.

Rerunnable: release files already in data/releases are not downloaded again;
the BLS and FRED series are refreshed on every run.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
REL = os.path.join(DATA, "releases")
os.makedirs(REL, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
CIK = "853816"
FRED = {"fred_cass_shipments.csv": "FRGSHPUSM649NCIS",
        "fred_ppi_truckload.csv": "PCU484121484121"}
BLS_SERIES = "PCU484121484121"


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
    b = sub["filings"]["recent"]
    filings = []
    for i in range(len(b["form"])):
        if b["form"][i] == "8-K" and b["filingDate"][i] >= "2014-01-01":
            filings.append({"date": b["filingDate"][i], "acc": b["accessionNumber"][i],
                            "items": b["items"][i]})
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
        ex = [n for n in names if re.search(r"ex[-_]?99|exhibit|ex991|dex99", n, re.I)
              and n.lower().endswith((".htm", ".html", ".txt"))]
        if not ex:  # 7.01 / 8.01 filings without an exhibit: keep the 8-K itself
            ex = [n for n in names if n.lower().endswith((".htm", ".html"))
                  and not n.lower().startswith(("r", "fil")) and "index" not in n.lower()][:1]
        fl["exhibits"] = ex
        for n in ex:
            path = os.path.join(REL, f"{fl['date']}_{n}")
            if not os.path.exists(path):
                try:
                    save(path, get(base + n))
                except urllib.error.HTTPError as e:
                    print("failed", e.code, base + n)
                time.sleep(0.15)
    with open(os.path.join(DATA, "filings.json"), "w") as f:
        json.dump(filings, f, indent=1)
    print("Landstar", len(filings), "8-Ks", filings[0]["date"], filings[-1]["date"])


def bls():
    rows = []
    for start, end in [(2004, 2013), (2014, 2023), (2024, 2026)]:  # v1 allows 10 years per call
        body = json.dumps({"seriesid": [BLS_SERIES], "startyear": str(start), "endyear": str(end)}).encode()
        j = json.loads(get("https://api.bls.gov/publicAPI/v1/timeseries/data/", data=body,
                           headers={"Content-Type": "application/json"}))
        if j["status"] != "REQUEST_SUCCEEDED":
            # v1 allows 25 requests a day per address; keep the file from an earlier run
            print("BLS not refreshed:", j.get("message"))
            return
        for d in j["Results"]["series"][0]["data"]:
            if d["period"].startswith("M") and d["period"] != "M13":
                rows.append((f"{d['year']}-{d['period'][1:]}-01", d["value"],
                             "P" if any(f.get("code") == "P" for f in d["footnotes"] if f) else ""))
        time.sleep(1)
    rows.sort()
    with open(os.path.join(DATA, "bls_ppi_truckload.csv"), "w") as f:
        f.write("month,value,preliminary\n")
        for r in rows:
            f.write(",".join(r) + "\n")
    print("BLS", BLS_SERIES, len(rows), "months", rows[0][0], rows[-1][0])


def fred():
    for name, sid in FRED.items():
        b = get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + sid)
        save(os.path.join(DATA, name), b)
        lines = b.decode().strip().splitlines()
        print("FRED", sid, len(lines) - 1, "months", lines[1][:10], lines[-1][:10])


def alfred():
    """Each signal series as it stood the day before every Landstar 2.02 8-K (ALFRED vintages,
    keyless CSV). This keeps the test to data that was public before each release."""
    out = os.path.join(DATA, "alfred")
    os.makedirs(out, exist_ok=True)
    import datetime as dt
    filings = json.load(open(os.path.join(DATA, "filings.json")))
    # earnings releases, preliminary results and mid-quarter updates (items 2.02 and 7.01)
    dates = sorted({f["date"] for f in filings
                    if ("2.02" in f["items"] or "7.01" in f["items"]) and f["date"] >= "2015-01-01"})
    vds = [(dt.date.fromisoformat(d) - dt.timedelta(days=1)).isoformat() for d in dates]
    # probes: when is each quarter's signal complete? vintages 14 and 21 days after quarter end, 2022 on
    for y in range(2022, 2027):
        for m in (3, 6, 9, 12):
            qe = dt.date(y, m, 30 if m in (6, 9) else 31)
            for k in (14, 21):
                p = qe + dt.timedelta(days=k)
                if p < dt.date(2026, 11, 20):
                    vds.append(p.isoformat())
    n = 0
    for vd in sorted(set(vds)):
        for sid in FRED.values():
            path = os.path.join(out, f"{sid}_{vd}.csv")
            if os.path.exists(path):
                continue
            try:
                save(path, get(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={sid}&vintage_date={vd}"))
                n += 1
            except urllib.error.HTTPError as e:
                print("ALFRED failed", e.code, sid, vd)
            time.sleep(0.5)
    print("ALFRED vintages for", len(set(vds)), "dates;", n, "new files")


if __name__ == "__main__":
    bls()
    fred()
    edgar()
    alfred()
    print("next: build_reported.py, then analyse.py")
