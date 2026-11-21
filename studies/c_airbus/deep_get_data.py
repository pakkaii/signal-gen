"""Extra downloads for the Airbus deep test (Stages 2 and 3).

1. ECB euro reference rates, daily, full history (free, no key):
   https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip
2. Hexcel (carbon-fibre supplier; the A350 is its largest programme), from SEC EDGAR:
   quarterly sales from the XBRL "company facts" file and the filing dates of its
   results 8-Ks (item 2.02), to check whether it reports before Airbus.

Run:  .venv/Scripts/python -I studies/c_airbus/deep_get_data.py
"""
import json
import pathlib
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "study-script/1.0 (python urllib)"}
HEXCEL_CIK = 717605


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


body = get("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip")
(DATA / "eurofxref-hist.zip").write_bytes(body)
print("ECB reference rates", len(body), "bytes")

facts = get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{HEXCEL_CIK:010d}.json")
(DATA / "hexcel_companyfacts.json").write_bytes(facts)
print("Hexcel company facts", len(facts), "bytes")
time.sleep(0.5)

subs = json.loads(get(f"https://data.sec.gov/submissions/CIK{HEXCEL_CIK:010d}.json"))
blocks = [subs["filings"]["recent"]]
for f in subs["filings"].get("files", []):
    time.sleep(0.5)
    blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
rows = []
for b in blocks:
    for form, date, items, acc in zip(b["form"], b["filingDate"], b["items"], b["accessionNumber"]):
        if form == "8-K" and "2.02" in items:
            rows.append({"filing_date": date, "accession": acc,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{HEXCEL_CIK}/{acc.replace('-', '')}/"})
rows.sort(key=lambda r: r["filing_date"])
(DATA / "hexcel_8k_dates.json").write_text(json.dumps(rows, indent=1))
print("Hexcel results 8-Ks:", len(rows), rows[0]["filing_date"], "to", rows[-1]["filing_date"])
