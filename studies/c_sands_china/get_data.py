"""Download the data for the Sands China test.

1. DICJ (Macau gaming regulator) monthly gross gaming revenue, one XML file per year
   (same files and URLs as studies/c_galaxy/get_data.py and studies/c_melco/get_data.py).
2. Las Vegas Sands Corp. (CIK 1300514), Sands China's parent: every 8-K filed from
   October 2014 on, from SEC EDGAR (keyless): the filing index and every HTML/text
   document in it. The earnings releases are exhibit 99.1; the other 8-Ks are checked for
   mid-quarter disclosures.

Rerunnable: files already on disk are not downloaded again; the DICJ table for the
current year and the EDGAR submissions lists are refreshed on every run.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
EIGHTK = os.path.join(DATA, "8k")
os.makedirs(EIGHTK, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
CIK = "1300514"


def get(url):
    req = urllib.request.Request(url, headers=UA)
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


def dicj():
    for y in range(2010, 2027):
        p = os.path.join(DATA, f"dicj_{y}.xml")
        if os.path.exists(p) and y != 2026:
            continue
        save(p, get(f"https://www.dicj.gov.mo/web/en/information/DadosEstat_mensal/{y}/report_en.xml"))
        time.sleep(0.5)
    print("DICJ tables 2010-2026 saved")


def collect(block, out):
    for i in range(len(block["form"])):
        if block["form"][i] in ("8-K", "8-K/A") and block["filingDate"][i] >= "2014-10-01":
            out.append({"date": block["filingDate"][i], "acc": block["accessionNumber"][i],
                        "form": block["form"][i], "primary": block["primaryDocument"][i],
                        "items": block.get("items", [""] * len(block["form"]))[i],
                        "accepted": block["acceptanceDateTime"][i]})


def edgar():
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    save(os.path.join(DATA, "submissions.json"), json.dumps(sub).encode())
    filings = []
    collect(sub["filings"]["recent"], filings)
    # older filings sit in extra pages when the recent list holds more than 1,000
    for f in sub["filings"].get("files", []):
        p = os.path.join(DATA, f["name"])
        if not os.path.exists(p):
            save(p, get("https://data.sec.gov/submissions/" + f["name"]))
            time.sleep(0.2)
        collect(json.load(open(p)), filings)
    seen = set()
    filings = [x for x in sorted(filings, key=lambda x: x["date"]) if not (x["acc"] in seen or seen.add(x["acc"]))]
    for fl in filings:
        acc = fl["acc"].replace("-", "")
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc}/"
        fl["base"] = base
        pidx = os.path.join(EIGHTK, f"{fl['date']}_{acc}_index.json")
        if os.path.exists(pidx):
            idx = json.load(open(pidx))
        else:
            idx = json.loads(get(base + "index.json"))
            json.dump(idx, open(pidx, "w"))
            time.sleep(0.15)
        docs = [it["name"] for it in idx["directory"]["item"]
                if it["name"].lower().endswith((".htm", ".html", ".txt"))
                and not it["name"].lower().startswith("r")
                and "index" not in it["name"].lower()
                and not re.match(r"^\d{10}-\d{2}-\d{6}\.txt$", it["name"])]
        fl["docs"] = docs
        for n in docs:
            p = os.path.join(EIGHTK, f"{fl['date']}_{acc}_{n}")
            if not os.path.exists(p):
                try:
                    save(p, get(base + n))
                except urllib.error.HTTPError as e:
                    print("failed", e.code, base + n)
                time.sleep(0.15)
    with open(os.path.join(DATA, "filings.json"), "w") as f:
        json.dump(filings, f, indent=1)
    print("Las Vegas Sands", len(filings), "8-Ks", filings[0]["date"], filings[-1]["date"])


if __name__ == "__main__":
    dicj()
    edgar()
    print("next: build_reported.py, then analyse.py")
