"""Download the data for the Melco Resorts & Entertainment test.

1. DICJ (Macau gaming regulator) monthly gross gaming revenue, one XML file per year
   (same files and URLs as studies/c_galaxy/get_data.py).
2. Melco Resorts & Entertainment (CIK 1381640), and Studio City International Holdings
   (CIK 1713334, Melco's listed subsidiary that owns Studio City): every 6-K filed from October 2014 on,
   from SEC EDGAR: the filing index and every HTML/text document in it (the earnings
   releases are exhibit 99.1; other 6-Ks are checked for mid-quarter disclosures).

Rerunnable: 6-K files already on disk are not downloaded again; the DICJ table for the
current year and the EDGAR submissions list are refreshed on every run.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
SIXK = os.path.join(DATA, "6k")
os.makedirs(SIXK, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
CIK = "1381640"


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


def edgar(CIK=CIK, SIXK=SIXK, tag="", name="Melco"):
    os.makedirs(SIXK, exist_ok=True)
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    save(os.path.join(DATA, f"submissions{tag}.json"), json.dumps(sub).encode())
    r = sub["filings"]["recent"]
    filings = []
    for i in range(len(r["form"])):
        if r["form"][i] in ("6-K", "6-K/A") and r["filingDate"][i] >= "2014-10-01":
            filings.append({"date": r["filingDate"][i], "acc": r["accessionNumber"][i],
                            "form": r["form"][i], "primary": r["primaryDocument"][i],
                            "desc": r["primaryDocDescription"][i],
                            "accepted": r["acceptanceDateTime"][i]})
    filings.sort(key=lambda x: x["date"])
    for fl in filings:
        acc = fl["acc"].replace("-", "")
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc}/"
        fl["base"] = base
        pidx = os.path.join(SIXK, f"{fl['date']}_{acc}_index.json")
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
            p = os.path.join(SIXK, f"{fl['date']}_{acc}_{n}")
            if not os.path.exists(p):
                try:
                    save(p, get(base + n))
                except urllib.error.HTTPError as e:
                    print("failed", e.code, base + n)
                time.sleep(0.15)
    with open(os.path.join(DATA, f"filings{tag}.json"), "w") as f:
        json.dump(filings, f, indent=1)
    print(name, len(filings), "6-Ks", filings[0]["date"], filings[-1]["date"])


if __name__ == "__main__":
    dicj()
    edgar()
    # Studio City International Holdings (NYSE: MSC), Melco's listed subsidiary that owns Studio City:
    # its own earnings 6-Ks, to check whether it ever publishes before Melco
    edgar(CIK="1713334", SIXK=os.path.join(DATA, "6k_studio_city"), tag="_studio_city", name="Studio City International")
    print("next: build_reported.py, then analyse.py")
