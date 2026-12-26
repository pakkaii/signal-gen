"""Adds up the CAA's monthly Jet2 passengers (Table 03, All Services, passenger operations) from the local files.
Writes signal.csv: our own sums per window and the latest run date of the files used. Needs no company figure."""
import csv, datetime as dt, io, pathlib, re, zipfile
H = pathlib.Path(__file__).resolve().parent; D = H / "data" / "caa"
def day(s):
    s = s.strip()
    m = re.match(r"(\d\d)-(\w{3})-(\d{4})", s)
    if m: return dt.datetime.strptime(m[0], "%d-%b-%Y").date()
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s); return dt.date(int(m[3]), int(m[1]), int(m[2]))      # month first, as in 6/29/2017
def read(b):
    R = [[c.strip() for c in r] for r in csv.reader(io.StringIO(b.decode("utf8", "replace")))]; H_ = [h.lower() for h in R[0]]
    J = [r for r in (dict(zip(H_, x)) for x in R[1:]) if r.get("airline_name", "").upper().startswith("JET2") and "pass" in r["type_of_operations"].lower()]
    assert len(J) == 1, J
    return int(float(J[0]["total_passengers_uplifted"])), day(R[1][0]), J[0]["reporting_period"]
M = {}
for z in D.glob("20??.zip"):
    Z = zipfile.ZipFile(z)
    for n in Z.namelist():
        if n.lower().endswith("03_all_services_table.csv"): v, d, p = read(Z.read(n)); M[p] = (v, d)
for f in D.glob("20????.csv"):
    if b"JET2" not in f.read_bytes().upper(): print("no Jet2 row", f.stem); continue
    v, d, p = read(f.read_bytes()); assert p == f.stem, (p, f); M[p] = (v, d)
W = {"oct_mar": [(-1, 10), (-1, 11), (-1, 12), (0, 1), (0, 2), (0, 3)], "oct_feb": [(-1, 10), (-1, 11), (-1, 12), (0, 1), (0, 2)],
     "jan_mar": [(0, 1), (0, 2), (0, 3)], "mar": [(0, 3)], "apr_sep": [(-1, m) for m in range(4, 10)]}
if __name__ == "__main__":
    with open(H / "signal.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow("half_ending_march window passengers latest_run_date".split())
        for y in range(2008, 2027):
            gone = [f"{y + a}{m:02d}" for a, m in W["oct_mar"] if f"{y + a}{m:02d}" not in M]
            if gone: print("half left out, no Jet2 row in", y, gone); continue
            for k, ms in W.items():
                ks = [f"{y + a}{m:02d}" for a, m in ms]; miss = [x for x in ks if x not in M]
                if miss: print("missing", y, k, miss); continue
                w.writerow([y, k, sum(M[x][0] for x in ks), max(M[x][1] for x in ks)])
