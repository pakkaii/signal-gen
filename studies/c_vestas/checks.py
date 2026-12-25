"""Checks after the first score (none changes the verdict), and the live forecast for October to December 2026.
Run: python -I -X utf8 checks.py"""
import sys, os, datetime as dt, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as s
F, O, B, G = s.load("vestas"); K = [k for k in sorted(F) if k >= s.key("2014Q1")]
R = {k: s.forecasts(k, F, O, B, G) for k in K}
cnt = [k for k in K if not s.key("2020Q1") <= k <= s.key("2023Q4")]
cor = lambda a, b: st.correlation(a, b)
for t, ks in (("counted", cnt), ("to 2019", [k for k in cnt if k < s.key("2020Q1")]), ("2024 on", [k for k in cnt if k > s.key("2023Q4")]), ("2020-23", [k for k in K if k not in cnt])):
    x = [s.X(k, 4, F, O, B) for k in ks]; y = [F[k]["gm"] - F[k - 4]["gm"] for k in ks]; g = [F[k]["gm"] - R[k][0]["guidance"] for k in ks]
    print(f"{t:8s} n {len(ks)}  link of price signal with margin change on the year {cor(x, y):+.2f}; with guidance's own miss {cor(x, g):+.2f}; guidance too low on average by {100*st.mean(g):+.2f}")
lead = []
for k in cnt:
    y, q = divmod(k, 4); d0 = dt.date(y + (q == 3), [4, 7, 10, 1][q], 1); lead.append((dt.date.fromisoformat(F[k]["rel"]) - d0).days)
print("lead, days: middle", st.median(lead), "range", min(lead), max(lead))
m = lambda n, ks: 100 * st.mean(abs(R[k][0][n] - F[k]["gm"]) for k in ks)
rn = ["last", "year_ago", "last_plus_change", "obvious", "guidance"]
for p in ("2024Q2", "2024Q4"):
    ks = [k for k in cnt if k != s.key(p)]; w = sum(abs(R[k][0]["main"] - F[k]["gm"]) < abs(R[k][0]["guidance"] - F[k]["gm"]) for k in ks)
    print("without", p, "main", round(m("main", ks), 2), "guidance", round(m("guidance", ks), 2), "won", w, "of", len(ks))
print("main against each simple forecast (counted):", {n: (sum(abs(R[k][0]["main"] - F[k]["gm"]) < abs(R[k][0][n] - F[k]["gm"]) for k in cnt), round(m(n, cnt), 2)) for n in rn}, "main", round(m("main", cnt), 2))
f, d = s.forecasts(s.key("2026Q4"), F, O, B, G)
print("LIVE Oct-Dec 2026:", {n: round(100 * v, 1) for n, v in f.items()}, {a: round(b, 3) for a, b in d.items()})
