"""Download the data for the Sigma Lithium test.

1. Comex Stat (Brazil's foreign-trade statistics, keyless API at api-comexstat.mdic.gov.br):
   monthly exports of the lithium-bearing NCM codes by state of origin of the product, customs
   unit of dispatch (URF, which identifies the port) and 8-digit NCM code, in kg and US$ FOB,
   January 2018 to the latest month. One JSON per year. Codes:
     25309010 Espodumenio (spodumene, the lithium ore concentrate Sigma sells)
     25309090 Outras materias minerais (catch-all; checked in case concentrate is filed here)
     28252010 Oxido de litio, 28252020 Hidroxido de litio, 28369100 Carbonatos de litio
   Plus the 25309010 rows by destination country, the NCM code table and the API's
   "last updated" stamp.
2. SEC EDGAR (keyless): Sigma Lithium Corp (CIK 1848309) filing list, then for every 6-K,
   40-F and 40-F/A filed from January 2023 the filing index and every .htm document in it
   (cover page plus exhibits: press releases, MD&A, financial statements).

Rerunnable: files already on disk are not downloaded again, except the latest Comex Stat year,
the API stamp and the EDGAR filing list.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
EDG = os.path.join(DATA, "edgar")
for d in (DATA, EDG):
    os.makedirs(d, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
CIK = "1848309"
FIRST_YEAR, LAST_YEAR = 2018, 2026
NCMS = ["25309010", "25309090", "28252010", "28252020", "28369100"]


def get(url, data=None, headers=None, timeout=180):
    h = dict(UA)
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise
        except urllib.error.URLError:
            if attempt == 4:
                raise
        time.sleep(5 * (attempt + 1))


def save(path, b):
    with open(path, "wb") as f:
        f.write(b)


def comex_query(body):
    b = get("https://api-comexstat.mdic.gov.br/general", data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"})
    assert json.loads(b)["success"], b[:300]
    return b


def comex():
    save(os.path.join(DATA, "comex_updated.json"),
         get("https://api-comexstat.mdic.gov.br/general/dates/updated"))
    p = os.path.join(DATA, "comex_ncm_table.json")
    if not os.path.exists(p):
        save(p, get("https://api-comexstat.mdic.gov.br/tables/ncm?language=pt"))
    for y in range(FIRST_YEAR, LAST_YEAR + 1):
        for kind, details, ncms in (("port", ["state", "urf", "ncm"], NCMS),
                                    ("country", ["state", "country", "ncm"], ["25309010"])):
            p = os.path.join(DATA, f"comex_lithium_{kind}_{y}.json")
            if os.path.exists(p) and y != LAST_YEAR:
                continue
            body = {"flow": "export", "monthDetail": True,
                    "period": {"from": f"{y}-01", "to": f"{y}-12"},
                    "filters": [{"filter": "ncm", "values": ncms}],
                    "details": details, "metrics": ["metricKG", "metricFOB"]}
            save(p, comex_query(body))
            time.sleep(2)
    print("Comex Stat %d-%d saved" % (FIRST_YEAR, LAST_YEAR))


def edgar():
    sub = get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json")
    save(os.path.join(DATA, "edgar_submissions.json"), sub)
    r = json.loads(sub)["filings"]["recent"]
    rows = [(r["filingDate"][i], r["accessionNumber"][i], r["form"][i], r["primaryDocument"][i])
            for i in range(len(r["form"]))
            if r["form"][i] in ("6-K", "6-K/A", "40-F", "40-F/A") and r["filingDate"][i] >= "2023-01-01"]
    rows.sort()
    with open(os.path.join(DATA, "edgar_list.json"), "w") as f:
        json.dump(rows, f, indent=0)
    n = 0
    for date, acc, form, doc in rows:
        folder = os.path.join(EDG, f"{date}_{acc}")
        os.makedirs(folder, exist_ok=True)
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/"
        ip = os.path.join(folder, "index.json")
        if not os.path.exists(ip):
            save(ip, get(base + "index.json"))
            time.sleep(0.3)
        items = json.load(open(ip))["directory"]["item"]
        for it in items:
            name = it["name"]
            if not name.lower().endswith((".htm", ".html")) or "index" in name.lower():
                continue
            if re.fullmatch(r"R\d+\.htm", name):  # XBRL viewer pages, duplicates of the text
                continue
            p = os.path.join(folder, name)
            if os.path.exists(p):
                continue
            save(p, get(base + name))
            n += 1
            time.sleep(0.3)
    print(len(rows), "filings listed;", n, "documents downloaded this run")


if __name__ == "__main__":
    comex()
    edgar()
