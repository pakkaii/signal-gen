"""Extra downloads for the PBF Energy deep test (Stages 2 and 3).

1. More EIA keyless history files (https://www.eia.gov/dnav/.../hist_xls/):
   Henry Hub natural gas, weekly refinery utilisation and fuel stocks from the
   Weekly Petroleum Status Report, and the monthly cost of imported crude to
   US refiners (a stand-in for the heavy and sour crude PBF buys).
2. Valero's quarterly earnings releases (8-K item 2.02, exhibit 99.1) from SEC
   EDGAR: a peer that usually reports a few days before PBF.

Rerunnable: SEC files already saved are skipped; EIA is always refreshed.
Run get_data.py first (it fetches the spot prices and PBF's own releases).
"""
import json
import pathlib
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
VLO = DATA / "valero_releases"
DATA.mkdir(exist_ok=True)
VLO.mkdir(exist_ok=True)
UA = {"User-Agent": "study-script/1.0 (python urllib)"}

# (folder on eia.gov, series id, frequency letter, description)
EIA_SERIES = [
    ("ng", "RNGWHHD", "d", "Henry Hub natural gas spot, $/MMBtu, daily"),
    ("pet", "W_NA_YUP_R10_PER", "w", "PADD 1 (East Coast) refinery utilisation, %, weekly"),
    ("pet", "W_NA_YUP_R20_PER", "w", "PADD 2 (Midwest) refinery utilisation, %, weekly"),
    ("pet", "W_NA_YUP_R30_PER", "w", "PADD 3 (Gulf Coast) refinery utilisation, %, weekly"),
    ("pet", "W_NA_YUP_R50_PER", "w", "PADD 5 (West Coast) refinery utilisation, %, weekly"),
    ("pet", "WPULEUS3", "w", "US refinery utilisation, %, weekly"),
    ("pet", "WGTSTUS1", "w", "US total gasoline stocks, thousand barrels, weekly"),
    ("pet", "WDISTUS1", "w", "US distillate stocks, thousand barrels, weekly"),
    ("pet", "WGTSTP11", "w", "PADD 1 gasoline stocks, thousand barrels, weekly"),
    ("pet", "WDISTP11", "w", "PADD 1 distillate stocks, thousand barrels, weekly"),
    ("pet", "R1300____3", "m", "US refiners' cost of imported crude, $/bbl, monthly"),
    ("pet", "IMX2810004", "m", "FOB cost of Mexican Maya crude, $/bbl, monthly (history stops in 2025)"),
]
VALERO_CIK = "1035002"


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def eia():
    for folder, sid, freq, name in EIA_SERIES:
        url = f"https://www.eia.gov/dnav/{folder}/hist_xls/{sid}{freq}.xls"
        body = get(url)
        (DATA / f"{sid}{freq}.xls").write_bytes(body)
        print("EIA", sid, name, len(body), "bytes")


def valero():
    subs = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(VALERO_CIK):010d}.json"))
    blocks = [subs["filings"]["recent"]]
    for f in subs["filings"].get("files", []):
        time.sleep(0.3)
        blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
    rows = []
    for b in blocks:
        for i, form in enumerate(b["form"]):
            if form == "8-K" and "2.02" in b["items"][i] and b["filingDate"][i] >= "2014-10-01":
                rows.append((b["filingDate"][i], b["accessionNumber"][i]))
    rows.sort()
    index = []
    for fdate, acc in rows:
        nodash = acc.replace("-", "")
        base = f"https://www.sec.gov/Archives/edgar/data/{VALERO_CIK}/{nodash}/"
        time.sleep(0.3)
        idx = json.loads(get(base + "index.json"))
        docs = [d["name"] for d in idx["directory"]["item"]]
        # exhibit 99.1: named "...exh9901..." from late 2020, "...earningsrelease.htm" before
        ex = [d for d in docs if d.lower().endswith(".htm") and "index" not in d.lower()
              and ("99" in d.lower() or "earningsrelease" in d.lower())]
        for d in ex:
            out = VLO / f"{fdate}_{d}"
            if not out.exists():
                time.sleep(0.3)
                out.write_bytes(get(base + d))
            index.append({"filing_date": fdate, "accession": acc, "doc": d,
                          "url": base + d, "file": out.name})
            print("SEC Valero", fdate, d)
    (DATA / "valero_release_index.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    eia()
    valero()
