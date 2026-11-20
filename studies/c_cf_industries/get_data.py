"""Download the data for the CF Industries test.

1. World Bank Pink Sheet monthly prices (CMO-Historical-Data-Monthly.xlsx):
   urea and US natural gas.
2. CF's quarterly earnings releases (8-K item 2.02, exhibit 99) from SEC EDGAR.

Rerunnable: SEC files already saved are skipped; the Pink Sheet is refreshed.
"""
import json
import pathlib
import re
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
REL = DATA / "releases"
DATA.mkdir(exist_ok=True)
REL.mkdir(exist_ok=True)
UA = {"User-Agent": "study-script/1.0 (python urllib)"}
CIK = "1324404"
PINK_PAGE = "https://www.worldbank.org/en/research/commodity-markets"
PINK_FALLBACK = ("https://thedocs.worldbank.org/en/doc/18675f1d1639c7a34d463f59263ba0a2-"
                 "0050012025/related/CMO-Historical-Data-Monthly.xlsx")


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def pink():
    url = PINK_FALLBACK
    try:
        page = get(PINK_PAGE).decode("utf-8", "ignore")
        links = re.findall(r'https://thedocs\.worldbank\.org[^"]*CMO-Historical-Data-Monthly\.xlsx', page)
        if links:
            url = links[0]
    except Exception as e:
        print("could not read Pink Sheet page:", e)
    body = get(url)
    (DATA / "CMO-Historical-Data-Monthly.xlsx").write_bytes(body)
    (DATA / "pink_sheet_url.txt").write_text(url)
    print("Pink Sheet", url, len(body), "bytes")


def sec():
    subs = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    blocks = [subs["filings"]["recent"]]
    for f in subs["filings"].get("files", []):
        time.sleep(0.3)
        blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
    rows = sorted({(b["filingDate"][i], b["accessionNumber"][i])
                   for b in blocks for i, form in enumerate(b["form"])
                   if form == "8-K" and "2.02" in b["items"][i]})
    index = []
    for fdate, acc in rows:
        if fdate < "2014-01-01":
            continue
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/"
        time.sleep(0.3)
        idx = json.loads(get(base + "index.json"))
        docs = [d["name"] for d in idx["directory"]["item"]]
        ex = [d for d in docs if d.lower().endswith((".htm", ".html")) and "99" in d.lower()]
        if not ex:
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
    pink()
    sec()
