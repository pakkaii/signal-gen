"""Condense the downloaded Stats NZ by-port trade files to one monthly table for Tauranga.

Reads  data/statsnz/<year>_HS10_by_Country_by_Port.zip   (monthly CSVs inside)
Writes data/statsnz_tauranga_monthly.csv  with, per month:
    exp_kg, imp_kg            gross weight of exports (incl. re-exports) and imports, kg
    exp_log_kg                gross weight of log exports (HS 4403), kg
    exp_nzd, imp_nzd          value (exports fob, imports vfd), NZD
    status                    Provisional / Final as stated in the file
Also prints every NZ Port name containing 'Tauranga' or 'Metro' so the port choice is visible.
Run: .venv/Scripts/python -I studies/c_port_of_tauranga/build_signals.py
"""
import collections
import csv
import glob
import io
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
PORTS = {"Tauranga Seaport", "Tauranga"}


def num(s):
    s = (s or "").replace(",", "").strip()
    return float(s) if s else 0.0


agg = collections.defaultdict(lambda: collections.defaultdict(float))
status = {}
names = collections.Counter()
for zp in sorted(glob.glob(os.path.join(DATA, "statsnz", "*_HS10_by_Country_by_Port.zip"))):
    z = zipfile.ZipFile(zp)
    for info in z.infolist():
        if not info.filename.lower().endswith(".csv"):
            continue
        kind = "exp" if "Export" in info.filename else "imp"
        with z.open(info) as fh:
            r = csv.reader(io.TextIOWrapper(fh, encoding="utf-8-sig", errors="replace"))
            h = next(r)
            ix = {k: i for i, k in enumerate(h)}
            pi = ix["NZ Port"]
            if kind == "exp":
                wi, vi = ix["Total Gross Weight"], ix["Total Exports ($NZD fob)"]
            else:
                wi, vi = ix["Imports Gross Weight"], ix["Imports ($NZD vfd)"]
            si = ix.get("Status")
            for row in r:
                port = row[pi]
                if "Tauranga" in port or "Metro" in port:
                    names[port] += 1
                if port not in PORTS:
                    continue
                m = row[0]
                a = agg[m]
                a[kind + "_kg"] += num(row[wi])
                a[kind + "_nzd"] += num(row[vi])
                if kind == "exp" and row[1].startswith("4403"):
                    a["exp_log_kg"] += num(row[wi])
                if si is not None:
                    status[m] = row[si]
    print("read", os.path.basename(zp))

print("Port names seen:", dict(names))
out = os.path.join(DATA, "statsnz_tauranga_monthly.csv")
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    cols = ["exp_kg", "imp_kg", "exp_log_kg", "exp_nzd", "imp_nzd"]
    w.writerow(["month"] + cols + ["status"])
    for m in sorted(agg):
        w.writerow([m] + [round(agg[m][c]) for c in cols] + [status.get(m, "")])
print("wrote", out, len(agg), "months")
