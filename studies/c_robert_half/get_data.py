"""Download data for the Robert Half contract talent solutions test.

1. Robert Half (CIK 315213): exhibits of every 8-K from 2014 on, from SEC EDGAR.
   Quarterly earnings releases (item 2.02) and anything filed between them.
2. BLS temporary help services employment, CES series CES6056132001 (all employees,
   thousands, seasonally adjusted), from the keyless BLS public API v1, and FRED's keyless
   CSV of the same series (TEMPHELPS). ALFRED (FRED's archive of past versions) gives the
   series as it stood the day before each Robert Half release, so the test uses only the
   figures published at the time, including the first (preliminary) estimate of the
   quarter's third month.
3. Indeed Hiring Lab job postings index by occupational sector, US, from its GitHub
   repository (CC BY 4.0). The current file, plus the version committed just before each
   Robert Half release (the repository history starts in May 2021).

Revelio Labs is not downloaded (see results.md).

Rerunnable: files already in data/ are not downloaded again, except the current
BLS, FRED and Indeed files, which are refreshed.
"""
import datetime as dt
import json
import os
import re
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
REL = os.path.join(DATA, "releases")
ALF = os.path.join(DATA, "alfred")
IND = os.path.join(DATA, "indeed_vintages")
for d in (REL, ALF, IND):
    os.makedirs(d, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
CIK = "315213"
GH = "https://api.github.com/repos/hiring-lab/job_postings_tracker"
SECTOR_FILE = "US/job_postings_by_sector_US.csv"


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
        ex = [n for n in names if re.search(r"ex[-_]?99|exhibit|ex99|dex99|q4\d{4}991|99\d?\.htm", n, re.I)
              and n.lower().endswith((".htm", ".html", ".txt"))]
        if not ex:  # filings without an exhibit 99: keep the 8-K itself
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
    print("Robert Half", len(filings), "8-Ks", filings[0]["date"], filings[-1]["date"])
    return filings


def bls():
    rows = []
    for start, end in [(2005, 2014), (2015, 2024), (2025, 2026)]:  # v1 allows 10 years per call
        body = json.dumps({"seriesid": ["CES6056132001"], "startyear": str(start),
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
    with open(os.path.join(DATA, "bls_temphelp.csv"), "w") as f:
        f.write("month,value,preliminary\n")
        for r in rows:
            f.write(",".join(r) + "\n")
    print("BLS CES6056132001", len(rows), "months", rows[0][0], rows[-1][0])


def fred():
    save(os.path.join(DATA, "fred_temphelps.csv"),
         get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=TEMPHELPS"))


def alfred(release_dates):
    """TEMPHELPS as it stood the day before every Robert Half earnings release."""
    n = 0
    for d in release_dates:
        vd = (dt.date.fromisoformat(d) - dt.timedelta(days=1)).isoformat()
        path = os.path.join(ALF, f"TEMPHELPS_{vd}.csv")
        if os.path.exists(path):
            continue
        try:
            save(path, get(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=TEMPHELPS&vintage_date={vd}"))
            n += 1
        except urllib.error.HTTPError as e:
            print("ALFRED failed", e.code, vd)
        time.sleep(0.5)
    print("ALFRED vintages for", len(release_dates), "release dates;", n, "new files")


def alfred_daily(release_dates):
    """For each quarter, TEMPHELPS as it stood on every day from quarter end to the Robert Half
    release (one request per quarter with many vintage dates), to find the day the quarter's
    third month was first published (the monthly jobs report)."""
    out = os.path.join(DATA, "alfred_daily")
    os.makedirs(out, exist_ok=True)
    n = 0
    for d in release_dates:
        rd = dt.date.fromisoformat(d)
        y, m = rd.year, rd.month
        qm = ((m - 1) // 3) * 3  # last month of the previous quarter
        qe = dt.date(y, qm, 1) if qm else dt.date(y - 1, 12, 1)
        qe = (qe.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
        days = [(qe + dt.timedelta(days=k)).isoformat() for k in range(1, (rd - qe).days + 1)]
        for part in range(0, len(days), 12):  # ALFRED returns at most 12 vintages per request
            chunk = days[part:part + 12]
            path = os.path.join(out, f"TEMPHELPS_q{qe.isoformat()}_part{part // 12}.csv")
            if os.path.exists(path):
                continue
            url = ("https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=" + ",".join(["TEMPHELPS"] * len(chunk))
                   + "&vintage_date=" + ",".join(chunk))
            try:
                save(path, get(url))
                n += 1
            except urllib.error.HTTPError as e:
                print("ALFRED daily failed", e.code, qe)
            time.sleep(0.5)
    print("ALFRED daily vintages:", n, "new quarters")


def indeed(release_dates):
    save(os.path.join(DATA, "indeed_sector_US_current.csv"),
         get("https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/master/" + SECTOR_FILE))
    save(os.path.join(DATA, "indeed_LICENSE.txt"),
         get("https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/master/LICENSE"))
    commits = []
    for p in range(1, 10):
        c = json.loads(get(f"{GH}/commits?path={SECTOR_FILE}&per_page=100&page={p}"))
        commits += [(x["commit"]["committer"]["date"], x["sha"]) for x in c]
        if len(c) < 100:
            break
    commits.sort()
    with open(os.path.join(DATA, "indeed_commits.json"), "w") as f:
        json.dump(commits, f, indent=0)
    n = 0
    for d in release_dates:
        before = [c for c in commits if c[0][:10] < d]  # committed before the release day
        if not before:
            continue
        cdate, sha = before[-1]
        path = os.path.join(IND, f"sector_US_{d}_{cdate[:10]}_{sha[:8]}.csv")
        if os.path.exists(path):
            continue
        save(path, get(f"https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/{sha}/{SECTOR_FILE}"))
        n += 1
        time.sleep(0.5)
    print("Indeed:", len(commits), "commits", commits[0][0][:10], "to", commits[-1][0][:10], ";", n, "new vintages")


if __name__ == "__main__":
    filings = edgar()
    rel = sorted({f["date"] for f in filings if "2.02" in f["items"] and f["date"] >= "2015-01-01"})
    bls()
    fred()
    alfred(rel)
    alfred_daily(rel)
    indeed([d for d in rel if d >= "2021-06-01"])
    print("next: build_reported.py, then analyse.py")
