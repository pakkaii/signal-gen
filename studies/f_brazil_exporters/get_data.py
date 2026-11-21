"""Download the free data for the pooled Brazilian-exporters deep test.

Steps (run all, or name some:  get_data.py comex cities fx portwatch ):
  cities     Comex Stat, exports by MUNICIPALITY of the exporting company's establishment
             (endpoint /cities, 4-digit heading only) and destination country, monthly kg and US$ FOB.
  comex      Comex Stat, exports by STATE of origin of the product and 8-digit code (endpoint /general),
             by destination for pulp, beef, poultry, pork; by state and customs office (port) for iron ore
             and lithium. Plus the API's last-updated stamp.
  fx         Banco Central do Brasil SGS series 3698 (monthly average US dollar selling rate, PTAX).
  portwatch  IMF PortWatch daily port calls and export tonnes for the Brazilian ports used here.
Comex Stat download code is copied from studies/c_vale/get_data.py. Keyless, no browser headers.
Rerunnable: files on disk are kept, except the latest year and the update stamp.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
FIRST_YEAR, LAST_YEAR = 2012, 2026
API = "https://api-comexstat.mdic.gov.br"

# heading -> what it is (4-digit Harmonised System headings)
HEADINGS = {"4703": "chemical wood pulp (soda or sulphate), not dissolving", "0201": "beef, fresh or chilled",
            "0202": "beef, frozen", "0206": "edible offal", "1602": "prepared or preserved meat",
            "0207": "poultry meat", "0203": "pork", "2601": "iron ore", "2530": "other minerals (spodumene 25309010)"}


def get(url, data=None, headers=None, timeout=240):
    h = dict(UA)
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 5:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == 5:
                raise
        time.sleep(10 * (attempt + 1))


def save(path, b):
    with open(path, "wb") as f:
        f.write(b)


def comex_query(endpoint, name, filt, values, details, years=None):
    for y in years or range(FIRST_YEAR, LAST_YEAR + 1):
        p = os.path.join(DATA, f"{name}_{y}.json")
        if os.path.exists(p) and y != LAST_YEAR:
            continue
        body = {"flow": "export", "monthDetail": True, "period": {"from": f"{y}-01", "to": f"{y}-12"},
                "filters": [{"filter": filt, "values": values}], "details": details,
                "metrics": ["metricKG", "metricFOB"]}
        b = get(f"{API}/{endpoint}", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        assert json.loads(b)["success"], b[:300]
        save(p, b)
        print(name, y, len(b))
        time.sleep(3)


def cities():
    for h in HEADINGS:
        comex_query("cities", f"city_{h}", "heading", [h], ["city", "country", "heading"])


def comex():
    save(os.path.join(DATA, "comex_updated.json"), get(f"{API}/general/dates/updated"))
    for h in ("4703", "0201", "0202", "0207", "0203"):
        comex_query("general", f"state_{h}", "heading", [h], ["state", "country", "ncm"])
    comex_query("general", "state_2601", "heading", ["2601"], ["state", "urf", "ncm"])
    comex_query("general", "state_25309010", "ncm", ["25309010"], ["state", "urf", "ncm"])


def fx():
    save(os.path.join(DATA, "bcb_usd_monthly_3698.json"),
         get("https://api.bcb.gov.br/dados/serie/bcdata.sgs.3698/dados?formato=json"))
    print("BCB monthly dollar rate saved")


PW = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query"


def portwatch_list():
    q = urllib.parse.urlencode({"where": "country='Brazil'", "outFields": "portid,portname", "returnDistinctValues": "true",
                                "returnGeometry": "false", "f": "json"})
    b = get(PW + "?" + q)
    save(os.path.join(DATA, "portwatch_brazil_ports.json"), b)
    return {f["attributes"]["portname"]: f["attributes"]["portid"] for f in json.loads(b).get("features", [])}


# PortWatch port names wanted (filled after reading the port list; see portwatch_brazil_ports.json)
PORT_NAMES = ["Santos", "Paranagu", "Portocel", "Itaqui", "Sao Francisco", "Itaguai", "Rio Grande", "Itaja", "Vila Do Conde",
              "Tubarao", "Vitoria", "Itapoa", "Guaiba"]


def portwatch():
    ports = portwatch_list()
    print(len(ports), "Brazilian ports in PortWatch")
    for name, pid in sorted(ports.items()):
        if not any(w.lower() in name.lower() for w in PORT_NAMES):
            continue
        p = os.path.join(DATA, f"portwatch_{pid}.json")
        feats, off = [], 0
        while True:
            q = urllib.parse.urlencode({"where": f"portid='{pid}'",
                                        "outFields": "date,portid,portname,portcalls,portcalls_container,portcalls_dry_bulk,"
                                                     "portcalls_general_cargo,export,export_container,export_dry_bulk,export_general_cargo",
                                        "orderByFields": "date", "resultOffset": off, "resultRecordCount": 1000,
                                        "returnGeometry": "false", "f": "json"})
            d = json.loads(get(PW + "?" + q))
            fs = d.get("features", [])
            feats += fs
            if not fs or not d.get("exceededTransferLimit"):
                break
            off += len(fs)
            time.sleep(0.5)
        save(p, json.dumps(feats).encode())
        print("PortWatch", name, pid, len(feats), "days")


# ---------------------------------------------------------------- company files (MZ file catalogue)
# The investor sites of these companies are built on the MZ platform; their results pages list files through the
# public catalogue API below (no key). Company ids and category names were read from each site's results page.
MZ = {  # name: (company id, release categories, spreadsheet categories)
    "klabin": ("1c41fa99-efe7-4e72-81dd-5b571f5aa376", ["central_de_resultados_releases_de_resultados"], ["central_de_resultados_dados_excel"]),
    "minerva": ("7f2b381f-831b-4aed-b111-417a5585b53b", ["resultados_trimestrais_press_release_resultados", "resultados_trimestrais_itr_informacoes_trimestrais",
                 "apresentacao-resultados"], ["planilhadefundamentos"]),
    "csnmineracao": ("9e56a180-7ba5-412d-ab60-44ca855d1d3d", ["central-release"], ["guia-modelagem"]),
    "brf": ("4d44a134-36cc-4fea-b520-393c4aceabb2", ["resultados-releases", "resultados-relatorio-administracao"], ["planilha_de_resultados"]),
    "mbrf": ("046e3a67-965a-4246-ac46-a0ca4760b186", ["resultados-relatorio-administracao", "resultados-releases"], ["planilha_de_resultados"]),
}


def mz(only=None):
    for name, (cid, rel, xls) in MZ.items():
        if only and name not in only:
            continue
        metas = []
        for y in range(2012, LAST_YEAR + 1):
            for lang in ("pt_BR",):
                body = {"year": y, "categories": rel + xls, "language": lang, "published": True}
                r = json.loads(get(f"https://apicatalog.mziq.com/filemanager/company/{cid}/filter/categories/year/meta",
                                   data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}))
                metas += r["data"]["document_metas"]
            time.sleep(0.3)
        save(os.path.join(DATA, f"mz_{name}_catalog.json"), json.dumps(metas).encode())
        n = 0
        for d in metas:
            if d.get("internal_name") in xls:
                p = os.path.join(DATA, f"mz_{name}_{d.get('file_year')}Q{d.get('file_quarter')}_{d['file_url'].rstrip('/').split('/')[-1][:8]}.xlsx")
                if not os.path.exists(p):
                    save(p, get(d["file_url"]))
                    time.sleep(0.5)
                n += 1
        print(name, len(metas), "catalogue rows;", n, "spreadsheets")


# ---------------------------------------------------------------- SEC EDGAR (Suzano's 6-K earnings releases)
def text_of(b):
    import re
    t = b.decode("utf-8", "ignore")
    t = re.sub(r"(?is)<img[^>]*>|<script.*?</script>|<style.*?</style>", " ", t)
    t = re.sub(r"(?i)</tr>", " ¶ ", t)                      # keep table rows apart
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"&#160;|&nbsp;|&#xa0;", " ", t)
    return re.sub(r"\s+", " ", t)


def sec(cik="909327", name="suzano", since="2019-04-01", min_size=400000, need=("pulp", "sales volume")):
    """Every large 6-K since `since`; saved as plain text if it mentions the needed words (the quarterly release)."""
    d = os.path.join(DATA, f"sec_{name}")
    os.makedirs(d, exist_ok=True)
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"))
    r = sub["filings"]["recent"]
    rows = [(r["filingDate"][i], r["accessionNumber"][i], r["primaryDocument"][i], r["size"][i]) for i in range(len(r["form"]))
            if r["form"][i] == "6-K" and r["filingDate"][i] >= since and r["size"][i] >= min_size
            and r["primaryDocument"][i].lower().endswith((".htm", ".html"))]
    kept = []
    for date, acc, doc, size in sorted(rows):
        base = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}/"
        done = os.path.join(d, f"{date}_{acc}.done")
        if not os.path.exists(done):
            ix = json.loads(get(base + "index.json"))
            for it in ix["directory"]["item"]:
                n = it["name"]
                if not n.lower().endswith((".htm", ".html")) or "index" in n.lower() or int(it["size"] or 0) < 30000:
                    continue
                t = text_of(get(base + n))
                if all(w in t.lower() for w in need):
                    with open(os.path.join(d, f"{date}_{acc}__{n}.txt"), "w", encoding="utf-8") as f:
                        f.write(base + n + chr(10) + t)
                time.sleep(0.25)
            open(done, "w").close()
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".txt"):
            kept.append(fn)
    save(os.path.join(DATA, f"sec_{name}_kept.json"), json.dumps(kept).encode())
    print(name, len(rows), "large 6-Ks;", len(kept), "kept as text")


if __name__ == "__main__":
    steps = sys.argv[1:] or ["cities", "comex", "fx", "portwatch", "mz", "sec"]
    for s in steps:
        {"cities": cities, "comex": comex, "fx": fx, "portwatch": portwatch, "mz": mz, "sec": sec}[s]()
