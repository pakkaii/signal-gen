"""Download the data for the Murphy USA retail fuel margin test.

1. EIA keyless history files (https://www.eia.gov/dnav/pet/hist_xls/):
   - weekly retail regular gasoline (all formulations) by PADD region and US;
   - daily spot conventional regular gasoline, US Gulf Coast and NY Harbor.
2. Murphy USA's SEC filings (CIK 1573516): the list of all filings, every
   8-K's main documents and exhibits (earnings releases are item 2.02,
   exhibit 99.1), and the latest 10-K (store counts by state).

Rerunnable: SEC files already saved are skipped; EIA is always refreshed.
"""
import json
import re
import pathlib
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
REL = DATA / "filings"
DATA.mkdir(exist_ok=True)
REL.mkdir(exist_ok=True)
UA = {"User-Agent": "study-script/1.0 (python urllib)"}
CIK = "1573516"

EIA_WEEKLY = {
    "EMM_EPMR_PTE_NUS_DPG": "US retail regular",
    "EMM_EPMR_PTE_R1X_DPG": "Lower Atlantic (PADD 1C) retail regular",
    "EMM_EPMR_PTE_R1Y_DPG": "Central Atlantic (PADD 1B) retail regular",
    "EMM_EPMR_PTE_R1Z_DPG": "New England (PADD 1A) retail regular",
    "EMM_EPMR_PTE_R20_DPG": "Midwest (PADD 2) retail regular",
    "EMM_EPMR_PTE_R30_DPG": "Gulf Coast (PADD 3) retail regular",
    "EMM_EPMR_PTE_R40_DPG": "Rocky Mountain (PADD 4) retail regular",
}
EIA_DAILY = {
    "EER_EPMRU_PF4_RGC_DPG": "US Gulf Coast conventional regular gasoline spot",
    "EER_EPMRU_PF4_Y35NY_DPG": "NY Harbor conventional regular gasoline spot",
}


def get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))


def eia():
    for sid, name in EIA_WEEKLY.items():
        body = get(f"https://www.eia.gov/dnav/pet/hist_xls/{sid}w.xls")
        (DATA / f"{sid}w.xls").write_bytes(body)
        print("EIA", sid, name, len(body), "bytes")
    for sid, name in EIA_DAILY.items():
        body = get(f"https://www.eia.gov/dnav/pet/hist_xls/{sid}d.xls")
        (DATA / f"{sid}d.xls").write_bytes(body)
        print("EIA", sid, name, len(body), "bytes")


def sec():
    subs = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    (DATA / "sec_submissions.json").write_text(json.dumps(subs))
    blocks = [subs["filings"]["recent"]]
    for f in subs["filings"].get("files", []):
        time.sleep(0.3)
        blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
    rows = []
    for b in blocks:
        for i, form in enumerate(b["form"]):
            rows.append({"form": form, "filing_date": b["filingDate"][i],
                         "accession": b["accessionNumber"][i],
                         "items": b.get("items", [""] * len(b["form"]))[i],
                         "primary": b["primaryDocument"][i],
                         "report_date": b["reportDate"][i]})
    rows.sort(key=lambda r: r["filing_date"])
    (DATA / "filing_list.json").write_text(json.dumps(rows, indent=1))
    index = []
    tenk = [r for r in rows if r["form"] == "10-K"]
    want = [r for r in rows if r["form"] == "8-K" and r["filing_date"] >= "2014-06-01"]
    if tenk:
        want.append(tenk[-1])
    for r in want:
        nodash = r["accession"].replace("-", "")
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{nodash}/"
        if r["form"] == "10-K":
            docs = [r["primary"]]
        else:
            time.sleep(0.25)
            idx = json.loads(get(base + "index.json"))
            docs = [d["name"] for d in idx["directory"]["item"]
                    if d["name"].lower().endswith((".htm", ".html"))
                    and "index" not in d["name"].lower()
                    and not re.match(r"^R\d+\.htm$", d["name"])]
        for d in docs:
            out = REL / f"{r['filing_date']}_{r['form']}_{d}"
            if not out.exists():
                time.sleep(0.25)
                out.write_bytes(get(base + d))
            index.append({**r, "doc": d, "url": base + d, "file": out.name})
            print("SEC", r["filing_date"], r["form"], r["items"], d)
    (DATA / "filing_index.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    eia()
    sec()
