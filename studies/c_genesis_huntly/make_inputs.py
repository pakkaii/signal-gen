"""Price table for the rivals, and checks of the typed figures. Typed figures stay in data/ (local)."""
import csv, hashlib
from net import DATA, HERE


def price():
    out = {}
    for f in (HERE.parent / "c_meridian_profit/data/price_2013_14.csv", HERE.parent / "c_contact_energy/data/emi/price.csv"):
        for ln in open(f, encoding="utf-8-sig"):
            p = ln.strip().split(",")
            if len(p) >= 5 and p[0][:2] == "01" and p[2] == "NZ":
                out[p[0][6:10] + p[0][3:5]] = float(p[4])
    with open(DATA / "price.csv", "w", newline="") as g:
        w = csv.writer(g); w.writerow(["month", "price"]); w.writerows(sorted(out.items()))
    print("price months", len(out), min(out), max(out))


def check():
    R = {r["quarter"]: r for r in csv.DictReader(open(DATA / "reported.csv", encoding="utf-8"))}
    bad = [q for q, r in R.items() if abs(float(r["value"]) + float(r["renewable"]) - float(r["total"])) > 1.5]
    print("figures", len(R), "thermal + renewable = total, except:", bad or "none")
    def fy(y): return sum(float(R[k]["value"]) for k in ("%dQ3" % (y - 1), "%dQ4" % (y - 1), "%dQ1" % y, "%dQ2" % y))
    printed = {int(r["year"]): float(r["value"]) for r in csv.DictReader(open(DATA / "years.csv"))}
    print("quarters against printed years (difference):", {y: fy(y) - v for y, v in printed.items()})


if __name__ == "__main__":
    price(); check()
    for n in ("reported.csv", "fy2019.csv", "years.csv", "price.csv"):
        if (DATA / n).exists():
            print(hashlib.sha256((DATA / n).read_bytes()).hexdigest(), n)
