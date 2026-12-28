"""Average Hong Kong dollars per yuan over a run of days, from the ECB's daily rates (file saved by an earlier study)."""
import csv, datetime as dt, io, pathlib, zipfile
Z = pathlib.Path(__file__).resolve().parent.parent / "c_largo" / "data" / "eurofxref-hist-2026-12-23.zip"
with zipfile.ZipFile(Z) as z:
    R = {dt.date.fromisoformat(r["Date"]): float(r["HKD"]) / float(r["CNY"]) for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf8")) if r["CNY"].strip() not in ("", "N/A")}
def avg(a, b):
    v = [x for d, x in R.items() if a <= d <= b]
    return sum(v) / len(v)
