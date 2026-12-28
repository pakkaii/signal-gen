"""After the first score: does the printed line of 2023 on also hold TransAlta's four small Alberta dams (codes TAY1, BLYR, STMY, WTRN)?
Amounts by quarter go to data/ only; the screen gets averages. Also writes data/counted4.csv (13 + 4 dams by quarter)."""
import collections, csv, glob, gzip
import coverage
from score import load, Q, I, COUNTED
S4 = ("TAY1", "BLYR", "STMY", "WTRN"); X = collections.defaultdict(lambda: collections.defaultdict(float))
for f in sorted(glob.glob("data/aeso/vol_*.csv.gz")):
    for day, o, t, c, v in coverage.rows(f): X[day.year * 4 + (day.month - 1) // 3][c] += sum(float(x) for x in v if x.strip() not in ("", "-")) / 1000
C, R, T, L, P = load()
with open("data/counted4.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["quarter", "small4", "gap", *S4])
    for t in sorted(C): w.writerow([Q(t), round(sum(X[t][c] for c in S4), 3), round(R[t] - C[t]["n"], 3), *[round(X[t][c], 3) for c in S4]])
for nm, ts in (("2018 and 2019", [t for t in C if t < I("2020Q1")]), ("2023 on", [t for t in C if t >= I("2023Q1")])):
    a = [abs(C[t]["n"] / R[t] - 1) * 100 for t in ts]; b = [abs((C[t]["n"] + sum(X[t][c] for c in S4)) / R[t] - 1) * 100 for t in ts]
    print(f"{nm}: {len(ts)} quarters, 13 dams miss the printed line by {'about %.0f' % (sum(a) / len(a)) if nm[:4] == '2018' else '%.2f' % (sum(a) / len(a))}% on average; with the four small dams added {'about %.0f' % (sum(b) / len(b)) if nm[:4] == '2018' else '%.2f' % (sum(b) / len(b))}% (all within 1%: {'yes' if max(b) < 1 else 'no'})")
