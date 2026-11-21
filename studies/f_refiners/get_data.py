"""Downloads for the pooled US refiners deep test (studies/f_refiners).

Run all steps in order, or name some:
  .venv/Scripts/python -I studies/f_refiners/get_data.py [eia] [refcap] [refineries] [sec] [portwatch] [firms] [gdelt]

eia         EIA keyless history files (https://www.eia.gov/dnav/.../hist_xls/): daily spot
            prices, weekly refinery utilisation and crude inputs by PADD (EIA's five regions),
            fuel stocks, natural gas. US government work, public domain.
refcap      EIA Refinery Capacity Report workbooks, 2015 on (capacity of every US refinery by
            owner on 1 January), and the EPA Greenhouse Gas Reporting Program facility table for
            refineries (coordinates). Both keyless, US government work.
refineries  No download: builds refineries.csv and refinery_years.csv from the refcap files.
sec         Earnings releases (8-K item 2.02, all .htm documents) of each refiner from SEC EDGAR
            (keyless; SEC asks for a plain User-Agent and under 10 requests a second).
portwatch   IMF PortWatch: the US port list, then daily tanker calls and estimated tanker
            import/export tonnes for every US port within 40 km of a panel refinery (keyless
            ArcGIS feature service; attribute "IMF PortWatch"). Needs refineries.csv.
firms       NASA FIRMS yearly country archive of VIIRS (Suomi NPP) heat detections for the
            United States, 2012 on (keyless files under /data/country/; NASA data are open,
            cite FIRMS). The current year is not in the keyless archive (it needs a registered
            MAP_KEY) and is not fetched.
gdelt       GDELT DOC 2.0 news-volume timelines for refinery outage stories, per company
            (keyless; heavily rate-limited, the step stops quietly if refused).

Not fetched, on purpose: Texas emission-event reports (www2.tceq.texas.gov answers scripts
with HTTP 401, so it is left alone), EPA RIN prices (dashboard only), Sentinel-5P (needs an
account), EIA's refinery map layer (now needs a token).

Rerunnable: SEC and older FIRMS files already saved are skipped; the rest are refreshed.
"""
import csv
import json
import math
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "study-script/1.0 (python urllib)"}


def get(url, timeout=180, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404) or k == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if k == tries - 1:
                raise
        time.sleep(5 * (k + 1))            # server hiccup (5xx, 429, timeout): wait and retry


# ---------------------------------------------------------------- EIA
# (folder on eia.gov, series id, frequency letter, description)
EIA_SERIES = [
    ("pet", "RWTC", "d", "WTI crude, Cushing, $/bbl"),
    ("pet", "RBRTE", "d", "Brent crude, $/bbl"),
    ("pet", "EER_EPMRU_PF4_Y35NY_DPG", "d", "NY Harbor conventional gasoline, $/gal"),
    ("pet", "EER_EPMRU_PF4_RGC_DPG", "d", "US Gulf Coast conventional gasoline, $/gal"),
    ("pet", "EER_EPMRR_PF4_Y05LA_DPG", "d", "Los Angeles CARBOB gasoline, $/gal"),
    ("pet", "EER_EPD2DXL0_PF4_Y35NY_DPG", "d", "NY Harbor ULSD (diesel), $/gal"),
    ("pet", "EER_EPD2DXL0_PF4_RGC_DPG", "d", "US Gulf Coast ULSD, $/gal"),
    ("pet", "EER_EPD2DC_PF4_Y05LA_DPG", "d", "Los Angeles CARB diesel, $/gal"),
    ("ng", "RNGWHHD", "d", "Henry Hub natural gas, $/MMBtu"),
    ("pet", "W_NA_YUP_R10_PER", "w", "PADD 1 (East Coast) refinery utilisation, %"),
    ("pet", "W_NA_YUP_R20_PER", "w", "PADD 2 (Midwest) refinery utilisation, %"),
    ("pet", "W_NA_YUP_R30_PER", "w", "PADD 3 (Gulf Coast) refinery utilisation, %"),
    ("pet", "W_NA_YUP_R40_PER", "w", "PADD 4 (Rocky Mountain) refinery utilisation, %"),
    ("pet", "W_NA_YUP_R50_PER", "w", "PADD 5 (West Coast) refinery utilisation, %"),
    ("pet", "WCRRIP12", "w", "PADD 1 refiner net input of crude oil, thousand b/d"),
    ("pet", "WCRRIP22", "w", "PADD 2 refiner net input of crude oil, thousand b/d"),
    ("pet", "WCRRIP32", "w", "PADD 3 refiner net input of crude oil, thousand b/d"),
    ("pet", "WCRRIP42", "w", "PADD 4 refiner net input of crude oil, thousand b/d"),
    ("pet", "WCRRIP52", "w", "PADD 5 refiner net input of crude oil, thousand b/d"),
    ("pet", "WGTSTUS1", "w", "US total gasoline stocks, thousand barrels"),
    ("pet", "WDISTUS1", "w", "US distillate stocks, thousand barrels"),
]


def eia():
    d = DATA / "eia"
    d.mkdir(exist_ok=True)
    for folder, sid, freq, name in EIA_SERIES:
        body = get(f"https://www.eia.gov/dnav/{folder}/hist_xls/{sid}{freq}.xls")
        (d / f"{sid}{freq}.xls").write_bytes(body)
        print("EIA", sid, name, len(body), "bytes", flush=True)
        time.sleep(0.5)


# ---------------------------------------------------------------- refineries (EIA capacity + EPA coordinates)
# EIA Refinery Capacity Report corporation names -> (panel ticker, share of capacity counted)
EIA_CORP = {
    "PBF ENERGY CO LLC": ("PBF", 1.0), "VALERO ENERGY CORP": ("VLO", 1.0),
    "MARATHON PETROLEUM CORP": ("MPC", 1.0), "PHILLIPS 66 COMPANY": ("PSX", 1.0),
    "WRB REFINING LP": ("PSX", 0.5),            # Wood River and Borger, 50% joint venture with Cenovus
    "HOLLYFRONTIER CORP": ("DINO", 1.0), "HF SINCLAIR CORP": ("DINO", 1.0),
    "DELEK GROUP LTD": ("DK", 1.0), "DELEK US HOLDINGS INC": ("DK", 1.0), "CVR ENERGY": ("CVI", 1.0),
    "PAR PETROLEUM INC": ("PARR", 1.0), "PAR PACIFIC HOLDINGS": ("PARR", 1.0),
}
STATE_ABBR = {"Alaska": "AK", "Arkansas": "AR", "California": "CA", "Delaware": "DE", "Hawaii": "HI",
              "Illinois": "IL", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Michigan": "MI",
              "Minnesota": "MN", "Montana": "MT", "New Jersey": "NJ", "New Mexico": "NM",
              "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Pennsylvania": "PA",
              "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Washington": "WA", "Wyoming": "WY"}
# words that pick the right EPA facility when a city has several refineries
EPA_WORDS = {"PBF": "PBF|PAULSBORO REFINING|DELAWARE CITY REFINING|TOLEDO REFINING|CHALMETTE REFINING|TORRANCE REFINING|MARTINEZ REFINING",
             "VLO": "VALERO|ULTRAMAR|DIAMOND SHAMROCK|PREMCOR",
             "MPC": "MARATHON|TESORO|ANDEAVOR|WESTERN REFINING|ST. PAUL PARK",
             "PSX": "PHILLIPS 66|WRB|CONOCOPHILLIPS",
             "DINO": "HOLLY|SINCLAIR|NAVAJO|FRONTIER|HF ",
             "DK": "DELEK|ALON|LION OIL",
             "CVI": "CVR|COFFEYVILLE|WYNNEWOOD",
             "PARR": "PAR |U.?S.? OIL|WYOMING REFINING|HAWAII"}


def refcap():
    d = DATA / "refcap"
    d.mkdir(exist_ok=True)
    this = time.gmtime().tm_year % 100
    for y in range(15, this + 1):
        if list(d.glob(f"refcap{y}.*")) and y < this:
            continue
        for url in (f"https://www.eia.gov/petroleum/refinerycapacity/refcap{y}.xlsx",
                    f"https://www.eia.gov/petroleum/refinerycapacity/archive/20{y}/refcap{y}.xlsx",
                    f"https://www.eia.gov/petroleum/refinerycapacity/archive/20{y}/refcap{y}.xls"):
            try:
                (d / f"refcap{y}.{url.rsplit('.', 1)[1]}").write_bytes(get(url))
                print("EIA refinery capacity", 2000 + y, flush=True)
                break
            except urllib.error.HTTPError:
                continue
    for y in range(2014, time.gmtime().tm_year):
        b = get(f"https://data.epa.gov/efservice/ghg.pub_dim_facility/year/equals/{y}/naics_code/equals/324110/JSON")
        if len(json.loads(b)):
            (DATA / f"ghgrp_refineries_{y}.json").write_bytes(b)
            print("EPA GHGRP refinery list", y, flush=True)


def refineries():
    """Write refineries.csv (one row per company and refinery) and refinery_years.csv
    (capacity counted for each company on 1 January of each year).
    Coordinates: the EPA facility in the same state and city; where a city has several
    refineries, the one whose EPA name or parent matches the company. The hand-typed
    refinery_coord_overrides.csv (EPA facility id, or coordinates with a source) settles the rest."""
    import warnings
    import pandas as pd
    warnings.filterwarnings("ignore")
    frames = []
    for f in sorted((DATA / "refcap").glob("refcap*.xls*")):
        x = pd.read_excel(f)
        x = x[x["SUPPLY"].str.startswith("Atmospheric Crude Distillation Capacity (barrels per calendar day)")]
        x = x[x["CORPORATION"].isin(EIA_CORP) & (x["PRODUCT"].str.strip() == "TOTAL OPERABLE CAPACITY")]
        x = x.groupby(["CORPORATION", "STATE_NAME", "SITE", "PADD"], as_index=False)["QUANTITY"].sum()
        x["year"] = 2000 + int(re.search(r"refcap(\d\d)", f.name).group(1))
        frames.append(x)
    a = pd.concat(frames)
    a = a[a["QUANTITY"] > 0]
    a["company"] = a["CORPORATION"].map(lambda c: EIA_CORP[c][0])
    a["capacity_bpcd"] = a["QUANTITY"] * a["CORPORATION"].map(lambda c: EIA_CORP[c][1])
    a["state"] = a["STATE_NAME"].map(STATE_ABBR)
    a["site"] = a["SITE"].str.strip().str.title()
    yrs = a.groupby(["company", "site", "state", "PADD", "year"], as_index=False)["capacity_bpcd"].sum()
    yrs.to_csv(HERE / "refinery_years.csv", index=False)

    g = []
    for f in sorted(DATA.glob("ghgrp_refineries_*.json")):
        g += json.loads(f.read_text())
    g = pd.DataFrame(g)
    g["city_u"] = g["city"].str.upper().str.strip()
    g["label"] = (g["facility_name"] + " " + g["parent_company"].fillna("")).str.upper()
    over = {}
    op = HERE / "refinery_coord_overrides.csv"
    if op.exists():
        with open(op, encoding="utf-8") as fh:
            over = {(r["company"], r["site"], r["state"]): r for r in csv.DictReader(fh)}
    epa_src = "EPA Greenhouse Gas Reporting Program facility table, https://data.epa.gov/efservice/ghg.pub_dim_facility"
    rows = []
    for (co, site, st, padd), grp in yrs.groupby(["company", "site", "state", "PADD"]):
        last = grp.sort_values("year").iloc[-1]
        row = {"company": co, "refinery": f"{site}, {st}", "site": site, "state": st, "padd": padd,
               "capacity_bpcd": int(last["capacity_bpcd"]), "capacity_year": int(last["year"]),
               "first_year_listed": int(grp["year"].min()), "last_year_listed": int(grp["year"].max()),
               "capacity_source": "EIA Refinery Capacity Report (1 January survey), https://www.eia.gov/petroleum/refinerycapacity/",
               "lat": "", "lon": "", "epa_facility_id": "", "epa_name": "", "coord_source": ""}
        key = (co, site, st)
        o = over.get(key, {})
        if o.get("lat"):
            row.update(lat=float(o["lat"]), lon=float(o["lon"]), coord_source=o["source"])
        else:
            c = g[g["state"] == st]
            if o.get("epa_facility_id"):
                c = c[c["facility_id"] == int(o["epa_facility_id"])]
            else:
                c = c[c["city_u"] == site.upper()]
                if c["facility_id"].nunique() > 1:
                    m = c[c["label"].str.contains(EPA_WORDS[co])]
                    c = m if len(m) else c
            if len(c) == 0:
                print("NO COORDINATES:", co, site, st)
            else:
                r = c.sort_values("year").iloc[-1]
                if c["facility_id"].nunique() > 1:
                    print("several EPA facilities, took the latest:", co, site, st, sorted(c["facility_name"].unique())[:4])
                row.update(lat=round(float(r["latitude"]), 5), lon=round(float(r["longitude"]), 5),
                           epa_facility_id=int(r["facility_id"]), epa_name=r["facility_name"], coord_source=epa_src)
        rows.append(row)
    out = pd.DataFrame(rows).sort_values(["company", "padd", "site"])
    out.to_csv(HERE / "refineries.csv", index=False)
    pd.set_option("display.width", 250)
    print(out[["company", "refinery", "padd", "capacity_bpcd", "first_year_listed", "last_year_listed",
               "lat", "lon", "epa_name"]].to_string())


# ---------------------------------------------------------------- SEC EDGAR
# ticker: list of CIKs (a company that changed legal entity has two)
CIKS = {
    "PBF": ["1534504"],
    "VLO": ["1035002"],
    "MPC": ["1510295"],
    "PSX": ["1534701"],
    "DINO": ["48039", "1915657"],      # HollyFrontier, then HF Sinclair from March 2022
    "DK": ["1351541", "1694426"],      # old Delek US Holdings, then the new holding company from July 2017
    "CVI": ["1376139"],
    "PARR": ["821483"],
}
# earnings releases filed without the "results of operations" item (2.02), found by hand: (CIK, date, accession)
EXTRA_FILINGS = {"DK": [("1694426", "2026-08-05", "0001628280-26-052892")],    # Q2 2026, filed under item 9.01 only
                 "PSX": [("1534701", "2024-01-31", "0001534701-24-000030")]}   # Q4 2023, filed under item 9.01 only


def sec():
    for tick, ciks in CIKS.items():
        d = DATA / "sec" / tick
        d.mkdir(parents=True, exist_ok=True)
        index = []
        for cik in ciks:
            subs = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"))
            blocks = [subs["filings"]["recent"]]
            for f in subs["filings"].get("files", []):
                time.sleep(0.3)
                blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
            rows = sorted({(b["filingDate"][i], b["accessionNumber"][i]) for b in blocks
                           for i, form in enumerate(b["form"])
                           if form == "8-K" and "2.02" in b["items"][i] and b["filingDate"][i] >= "2014-10-01"})
            rows = sorted(set(rows) | {(d_, a_) for c_, d_, a_ in EXTRA_FILINGS.get(tick, []) if c_ == cik})
            for fdate, acc in rows:
                base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/"
                done = d / f"_complete_{fdate}.txt"   # written once every document of the filing is saved
                if done.exists():              # already saved: rebuild the index from the files
                    docs = [x.name[len(fdate) + 1:] for x in sorted(d.glob(f"{fdate}_*"))]
                else:
                    time.sleep(0.3)
                    idx = json.loads(get(base + "index.json"))
                    docs = [x["name"] for x in idx["directory"]["item"]
                            if x["name"].lower().endswith((".htm", ".html")) and "index" not in x["name"].lower()]
                    for doc in docs:
                        time.sleep(0.3)
                        (d / f"{fdate}_{doc}").write_bytes(get(base + doc))
                    done.write_text(acc)
                    print("SEC", tick, fdate, len(docs), "documents", flush=True)
                for doc in docs:
                    index.append({"ticker": tick, "filing_date": fdate, "accession": acc, "doc": doc,
                                  "url": base + doc, "file": f"{fdate}_{doc}"})
        (DATA / "sec" / f"{tick}_index.json").write_text(json.dumps(index, indent=1))
        print("SEC", tick, len(index), "documents indexed", flush=True)


# ---------------------------------------------------------------- IMF PortWatch
PW = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/"
PORT_KM = 40


def km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def portwatch():
    q = urllib.parse.urlencode({"where": "ISO3='USA'", "outFields": "portid,portname,lat,lon,vessel_count_tanker",
                                "returnGeometry": "false", "f": "json", "resultRecordCount": 1000})
    ports = [f["attributes"] for f in json.loads(get(PW + "PortWatch_ports_database/FeatureServer/0/query?" + q))["features"]]
    (DATA / "portwatch_us_ports.json").write_text(json.dumps(ports))
    with open(HERE / "refineries.csv", encoding="utf-8") as fh:
        refs = [r for r in csv.DictReader(fh) if r["lat"]]
    links = []
    for r in refs:
        for p in ports:
            dist = km(float(r["lat"]), float(r["lon"]), p["lat"], p["lon"])
            if dist <= PORT_KM and p["vessel_count_tanker"] > 0:
                links.append({"company": r["company"], "refinery": r["refinery"], "portid": p["portid"],
                              "portname": p["portname"], "km": round(dist, 1)})
    with open(HERE / "refinery_ports.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["company", "refinery", "portid", "portname", "km"])
        w.writeheader()
        w.writerows(links)
    wanted = sorted({x["portid"] for x in links})
    print("PortWatch: ports within", PORT_KM, "km of a panel refinery:", len(wanted), flush=True)
    out = DATA / "portwatch"
    out.mkdir(exist_ok=True)
    fields = "date,portid,portname,portcalls_tanker,import_tanker,export_tanker,portcalls"
    for pid in wanted:
        feats, off = [], 0
        while True:
            q = urllib.parse.urlencode({"where": f"portid='{pid}'", "outFields": fields, "orderByFields": "date ASC",
                                        "resultOffset": off, "resultRecordCount": 1000,
                                        "returnGeometry": "false", "f": "json"})
            dd = json.loads(get(PW + "Daily_Ports_Data/FeatureServer/0/query?" + q))
            fs = dd.get("features", [])
            feats += [f["attributes"] for f in fs]
            if not fs or (len(fs) < 1000 and not dd.get("exceededTransferLimit")):
                break
            off += len(fs)
            time.sleep(1)
        for r in feats:
            if isinstance(r.get("date"), (int, float)):
                r["date"] = time.strftime("%Y-%m-%d", time.gmtime(r["date"] / 1000))
        (out / f"{pid}.json").write_text(json.dumps(feats))
        print("PortWatch", pid, feats[0]["portname"] if feats else "", len(feats), "days",
              feats[0]["date"] if feats else "", "..", feats[-1]["date"] if feats else "", flush=True)


# ---------------------------------------------------------------- NASA FIRMS
def firms():
    d = DATA / "firms"
    d.mkdir(exist_ok=True)
    this_year = time.gmtime().tm_year
    for y in range(2012, this_year + 1):
        out = d / f"viirs-snpp_{y}_United_States.csv"
        if out.exists() and y < this_year - 1:
            continue
        url = f"https://firms.modaps.eosdis.nasa.gov/data/country/viirs-snpp/{y}/viirs-snpp_{y}_United_States.csv"
        try:
            out.write_bytes(get(url, 900))
            print("FIRMS", y, out.stat().st_size, "bytes", flush=True)
        except urllib.error.HTTPError as e:
            print("FIRMS", y, "HTTP", e.code, "(year not in the keyless archive)", flush=True)
        time.sleep(2)


# ---------------------------------------------------------------- GDELT
GDELT_NAMES = {"PBF": '"PBF Energy"', "VLO": "Valero", "MPC": '"Marathon Petroleum"', "PSX": '"Phillips 66"',
               "DINO": '(HollyFrontier OR "HF Sinclair")', "DK": '"Delek"', "CVI": '"CVR Energy"',
               "PARR": '"Par Pacific"'}


def gdelt():
    """Daily count of news articles matching '<company> refinery (outage OR fire OR shutdown OR
    flaring)', 2017 on. One request per company, 20 s apart; stops at the first refusal."""
    d = DATA / "gdelt"
    d.mkdir(exist_ok=True)
    end = time.strftime("%Y%m%d000000", time.gmtime())
    for tick, name in GDELT_NAMES.items():
        q = urllib.parse.urlencode({"query": f"{name} refinery (outage OR fire OR shutdown OR flaring)",
                                    "mode": "timelinevolraw", "format": "csv",
                                    "startdatetime": "20170101000000", "enddatetime": end})
        try:
            b = get("https://api.gdeltproject.org/api/v2/doc/doc?" + q, tries=2)
        except urllib.error.HTTPError as e:
            print("GDELT refused the request (HTTP", e.code, "); stopping. Saved so far:", len(list(d.glob("*.csv"))))
            return
        (d / f"{tick}.csv").write_bytes(b)
        print("GDELT", tick, len(b), "bytes", flush=True)
        time.sleep(20)


STEPS = {"eia": eia, "refcap": refcap, "refineries": refineries, "sec": sec, "portwatch": portwatch,
         "firms": firms, "gdelt": gdelt}

if __name__ == "__main__":
    for name in (sys.argv[1:] or list(STEPS)):
        STEPS[name]()
