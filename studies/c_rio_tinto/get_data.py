"""Downloads for the Rio Tinto deep test (studies/c_rio_tinto).

  .venv/Scripts/python -I studies/c_rio_tinto/get_data.py [portwatch] [sec] [weather]

portwatch  IMF PortWatch daily port data (keyless ArcGIS feature service; attribute "IMF PortWatch"):
           Dampier (port276), Port Walcott (port981, Cape Lambert) and Port Hedland (port955), every
           vessel type, 2019 on. Also saves the service's "last edited" stamp, which is how the
           publication lag is measured on the day of the run.
sec        Rio Tinto plc's 6-K filings on SEC EDGAR (CIK 863064) filed in the weeks when the quarterly
           production report comes out; keeps the ones that are the production report.
weather    Open-Meteo historical archive (keyless, CC-BY 4.0, ERA5 reanalysis): daily maximum wind
           gust and rain at the two ports, 2019 on. A stand-in for cyclone port closures.
One downloader at a time. Each step makes a handful of requests with a pause between them.
"""
import json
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
PW = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/"
PORTS = {"port276": "Dampier", "port981": "Port Walcott", "port955": "Port Hedland"}
CIK = "863064"


def get(url, timeout=180, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404) or k == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if k == tries - 1:
                raise
        time.sleep(5 * (k + 1))


def portwatch():
    out = DATA / "portwatch"
    out.mkdir(exist_ok=True)
    meta = json.loads(get(PW + "Daily_Ports_Data/FeatureServer/0?f=json"))
    stamp = {"downloaded_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime()),
             "service_last_edit_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime(meta["editingInfo"]["dataLastEditDate"] / 1000))}
    for pid, name in PORTS.items():
        feats, off = [], 0
        while True:
            q = urllib.parse.urlencode({"where": f"portid='{pid}'", "outFields": "*", "orderByFields": "date ASC",
                                        "resultOffset": off, "resultRecordCount": 1000, "returnGeometry": "false", "f": "json"})
            dd = json.loads(get(PW + "Daily_Ports_Data/FeatureServer/0/query?" + q))
            fs = dd.get("features", [])
            feats += [f["attributes"] for f in fs]
            if not fs or (len(fs) < 1000 and not dd.get("exceededTransferLimit")):
                break
            off += len(fs)
            time.sleep(1)
        for r in feats:
            if isinstance(r["date"], (int, float)):
                r["date"] = time.strftime("%Y-%m-%d", time.gmtime(r["date"] / 1000))
        (out / f"{pid}.json").write_text(json.dumps(feats))
        stamp[pid + "_newest_day"] = feats[-1]["date"]
        print("PortWatch", pid, name, len(feats), "days", feats[0]["date"], "..", feats[-1]["date"], flush=True)
    (out / "stamp.json").write_text(json.dumps(stamp, indent=1))
    print(stamp)


def sec():
    d = DATA / "sec"
    d.mkdir(exist_ok=True)
    subs = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    blocks = [subs["filings"]["recent"]]
    for f in subs["filings"].get("files", []):
        time.sleep(0.3)
        blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
    rows = sorted({(b["filingDate"][i], b["accessionNumber"][i], b["primaryDocument"][i]) for b in blocks
                   for i, form in enumerate(b["form"]) if form == "6-K" and b["filingDate"][i] >= "2015-01-01"
                   and int(b["filingDate"][i][5:7]) in (1, 4, 7, 10) and 8 <= int(b["filingDate"][i][8:10]) <= 24})
    print("6-K filings in the production-report weeks:", len(rows), flush=True)
    index = []
    for fdate, acc, _ in rows:
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/"
        done = d / f"_done_{acc}.json"
        if done.exists():
            index += json.loads(done.read_text())
            continue
        time.sleep(0.3)
        idx = json.loads(get(base + "index.json"))
        docs = [x["name"] for x in idx["directory"]["item"]
                if x["name"].lower().endswith((".htm", ".html")) and "index" not in x["name"].lower()]
        kept = []
        for doc in docs:
            time.sleep(0.3)
            try:
                body = get(base + doc)
            except urllib.error.HTTPError as e:      # one document the server will not serve: note it and move on
                print("  could not read", base + doc, "HTTP", e.code, flush=True)
                kept.append({"filing_date": fdate, "accession": acc, "doc": doc, "url": base + doc, "file": ""})
                continue
            text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&nbsp;|&#160;", " ", body.decode("utf-8", "replace")))
            if re.search(r"(shipments|sales|production)\s*\(100%\s*basis\)", text) and "Pilbara" in text:
                name = f"{fdate}_{acc}_{doc}"
                (d / name).write_bytes(body)
                kept.append({"filing_date": fdate, "accession": acc, "doc": doc, "url": base + doc, "file": name})
        done.write_text(json.dumps(kept))
        index += kept
        print("SEC", fdate, acc, len(docs), "documents,", len(kept), "kept", flush=True)
    (DATA / "sec_index.json").write_text(json.dumps(index, indent=1))
    print("production-report documents:", len(index))


def weather():
    d = DATA / "weather"
    d.mkdir(exist_ok=True)
    end = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 7 * 86400))
    for name, (lat, lon) in {"dampier": (-20.63, 116.74), "walcott": (-20.61, 117.17)}.items():
        q = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "start_date": "2019-01-01", "end_date": end,
                                    "daily": "wind_gusts_10m_max,wind_speed_10m_max,precipitation_sum", "timezone": "Australia/Perth"})
        (d / f"{name}.json").write_bytes(get("https://archive-api.open-meteo.com/v1/archive?" + q))
        print("Open-Meteo", name, flush=True)
        time.sleep(3)


STEPS = {"portwatch": portwatch, "sec": sec, "weather": weather}
if __name__ == "__main__":
    for name in (sys.argv[1:] or list(STEPS)):
        STEPS[name]()
