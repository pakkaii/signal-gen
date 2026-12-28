"""Independent review, 28 December 2026. Own code: imports nothing from score.py, count.py or coverage.py.
Reads the raw meter files and the printed figures in data/ (local). Prints averages, wins and grades only, never a single quarter."""
import calendar, csv, datetime as dt, gzip, io, itertools, json, pathlib, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
D = pathlib.Path(__file__).resolve().parent / "data"
THIRTEEN = ["BIG", "BRA", "BOW1"]; SMALL = ["TAY1", "BLYR", "STMY", "WTRN"]; OTHER = ["OMRH", "CHIN", "ICP1", "RYMD", "DKSN"]
QS = [(y, q) for y in (2019, 2024, 2025, 2026) for q in (1, 2, 3, 4) if (y, q) <= (2026, 3)]
def back(t, k): n = t[0] * 4 + t[1] - 1 - k; return n // 4, n % 4 + 1
# 1. meters, straight from the raw files
E, hours = {}, {}
for p in sorted((D / "aeso").glob("vol_*.csv.gz")):
    y, m = int(p.name[4:8]), int(p.name[9:11]); q = (y, (m + 2) // 3)
    if q > (2026, 3): continue
    for r in csv.reader(io.StringIO(gzip.decompress(p.read_bytes()).decode("utf-8"))):
        if len(r) > 3 and r[2] in THIRTEEN + SMALL + OTHER:
            v = [float(x) for x in r[3:] if x.strip() not in ("", "-")]
            E[q, r[2]] = E.get((q, r[2]), 0) + sum(v) / 1000; hours[q, r[2]] = hours.get((q, r[2]), 0) + len(v)
def S(t, codes): return sum(E[t, c] for c in codes)
mq = sorted({q for q, c in E}); saved = {(int(r["quarter"][:4]), int(r["quarter"][5])): r for r in csv.DictReader(open(D / "counted.csv"))}
need = lambda t: 24 * sum(calendar.monthrange(t[0], m)[1] for m in range(3 * t[1] - 2, 3 * t[1] + 1)) + {1: -1, 4: 1}.get(t[1], 0)
print("quarters added up again from the raw files:", len(mq), "| with every hour of all seven codes:", sum(all(hours[t, c] == need(t) for c in THIRTEEN + SMALL) for t in mq))
print("largest difference from counted.csv, GWh: %.4f" % max(abs(S(t, [c]) - float(saved[t][c])) for t in mq for c in THIRTEEN), "| all hydro: %.4f" % max(abs(S(t, THIRTEEN + SMALL + OTHER) - float(saved[t]["ALL"])) for t in mq))
# 2. printed figures
rd = {(int(r["quarter"][:4]), int(r["quarter"][5])): r for r in csv.DictReader(open(D / "reported.csv", encoding="utf-8"))}
P = {t: float(r["dams"]) for t, r in rd.items()}; TOT = {t: float(r["total"]) for t, r in rd.items()}
LTA = {int(r["q"]): float(r["gwh"]) for r in csv.DictReader(open(D / "lta.csv"))}
n = {t: S(t, THIRTEEN) for t in mq}; A = {t: S(t, THIRTEEN + SMALL + OTHER) for t in mq}
def ma(F, x): return 100 * sum(abs(F[t] - P[t]) for t in x) / sum(P[t] for t in x)
def mb(F, x): return 100 * st.mean(abs(F[t] - P[t]) / P[t] for t in x)
def won(F, G, x): return sum(abs(F[t] - P[t]) < abs(G[t] - P[t]) - 1e-9 for t in x)
def word(F, G, x, f):
    w, w8, a, b = won(F, G, x), won(F, G, x[-8:]), f(F, x), f(G, x)
    return "too few" if len(x) < 12 else "worth building" if w >= .7 * len(x) and w8 >= 5 and a < b else "build with caution" if a <= .9 * b and w >= len(x) / 2 else "skip"
def line(nm, F, G, x=QS): print(f"  {nm:62s} {ma(G, x):6.2f}% /{mb(G, x):6.2f}%  we won {won(F, G, x):2d} of {len(x)}, last 8: {won(F, G, x[-8:])} | {word(F, G, x, ma)} / {word(F, G, x, mb)}")
last4 = lambda t: [back(t, k) for k in (1, 2, 3, 4)]
MAIN = {t: n[t] * sum(P[k] for k in last4(t)) / sum(n[k] for k in last4(t)) for t in QS}
ADD = {t: P[back(t, 4)] + A[t] - A[back(t, 4)] for t in QS}; SHARE = {t: A[t] * P[back(t, 4)] / A[back(t, 4)] for t in QS}
def ltf(t): b = back(t, 4); return LTA[t[1]] * P[b] / TOT[b]
LT = {t: ltf(t) * (1 + P[back(t, 1)] / ltf(back(t, 1))) / 2 for t in QS}
print("\nFrozen rule: miss %.2f%% / %.2f%%" % (ma(MAIN, QS), mb(MAIN, QS)))
line("frozen, hardest: year ago + change in Alberta's hydropower", MAIN, ADD); line("frozen, second: Alberta's hydropower x share a year ago", MAIN, SHARE)
line("frozen, hardest without Alberta's total", MAIN, LT); line("year ago", MAIN, {t: P[back(t, 4)] for t in QS})
# 3. rivals added in this review (after the score)
def mix(F, G, w=.5): return {t: w * F[t] + (1 - w) * G[t] for t in QS}
four = {t: A[t] * sum(P[k] for k in last4(t)) / sum(A[k] for k in last4(t)) for t in QS}
print("\nRivals added after the score")
line("half of each of the two hardest", MAIN, mix(ADD, SHARE))
for w in (.2, .3, .4, .6, .7, .8): line(f"  {w:.0%} of the first, rest the second", MAIN, mix(ADD, SHARE, w))
line("Alberta's total x half four-quarter share, half year-ago share", MAIN, mix(four, SHARE)); line("one quarter four-quarter share, rest year-ago share", MAIN, mix(four, SHARE, .25))
line("Alberta's total less the other dams a year ago (same as hardest)", MAIN, {t: A[t] - (A[back(t, 4)] - P[back(t, 4)]) for t in QS})
AV = mix(ADD, SHARE)
print("  leaving out one quarter, against the half-and-half mix:", {f"{k[0]} / {k[1]}": v for k, v in __import__("collections").Counter((word(MAIN, AV, [t for t in QS if t != x], ma), word(MAIN, AV, [t for t in QS if t != x], mb)) for x in QS).items()})
since = [t for t in QS if t[0] >= 2024]
print("  since 2024 (11): ours %.2f%% / %.2f%%, the mix %.2f%% / %.2f%%, won %d" % (ma(MAIN, since), mb(MAIN, since), ma(AV, since), mb(AV, since), won(MAIN, AV, since)))
print("  share of Alberta's hydropower: the 13 dams %.0f%%, the 17 dams %.0f%% (average of the 15 quarters)" % (100 * st.mean(n[t] / A[t] for t in QS), 100 * st.mean((n[t] + S(t, SMALL)) / A[t] for t in QS)))
# 4. the right dams
n17 = {t: n[t] + S(t, SMALL) for t in mq}; RIGHT = {t: n17[t] if t[0] >= 2024 else n[t] for t in QS}
print("\nPlain count of the right dams (13 in 2019, 17 since 2024): found after the score, does not count")
print("  all 15: %.2f%% / %.2f%%; since 2024 (11): %.2f%% / %.2f%%" % (ma(RIGHT, QS), mb(RIGHT, QS), ma(RIGHT, since), mb(RIGHT, since)))
line("against the hardest frozen rival", RIGHT, ADD); line("against the half-and-half mix", RIGHT, AV); line("since 2024 only, against the mix", RIGHT, AV, since)
y23 = [(2023, q) for q in (1, 2, 3, 4)]; print("  the four quarters of 2023: 13 dams miss by %.1f%% on average, 17 dams by less than 0.5%%: %s" % (mb(n, y23), mb(n17, y23) < .5))
ok = [t for t in mq if t[0] >= 2023]; print("  17 dams since 2023, share of quarters within 1%%: %d of %d; 2018 and 2019 with 17: %.1f%% off" % (sum(abs(n17[t] / P[t] - 1) < .01 for t in ok), len(ok), mb(n17, [t for t in mq if t[0] < 2020])))
# 5. fourth quarters of 2018 and 2019
nine = [(y, q) for y in (2018, 2019) for q in (1, 2, 3)]
print("\n2018 and 2019: does the gap to the 13 meters sit in the two whole-year figures and not in the six printed quarters?",
    all(abs(P[t] / n[t] - 1) < .005 for t in nine) and all(sum(P[y, q] for q in (1, 2, 3, 4)) < .995 * sum(n[y, q] for q in (1, 2, 3, 4)) for y in (2018, 2019)))
# 6. figures read again on Quartr in this review: (quarters added up) = printed; documents 409138, 4057693, 4057691, 3934902, 3238083
RD = json.load(open(D / "review_reading.json")); print("\nfigures read again: %d, equal: %d" % (len(RD), sum(abs(sum(P[int(q[:4]), int(q[5])] for q in r["quarters"]) - r["printed"]) < .5 for r in RD)))
# 7. leads
rel = json.load(open(D.parent / "frozen_choices.json", encoding="utf-8"))["release_dates"]
L = sorted((dt.date.fromisoformat(rel[f"{y}Q{q}"]) - (dt.date(y + q // 4, q % 4 * 3 + 1, 1) + dt.timedelta(19))).days for y, q in QS); print("lead from day 20: %d to %d days, middle %d" % (L[0], L[-1], L[7]))
# 8. can a published average be split into single quarters? rank test over every group of quarters whose average is printed
import numpy as np
big = sorted(QS, key=lambda t: -abs(P[t] / P[back(t, 4)] - 1))[:5]
G = [QS, [t for t in QS if t[1] in (2, 3)], [t for t in QS if t[1] in (1, 4)], since, [t for t in QS if t[1] != 4], QS[-8:], [t for t in QS if t not in ((2025, 3), (2026, 3))], big]
M = np.array([[t in g for t in QS] for g in G], float); r0 = np.linalg.matrix_rank(M)
print("single quarters that follow from the printed group averages:", sum(np.linalg.matrix_rank(np.vstack([M, np.eye(15)[i]])) == r0 for i in range(15)))
