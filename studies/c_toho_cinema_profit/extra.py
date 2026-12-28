"""extra.py: checks made AFTER the first score. Changes nothing in the verdict. Prints no amount in yen."""
import itertools, random, re, statistics as st, sys, unicodedata
import score as s
from masked import text
P, R, K = s.P, s.R, s.K
rows = []
for i in sorted(R):
    if s.REL.get(i) is None or any(j not in P or j not in R for j in (i, i - 1, i - 4)): continue
    cut = s.REL[i] - s.dt.timedelta(days=5)
    if s.tak(s.TK, i, cut) is None or any("2020-01" <= m <= "2023-12" for m in s.months(i)): continue
    f, _ = s.rivals(i, cut); f.update(s.ours(i, cut)); rows.append(dict(i=i, act=P[i], f=f))
avgq = st.mean(r["act"] for r in rows); T2 = [r for r in rows if r["act"] >= .2 * avgq]
d = lambda r, n: abs(r["f"][n] - r["act"]); A = lambda S, n: 100 * st.mean(d(r, n) for r in S) / avgq; O = lambda S, n: 100 * st.mean(d(r, n) / r["act"] for r in S)
OUR = {"M", "S1", "S2", "S3", "B1", "B2", "B3", "B4", "B5", "k30", "k50", "REAL", "_share"}; RIV = [n for n in rows[0]["f"] if n not in OUR]
# 1. the margins Toho prints per quarter (slides of April 2026, years to February 2021-2026) against profit / revenue as read here
pg = [unicodedata.normalize("NFKC", p) for p in text(s.H.parent / "c_toho_cinema_revenue/data/slides/2026-4.pdf").split("\f")][21]
v = re.findall(r"ー|[\d.]+", next(l for l in pg.splitlines() if l.strip().startswith("映画興行")).split("興行")[1])
bad, n = [], 0
for a, x in enumerate(v):
    y, q = 2021 + a // 5, a % 5
    if q == 4: continue
    i = 4 * y + q; m = 100 * P[i] / R[i]; n += 1
    if (x == "ー") != (m < 0) or (x != "ー" and abs(float(x) - m) > .06): bad.append((y, q + 1))
print("1. printed quarterly margins checked:", n, "disagree:", bad)
# 2. close losses, and what a fair coin would do
h = "OS3*k&Y"; lost = [(d(r, "M") - d(r, h)) / avgq * 100 for r in rows if d(r, "M") >= d(r, h)]; won = [(d(r, h) - d(r, "M")) / avgq * 100 for r in rows if d(r, "M") < d(r, h)]
print("2. lost", len(lost), "by (points of the average quarter): middle %.0f, largest %.0f, within 5 points %d | won %d by: middle %.0f, largest %.0f" % (st.median(lost), max(lost), sum(x <= 5 for x in lost), len(won), st.median(won), max(won)))
random.seed(1); D = [(d(r, h) - d(r, "M")) / avgq * 100 for r in rows]; bs = sorted(st.mean(random.choices(D, k=len(D))) for _ in range(10000)); print("   gain in average miss %.1f points; 95%% range from redrawing quarters %.1f to %.1f" % (st.mean(D), bs[250], bs[9750]))
# 3. every version of ours against each measure's hardest
g = lambda n, w, l, a, b: "worth building" if w / n >= .7 and l >= 5 and a < b else "build with caution" if a <= .9 * b and w / n >= .5 else "skip"
for tag, S, X in (("main", rows, A), ("itself", T2, O)):
    hh = min(RIV, key=lambda n: X(S, n)); print("3.", tag, hh, {n: (sum(d(r, n) < d(r, hh) for r in S), sum(d(r, n) < d(r, hh) for r in S[-8:]), round(X(S, n), 1), g(len(S), sum(d(r, n) < d(r, hh) for r in S), sum(d(r, n) < d(r, hh) for r in S[-8:]), X(S, n), X(S, hh))) for n in ("M", "S1", "S3", "B1", "B2", "k30")})
# 4. best half-and-half of any two simple forecasts, picked with hindsight
best = min(((st.mean(abs((r["f"][a] + r["f"][b]) / 2 - r["act"]) for r in rows) / avgq * 100, a, b) for a, b in itertools.combinations(RIV, 2)))
w = [abs((r["f"][best[1]] + r["f"][best[2]]) / 2 - r["act"]) > d(r, "M") for r in rows]; print("4. best pair with hindsight %.1f" % best[0], best[1:], "| our wins", sum(w), "last 8", sum(w[-8:]))
# 5. where our miss comes from: revenue or costs
print("5. miss of M %.1f; with the true revenue %.1f; revenue step alone (0.40 x revenue miss) %.1f" % (A(rows, "M"), A(rows, "REAL"), 100 * st.mean(abs(r["f"]["M"] - r["f"]["REAL"]) for r in rows) / avgq))
for a, b in ((2012, 2020), (2024, 2027)):
    S = [r for r in rows if a <= int(s.months(r["i"])[0][:4]) < b]; print("   signed miss from", a, "M %+.1f, with the true revenue %+.1f" % tuple(100 * st.mean(r["f"][n] - r["act"] for r in S) / avgq for n in ("M", "REAL")))
print("   by season, signed miss of M:", {q: round(100 * st.mean(r["f"]["M"] - r["act"] for r in rows if r["i"] % 4 == a) / avgq, 1) for a, q in enumerate(("Mar-May", "Jun-Aug", "Sep-Nov", "Dec-Feb"))})
big = sorted(rows, key=lambda r: -d(r, "M"))[:6]; print("   largest misses (M, with true revenue, S1, S3):", [(s.name(r["i"])[:7], *(round(100 * (r["f"][n] - r["act"]) / avgq) for n in ("M", "REAL", "S1", "S3"))) for r in big])
# 6. usual moves, size of extremes
print("6. usual change on the year: %.0f%% of the average quarter; standard spread of the quarters %.0f%%; middle margin %.0f%%" % (100 * st.median(abs(r["act"] - P[r["i"] - 4]) for r in rows) / avgq, 100 * st.pstdev(r["act"] for r in rows) / avgq, 100 * st.median(r["act"] / R[r["i"]] for r in rows)))
up = lambda n: sum((r["f"][n] > P[r["i"] - 4]) == (r["act"] > P[r["i"] - 4]) for r in rows); print("   direction on the year right: M", up("M"), "| S3", up("S3"), "|", h, up(h), "of", len(rows), "; last 8: M", sum((r["f"]["M"] > P[r["i"] - 4]) == (r["act"] > P[r["i"] - 4]) for r in rows[-8:]))
hh = lambda n: sum((r["f"]["M"] > r["f"][h]) == (r["act"] > r["f"][h]) for r in rows); print("   right side of the hardest simple forecast:", hh(0))
