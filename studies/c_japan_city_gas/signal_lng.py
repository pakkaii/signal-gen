"""Monthly LNG import price (yen per tonne), crude price (dollars per barrel) and yen per dollar, from Japan Customs
(d61ma.csv, imports by month, world) and the European Central Bank. Used by score.py."""
import csv, io, zipfile, pathlib
from collections import defaultdict
HERE = pathlib.Path(__file__).resolve().parent
KL_BBL = 6.2898

def lng():
    """{(year, month): yen per tonne of LNG}, and crude yen per barrel"""
    R = list(csv.reader(io.StringIO((HERE / "data/cus/d61ma.csv").read_bytes().decode("cp932"))))
    h = R[2]; iL = h.index("液化天然ガス"); iC = h.index("原油及び粗油")
    # each item has a quantity column (under the name) and then a value column (thousand yen)
    P, C = {}, {}
    for r in R[7:]:
        if len(r) < 50 or "/" not in r[0]: continue
        y, m = map(int, r[0].split("/"))
        try:
            q, v = float(r[iL]), float(r[iL + 1]); cq, cv = float(r[iC]), float(r[iC + 1])
        except ValueError: continue
        if q > 0: P[y, m] = v * 1000 / q
        if cq > 0: C[y, m] = cv * 1000 / (cq * KL_BBL)
    return P, C

def fx():
    z = zipfile.ZipFile(HERE.parent / "c_revenue_bridge/data/eurofxref-hist-2026-12-23.zip")
    R = list(csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode()))); D = defaultdict(list)
    for r in R:
        y, m, _ = r["Date"].split("-")
        if r["USD"] not in ("", "N/A"): D[int(y), int(m)].append(float(r["JPY"]) / float(r["USD"]))
    return {k: sum(v) / len(v) for k, v in D.items()}

if __name__ == "__main__":
    P, C = lng(); F = fx()
    print(len(P), min(P), max(P))
    for y in range(2012, 2027):
        print(y, "LNG", [round(P.get((y, m), 0) / 1000, 1) for m in range(1, 13)])
    for y in (2013, 2015, 2022, 2026): print(y, "crude $/bbl", [round(C.get((y, m), 0) / F.get((y, m), 1), 1) for m in range(1, 13)], "yen", round(F[y, 3], 1))
