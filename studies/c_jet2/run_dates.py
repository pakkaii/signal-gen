"""Run date of each CAA Table 03 file and whether Jet2 has a passenger row with a number (the number itself is not printed)."""
import csv, io, pathlib, sys, zipfile
D = pathlib.Path(__file__).resolve().parent / "data" / "caa"
def rows(b): return [[c.strip() for c in r] for r in csv.reader(io.StringIO(b.decode("utf8", "replace")))]
def info(b):
    R = rows(b); H = [h.lower() for h in R[0]]; J = [dict(zip(H, r)) for r in R[1:] if any("JET2" in c.upper() for c in r)]
    J = [r for r in J if "pass" in r.get("type_of_operations", "").lower()]
    ok = len(J) == 1 and J[0]["total_passengers_uplifted"].replace(".", "").isdigit()
    return R[1][0], (J[0]["airline_name"] if J else ""), "yes" if ok else "NO"
if __name__ == "__main__":
    out = []
    for z in sorted(D.glob("20??.zip")):
        Z = zipfile.ZipFile(z)
        for n in sorted(Z.namelist()):
            if n.lower().endswith("03_all_services_table.csv"): out.append((n.split("/")[-2], *info(Z.read(n))))
    for f in sorted(D.glob("20????.csv")): out.append((f.stem, *info(f.read_bytes())))
    with open(D.parent.parent / "run_dates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow("month run_stamp row_name passenger_number_present".split()); w.writerows(sorted(out))
    for r in sorted(out):
        if len(sys.argv) > 1 or r[0].endswith("03") or r[-1] != "yes": print(*r)
