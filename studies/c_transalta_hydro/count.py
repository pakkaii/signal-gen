"""Adds up AESO's hourly metered output into data/daily.csv (date, group, MWh) and data/counted.csv (GWh by quarter), both kept local.
Groups: BIG, BRA, BOW1 (the 13 dams) and ALL (every hydro code we know in Alberta). Also data/price.csv, the average pool price by quarter.
Prints checks only: months, hours, quarters complete. No amount of power is printed."""
import calendar, collections, csv, glob, gzip, re
from coverage import rows, SEL
D, H = collections.defaultdict(float), collections.Counter()
F = [f for f in sorted(glob.glob("data/aeso/vol_*.csv.gz")) if "vol_2017" not in f]
for f in F:
    for day, o, t, c, v in rows(f):
        for x in v:
            if x.strip() in ("", "-"): continue
            D[(day, c)] += float(x); H[(day, c)] += 1
days = sorted({d for d, c in D}); NAMED = ("BIG", "BRA", "BOW1")
with open("data/daily.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["date", "BIG", "BRA", "BOW1", "ALL"])
    for d in days: w.writerow([d.isoformat()] + [round(D[(d, c)], 3) for c in NAMED] + [round(sum(D[(d, c)] for c in SEL), 3)])
q = lambda d: f"{d.year}Q{(d.month + 2) // 3}"
Qs = collections.defaultdict(lambda: [0.0] * 7); n = collections.Counter(); hrs = collections.Counter()
for d in days:
    r = Qs[q(d)]; n[q(d)] += 1; named = sum(D[(d, c)] for c in NAMED)
    for i, c in enumerate(NAMED): r[i] += D[(d, c)] / 1000; hrs[(q(d), c)] += H[(d, c)]
    r[3] += sum(D[(d, c)] for c in SEL) / 1000; r[4 + (d.month - 1) % 3] += named / 1000
out = []
for k in sorted(Qs):
    y, z = int(k[:4]), int(k[5]); need = sum(calendar.monthrange(y, m)[1] for m in range(3 * z - 2, 3 * z + 1)); h = need * 24 + {1: -1, 4: 1}.get(z, 0)
    ok = n[k] == need and all(hrs[(k, c)] == h for c in NAMED); print(k, "days", n[k], "of", need, "complete" if ok else "NOT COMPLETE")
    if ok: out.append([k] + [round(x, 4) for x in Qs[k]])
with open("data/counted.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["quarter", "BIG", "BRA", "BOW1", "ALL", "m1", "m2", "m3"]); w.writerows(out)
P = collections.defaultdict(list)
for f in sorted(glob.glob("../c_maxim_power/data/aeso/price_*.csv.gz")):
    for r in csv.reader(gzip.open(f, "rt", encoding="utf-8")):
        m = re.match(r"(\d\d)/(\d\d)/(\d{4}) (\d\d\*?)$", r[0]) if r else None
        if m and r[1] not in ("", "-"): P[f"{m[3]}Q{(int(m[1]) + 2) // 3}"].append(float(r[1]))
with open("data/price.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["quarter", "price", "hours"]); [w.writerow([k, round(sum(v) / len(v), 4), len(v)]) for k, v in sorted(P.items())]
print("price quarters", len(P))
