"""Download data for the Avis Budget Group test.

1. BLS consumer price index, car and truck rental (CUUR0000SETA04 not seasonally
   adjusted, CUSR0000SETA04 seasonally adjusted), monthly, via the keyless BLS
   public API v1 (FRED does not carry this series; its fredgraph.csv returns 404).
2. Avis earnings releases (exhibit 99 of each 8-K with item 2.02) from SEC EDGAR.

Rerunnable: files already in data/ are not downloaded again (except the BLS
series and the EDGAR filing list, which are refreshed).
"""
import json
import os
import re
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
REL = os.path.join(DATA, "releases")
os.makedirs(REL, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
CIK = "723612"


def get(url, data=None, headers=None):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def bls():
    out = {}
    for start, end in [(2005, 2014), (2015, 2024), (2025, 2026)]:
        body = json.dumps({"seriesid": ["CUUR0000SETA04", "CUSR0000SETA04"],
                           "startyear": str(start), "endyear": str(end)}).encode()
        j = json.loads(get("https://api.bls.gov/publicAPI/v1/timeseries/data/", body,
                           {"Content-Type": "application/json"}))
        assert j["status"] == "REQUEST_SUCCEEDED", j
        for s in j["Results"]["series"]:
            out.setdefault(s["seriesID"], []).extend(s["data"])
        time.sleep(1)
    for sid, rows in out.items():
        rows = [r for r in rows if r["period"].startswith("M") and r["period"] != "M13"]
        rows.sort(key=lambda r: (r["year"], r["period"]))
        with open(os.path.join(DATA, f"{sid}.csv"), "w", encoding="utf-8") as f:
            f.write("date,value\n")
            for r in rows:
                f.write(f"{r['year']}-{r['period'][1:]}-01,{r['value']}\n")
        print(sid, len(rows), rows[0]["year"], rows[-1]["year"], rows[-1]["period"])


def edgar():
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    blocks = [sub["filings"]["recent"]]
    for f in sub["filings"].get("files", []):
        if f["filingTo"] >= "2014-01-01":
            blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
            time.sleep(0.2)
    filings = []
    for b in blocks:
        for i in range(len(b["form"])):
            if b["form"][i] == "8-K" and "2.02" in b["items"][i] and b["filingDate"][i] >= "2014-10-01":
                filings.append({"date": b["filingDate"][i], "acc": b["accessionNumber"][i]})
    filings.sort(key=lambda x: x["date"])
    for fl in filings:
        acc = fl["acc"].replace("-", "")
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc}/"
        idx = json.loads(get(base + "index.json"))
        time.sleep(0.15)
        names = [it["name"] for it in idx["directory"]["item"]]
        ex = [n for n in names if re.search(r"(ex|exhibit)[-_]?99|pressrelease|ex991|99[-_]?1", n, re.I)
              and n.lower().endswith((".htm", ".html", ".txt"))]
        fl["exhibits"] = ex
        fl["base"] = base
        for n in ex:
            path = os.path.join(REL, f"{fl['date']}_{n}")
            if not os.path.exists(path):
                with open(path, "wb") as f:
                    f.write(get(base + n))
                time.sleep(0.15)
    with open(os.path.join(DATA, "filings.json"), "w") as f:
        json.dump(filings, f, indent=1)
    for fl in filings:
        print(fl["date"], fl["exhibits"])


def cpi_release_dates():
    """ALFRED's list of vintage dates for the all-items CPI (CPIAUCNS): one per
    monthly CPI release, which also carries the car and truck rental index."""
    page = get("https://alfred.stlouisfed.org/series/downloaddata?seid=CPIAUCNS").decode("utf-8", "ignore")
    dates = sorted(set(re.findall(r'value="(\d{4}-\d\d-\d\d)"', page)))
    # the page's other drop-downs list observation months (always the 1st); CPI is never released on the 1st
    dates = [d for d in dates if d >= "2005-01-01" and d[8:] != "01"]
    with open(os.path.join(DATA, "cpi_release_dates.csv"), "w") as f:
        f.write("release_date\n" + "\n".join(dates) + "\n")
    print("CPI release dates", len(dates), dates[-3:])


if __name__ == "__main__":
    bls()
    cpi_release_dates()
    edgar()
