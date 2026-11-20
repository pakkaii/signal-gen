"""Download data for the Builders FirstSource test.

1. US single-family housing starts, not seasonally adjusted (FRED HOUST1FNSA,
   thousands of units per month), latest values and, from ALFRED, the values as
   they stood the day before each company release (first-release data, later revised).
2. The list of HOUST1FNSA release dates (ALFRED vintage dates).
3. Builders FirstSource earnings releases (exhibit 99 of each 8-K with item 2.02)
   from SEC EDGAR.

Rerunnable: release files and vintages already in data/ are not downloaded again.
"""
import json
import os
import re
import time
import urllib.request
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
REL = os.path.join(DATA, "releases")
VIN = os.path.join(DATA, "vintages")
for d in (REL, VIN):
    os.makedirs(d, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
CIK = "1316835"


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(path, content):
    with open(path, "wb") as f:
        f.write(content)


def fred():
    for sid in ("HOUST1FNSA", "HOUST1F"):
        save(os.path.join(DATA, f"{sid}.csv"), get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"))
    page = get("https://alfred.stlouisfed.org/series/downloaddata?seid=HOUST1FNSA").decode("utf-8", "ignore")
    dates = sorted(set(re.findall(r'value="(\d{4}-\d\d-\d\d)"', page)))
    dates = [d for d in dates if d >= "2005-01-01" and d[8:] != "01"]  # drop observation-month options
    with open(os.path.join(DATA, "starts_release_dates.csv"), "w") as f:
        f.write("release_date\n" + "\n".join(dates) + "\n")
    print("starts release dates (ALFRED vintages)", len(dates), dates[0], dates[-1])


def edgar():
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    blocks = [sub["filings"]["recent"]]
    for f in sub["filings"].get("files", []):
        if f["filingTo"] >= "2014-01-01":
            blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
    filings = []
    for b in blocks:
        for i in range(len(b["form"])):
            if b["form"][i] == "8-K" and "2.02" in b["items"][i] and b["filingDate"][i] >= "2014-01-01":
                filings.append({"date": b["filingDate"][i], "acc": b["accessionNumber"][i]})
    filings.sort(key=lambda x: x["date"])
    for fl in filings:
        acc = fl["acc"].replace("-", "")
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc}/"
        idx = json.loads(get(base + "index.json"))
        time.sleep(0.15)
        names = [it["name"] for it in idx["directory"]["item"]]
        ex = [n for n in names if re.search(r"ex[-_]?99|exhibit99|ex991|d\d+dex99", n, re.I)
              and n.lower().endswith((".htm", ".html", ".txt"))]
        fl["exhibits"], fl["base"] = ex, base
        for n in ex:
            path = os.path.join(REL, f"{fl['date']}_{n}")
            if not os.path.exists(path):
                save(path, get(base + n))
                time.sleep(0.15)
    with open(os.path.join(DATA, "filings.json"), "w") as f:
        json.dump(filings, f, indent=1)
    for fl in filings:
        print(fl["date"], fl["exhibits"])
    return filings


def vintages(filings):
    """Starts as published on the day before each company release."""
    for fl in filings:
        v = (date.fromisoformat(fl["date"]) - timedelta(days=1)).isoformat()
        path = os.path.join(VIN, f"HOUST1FNSA_{v}.csv")
        if not os.path.exists(path):
            save(path, get(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=HOUST1FNSA&vintage_date={v}"))
            time.sleep(0.3)
    print("vintages saved", len(os.listdir(VIN)))


def starts_complete():
    """For each quarter, the first starts release that actually contains the quarter's
    last month (the 2025 US government shutdown delayed several releases)."""
    rel = [l.strip() for l in open(os.path.join(DATA, "starts_release_dates.csv")).readlines()[1:] if l.strip()]
    out = []
    y, q = 2013, 4
    while True:
        last = date(y, q * 3, 1)
        qend = date(y + (q == 4), (q * 3) % 12 + 1, 1) - timedelta(days=1)
        cands = [d for d in rel if d > qend.isoformat()]
        if not cands:
            break
        found = ""
        for d in cands[:6]:
            path = os.path.join(VIN, f"HOUST1FNSA_{d}.csv")
            if not os.path.exists(path):
                save(path, get(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=HOUST1FNSA&vintage_date={d}"))
                time.sleep(0.3)
            rows = dict(l.strip().split(",", 1) for l in open(path).readlines()[1:] if "," in l)
            if rows.get(last.isoformat(), ".") not in (".", ""):
                found = d
                break
        out.append(f"{y}Q{q},{found}")
        y, q = (y + 1, 1) if q == 4 else (y, q + 1)
    with open(os.path.join(DATA, "starts_complete.csv"), "w") as f:
        f.write("quarter,first_release_with_last_month\n" + "\n".join(out) + "\n")
    print("starts complete dates", out[-4:])


if __name__ == "__main__":
    fred()
    fl = edgar()
    vintages(fl)
    starts_complete()
