"""Download data for the D.R. Horton net sales orders test.

1. D.R. Horton (CIK 882184) and Lennar (CIK 920760) earnings releases:
   exhibit 99 of every 8-K with item 2.02 from 2014 on, from SEC EDGAR.
2. Redfin Data Center, Housing Market Tracker (current downloads hub files):
   monthly country and state files. (The weekly file starts only in April 2019.)
3. Zillow Research, new construction sales count (metro file, which includes
   a United States row), raw, all homes, monthly.
4. D.R. Horton's fiscal 2025 10-K, for the states in each of its reporting regions.

Rerunnable: release files already in data/releases are not downloaded again;
Redfin and Zillow files are refreshed on every run.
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
CIKS = {"dhi": "882184", "len": "920760"}

REDFIN = "https://redfin-public-data.s3.us-west-2.amazonaws.com/redfin_data_center/housing_market/"
REDFIN_FILES = {"redfin_monthly_country.csv": "monthly/country.csv",
                "redfin_monthly_states.csv": "monthly/all_states.csv"}
ZILLOW = {"zillow_new_con_sales_count.csv":
          "https://files.zillowstatic.com/research/public_csvs/new_con_sales_count_raw/"
          "Metro_new_con_sales_count_raw_uc_sfrcondo_month.csv"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def save(path, content):
    with open(path, "wb") as f:
        f.write(content)


def edgar(tag, cik):
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"))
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
        base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/"
        fl["base"] = base
        path_idx = os.path.join(REL, f"{tag}_{fl['date']}_{acc}_index.json")
        if os.path.exists(path_idx):
            idx = json.load(open(path_idx))
        else:
            idx = json.loads(get(base + "index.json"))
            json.dump(idx, open(path_idx, "w"))
            time.sleep(0.15)
        names = [it["name"] for it in idx["directory"]["item"]]
        # 'exhibit' also catches D.R. Horton's preliminary-results exhibits (Oct 2018, Apr 2020)
        ex = [n for n in names if re.search(r"ex[-_]?99|exhibit|ex991|dex99", n, re.I)
              and n.lower().endswith((".htm", ".html", ".txt"))]
        fl["exhibits"] = ex
        for n in ex:
            path = os.path.join(REL, f"{tag}_{fl['date']}_{n}")
            if not os.path.exists(path):
                save(path, get(base + n))
                time.sleep(0.15)
    with open(os.path.join(DATA, f"filings_{tag}.json"), "w") as f:
        json.dump(filings, f, indent=1)
    print(tag, len(filings), "earnings 8-Ks", filings[0]["date"], filings[-1]["date"])


def tenk():
    """D.R. Horton's fiscal 2025 10-K (filed Nov 2025): lists the states in each reporting region."""
    sub = json.loads(get("https://data.sec.gov/submissions/CIK0000882184.json"))["filings"]["recent"]
    i = next(i for i in range(len(sub["form"])) if sub["form"][i] == "10-K" and sub["filingDate"][i] < "2026-11-01")
    url = (f"https://www.sec.gov/Archives/edgar/data/882184/{sub['accessionNumber'][i].replace('-', '')}/"
           f"{sub['primaryDocument'][i]}")
    save(os.path.join(DATA, "dhi_10k_fy2025.htm"), get(url))
    print("10-K", sub["filingDate"][i], url)


def market():
    # Redfin's Terms of Use forbid automated downloading without written permission, so the
    # Redfin files are not fetched by this script. Download them by hand from
    # https://www.redfin.com/news/data-center/ (Housing Market Data, monthly, national and state)
    # and save them in data/ under the names below.
    for name, path in REDFIN_FILES.items():
        if os.path.exists(os.path.join(DATA, name)):
            print("redfin", name, "found in data/")
        else:
            print(f"redfin {name} missing: download '{path}' by hand from the Redfin Data Center into data/{name}")

    for name, url in ZILLOW.items():
        b = get(url)
        save(os.path.join(DATA, name), b)
        print("zillow", name, len(b), "bytes")


if __name__ == "__main__":
    market()
    for tag, cik in CIKS.items():
        edgar(tag, cik)
    tenk()
    print("next: build_reported.py, then analyse.py")
