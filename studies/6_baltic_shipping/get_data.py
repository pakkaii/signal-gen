"""Download IMF PortWatch daily port data for Skoldvik (Neste's Porvoo refinery port).

Source: IMF PortWatch (keyless ArcGIS feature services). Attribute: PortWatch.
Run:  .venv/Scripts/python -I studies/6_baltic_shipping/get_data.py
"""
import csv
import json
import os
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)

BASE = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services"
PORTS_DB = BASE + "/PortWatch_ports_database/FeatureServer/0/query"
DAILY = BASE + "/Daily_Ports_Data/FeatureServer/0/query"
UA = {"User-Agent": "signal-generator-study/0.1 (python urllib)"}


def get_json(url, params):
    full = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(full, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


# 1. Finnish ports list (to confirm PortWatch's name and id for Neste's port)
fin = get_json(PORTS_DB, {"where": "country='Finland'", "outFields": "*",
                          "returnGeometry": "false", "f": "json"})
rows = [f["attributes"] for f in fin["features"]]
with open(os.path.join(DATA, "ports_finland.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
port = [r for r in rows if r["portname"] in ("Skoldvik", "Porvoo", "Sköldvik")]
print("Neste port in PortWatch:", [(p["portid"], p["portname"]) for p in port])
portid = port[0]["portid"]

# 2. Daily port calls for that port, all dates (paged, 1000 rows per call)
out, offset = [], 0
while True:
    js = get_json(DAILY, {"where": f"portid='{portid}'", "outFields": "*",
                          "orderByFields": "date ASC", "resultOffset": offset,
                          "resultRecordCount": 1000, "returnGeometry": "false",
                          "f": "json"})
    feats = js.get("features", [])
    out += [f["attributes"] for f in feats]
    if len(feats) < 1000 and not js.get("exceededTransferLimit"):
        break
    offset += len(feats)
    time.sleep(1)

for r in out:  # ArcGIS dates are epoch milliseconds
    if isinstance(r.get("date"), (int, float)):
        r["date"] = time.strftime("%Y-%m-%d", time.gmtime(r["date"] / 1000))
path = os.path.join(DATA, f"daily_{portid}_skoldvik.csv")
with open(path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
print(f"Saved {len(out)} daily rows to {path}: {out[0]['date']} .. {out[-1]['date']}")
