"""extra.py: checks made after the first score (nothing here changes the verdict). Prints scores and shares only."""
import csv, datetime as dt, itertools, statistics as st, re, unicodedata
import score as s
from masked import text
C = []
for i in sorted(s.R):
    if not s.REL.get(i) or i - 4 not in s.R: continue
    cut = s.REL[i] - dt.timedelta(days=5)
    if s.tak(s.TK, i, cut) is None or any("2020-01" <= m <= "2023-12" for m in s.months(i)): continue
    f, _ = s.rivals(i, cut, s.R, 0); C.append((i, s.R[i], s.ours(i, cut), f))
av = lambda fn: st.mean(abs(fn(f) / a - 1) * 100 for _, a, _, f in C)
N = list(C[0][3])
print("n", len(C)); best = sorted((av(lambda f: (f[a] + f[b]) / 2), a, b) for a, b in itertools.combinations(N, 2))[:4]
print("best averages of two rivals, picked with hindsight:", [(round(x, 2), a, b) for x, a, b in best])
tri = sorted((av(lambda f: (f[a] + f[b] + f[c]) / 3), a, b, c) for a, b, c in itertools.combinations(N, 3))[:2]; print("of three:", [(round(x[0], 2), *x[1:]) for x in tri])
b2 = [(o["B2"] / a - 1) * 100 for _, a, o, f in C]; print("B2 signed, last 10:", " ".join(f"{x:+.1f}" for x in b2[-10:]), "| within 3%:", sum(abs(x) <= 3 for x in b2), "worst %.1f" % max(map(abs, b2)))
a, b, c = best[0][1:3] + (0,); w = sum(abs(o["M"] / x - 1) < abs((f[a] + f[b]) / 2 / x - 1) for _, x, o, f in C); print("M against that best pair: wins", w)
t = {i: s.tak(s.TK, i, dt.date(2027, 1, 1))[0] for i in s.R if s.tak(s.TK, i, dt.date(2027, 1, 1))}
rat = {i: s.R[i] / t[i] for i in t}
for lo, hi in ((2013, 2015), (2016, 2020), (2022, 2024), (2025, 2027)):
    x = [rat[i] for i in rat if lo <= i // 4 <= hi]; print("revenue per yen of takings without tax, years to Feb", lo, "to", hi, "average %.2f" % st.mean(x), "range %.2f to %.2f" % (min(x), max(x)))
tot = {}
for y in (2014, 2019, 2026):          # share of the group: the total on the first page
    p = unicodedata.normalize("NFKC", text(f"data/tanshin/{y}-4.pdf")); c = s.CUM[4 * y + 3][0]
    m = re.findall(r"外部顧客への売上.*?([\d,]{6,})\s*$", p, re.M)          # last number of the segment table's row, this year's row last
    print("year to Feb", y, "cinema line share of group revenue", "%.0f%%" % (100 * c / float(m[-1].replace(",", ""))) if m else "not read")
print("last eight, revenue per yen of takings against a year before:", " ".join(f"{(rat[i] / rat[i - 4] - 1) * 100:+.1f}%" for i, *_ in C[-8:]))
print("live inputs:", {m: [str(x[0]) for x in s.TK.get(m, [])] for m in s.months(4 * 2027 + 2)}, "base quarter known:", 4 * 2026 + 2 in s.R, "last quarter known:", 4 * 2027 + 1 in s.R)
