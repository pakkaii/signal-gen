"""Download the data for the PBF Energy test.

1. EIA daily spot prices (keyless .xls history files under
   https://www.eia.gov/dnav/pet/hist_xls/), crude and products by region.
2. PBF's quarterly earnings releases (8-K item 2.02, exhibit 99.1) from SEC
   EDGAR, saved as HTML so build_reported.py can read the margin tables.

Rerunnable: files already saved are skipped for SEC; EIA is always refreshed.
"""
import json
import pathlib
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
REL = DATA / "releases"
DATA.mkdir(exist_ok=True)
REL.mkdir(exist_ok=True)
UA = {"User-Agent": "study-script/1.0 (python urllib)"}

EIA_SERIES = {
    "RWTC": "WTI crude, Cushing",
    "RBRTE": "Brent crude, Europe",
    "EER_EPMRU_PF4_Y35NY_DPG": "NY Harbor conventional gasoline",
    "EER_EPMRU_PF4_RGC_DPG": "US Gulf Coast conventional gasoline",
    "EER_EPMRR_PF4_Y05LA_DPG": "Los Angeles RBOB (CARBOB) gasoline",
    "EER_EPD2DXL0_PF4_Y35NY_DPG": "NY Harbor ULSD",
    "EER_EPD2DXL0_PF4_RGC_DPG": "US Gulf Coast ULSD",
    "EER_EPD2DC_PF4_Y05LA_DPG": "Los Angeles CARB ULSD",
}
CIK = "1534504"


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def eia():
    for sid, name in EIA_SERIES.items():
        url = f"https://www.eia.gov/dnav/pet/hist_xls/{sid}d.xls"
        body = get(url)
        (DATA / f"{sid}d.xls").write_bytes(body)
        print("EIA", sid, name, len(body), "bytes")


def sec():
    subs = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    (DATA / "sec_submissions.json").write_text(json.dumps(subs))
    blocks = [subs["filings"]["recent"]]
    for f in subs["filings"].get("files", []):
        time.sleep(0.3)
        older = json.loads(get("https://data.sec.gov/submissions/" + f["name"]))
        blocks.append(older)
    rows = []
    for b in blocks:
        for i, form in enumerate(b["form"]):
            if form == "8-K" and "2.02" in b["items"][i]:
                rows.append((b["filingDate"][i], b["accessionNumber"][i]))
    rows.sort()
    index = []
    for fdate, acc in rows:
        if fdate < "2014-01-01":
            continue
        nodash = acc.replace("-", "")
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{nodash}/"
        time.sleep(0.3)
        idx = json.loads(get(base + "index.json"))
        docs = [d["name"] for d in idx["directory"]["item"]]
        ex = [d for d in docs if d.lower().endswith((".htm", ".html")) and "99" in d.lower()]
        if not ex:
            # fall back on the filing's full-text submission
            ex = [d for d in docs if d.lower().endswith(".htm") and "index" not in d.lower()]
        for d in ex:
            out = REL / f"{fdate}_{d}"
            if not out.exists():
                time.sleep(0.3)
                out.write_bytes(get(base + d))
            index.append({"filing_date": fdate, "accession": acc, "doc": d,
                          "url": base + d, "file": out.name})
            print("SEC", fdate, d)
    (DATA / "release_index.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    eia()
    sec()
