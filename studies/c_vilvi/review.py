"""Independent review of the Vilvi test. Own code: reads the reports' text and the Commission's spreadsheet, never score.py.
Needs data/review_txt/*.txt (pdftotext -layout of every report). Candidates were listed in review_candidates.md before scoring."""
import csv, datetime as dt, math, pathlib, random, re, sys, warnings
import openpyxl
sys.stdout.reconfigure(encoding="utf-8"); warnings.filterwarnings("ignore")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
def n2(y, q): return 4 * y + q - 1
def nm(t): return f"{t // 4}Q{t % 4 + 1}"
def av(x): x = list(x); return sum(x) / len(x)

# ---------- 1. margins: sales and cost for the year to date from each report, quarter = difference ----------
NUM = re.compile(r"(?<![\d.,/-])[-–−]?\d{1,3}(?:[ .,]\d{3})+(?![\d/])|(?<![\d.,/-])[-–−]?\d{4,6}(?![\d./])")
def nums(l):
    x = [(m.end(), int(re.sub(r"\D", "", m.group()))) for m in NUM.finditer(l)]
    return [(p, v) for p, v in x if not (1990 <= v <= 2030)]
def statement(txt):
    for pg in txt.split("\f"):
        if not (re.search("gross", pg, re.I) and re.search(r"cost\s+(price\s+)?of\s+(sales|goods)", pg, re.I)): continue
        rows = [r for r in map(nums, pg.split("\n")) if r]
        for i in range(len(rows) - 1):
            hit = []
            for p, s in rows[i]:
                for j in range(i + 1, min(i + 4, len(rows))):
                    c = min(rows[j], key=lambda b: abs(b[0] - p))[1]
                    near = [v for r in rows[j:j + 5] for _, v in r]
                    if s > 4000 and .5 * s < c < 1.2 * s and any(abs(abs(s - c) - g) <= 1 for g in near): hit.append((s, c)); break
            if hit: return hit
EYE = {"2009Q1": (34221, 29917), "2016Q1": (16714, 15817), "2019Q1": (27414, 26608)}   # read by the reviewer; the reader took last year's column (gross misprinted, or below 1,000)
YTD = {}
for f in sorted((D / "review_txt").glob("vlp_*.txt")):
    q = f.stem[4:10]
    if f.stem == "vlp_2017Q2": continue                      # a picture; the second file of that quarter is used
    YTD[n2(int(q[:4]), int(q[5]))] = EYE.get(q) or statement(f.read_text(encoding="utf8", errors="replace"))[0]
Q = {t: (v if t % 4 == 0 else (v[0] - YTD[t - 1][0], v[1] - YTD[t - 1][1])) for t, v in YTD.items()}
M = {t: 1 - c / s for t, (s, c) in Q.items()}
theirs = {n2(int(r["quarter"][:4]), int(r["quarter"][5])): r for r in csv.DictReader(open(D / "margins.csv", encoding="utf8")) if r["company"] == "VLP"}
bad = [(nm(t), round(100 * (M[t] - int(r["gross"]) / int(r["sales"])), 3)) for t, r in theirs.items() if Q[t] != (int(r["sales"]), int(r["cost"]))]
print("1. quarters rebuilt by year-to-date differences:", len(Q), "| differing from the study (margin points):", bad)

# ---------- 2. prices ----------
wb = openpyxl.load_workbook(D / "mmo.xlsx", data_only=True)
r = list(wb["Raw Milk Prices"].iter_rows(values_only=True)); h = next(x for x in r if "lt" in x); a, b = h.index("lt"), h.index("lv")
MK = {int(x[0][:4]) * 12 + int(x[0][5:]) - 1: .8 * x[a] + .2 * x[b] for x in r if isinstance(x[0], str) and re.fullmatch(r"\d{4}m\d\d", x[0]) and all(isinstance(x[k], (int, float)) and x[k] > 0 for k in (a, b))}
r = list(wb["Dairy Products Prices"].iter_rows(values_only=True)); h = next(x for x in r if "EDAM" in x)
WK = {}
for x in r:
    if isinstance(x[0], dt.datetime):
        for k in ("EDAM", "GOUDA", "BUTTER", "WHEYPOWDER"):
            if isinstance(x[h.index(k)], (int, float)): WK.setdefault((n2(x[0].year, (x[0].month + 2) // 3), k), []).append(x[h.index(k)])
PR = {}
for t in range(n2(2005, 1), n2(2026, 3) + 1):
    e = (t // 4) * 12 + 3 * (t % 4) + 2                      # last month of the quarter
    PR[t] = dict(ch=(av(WK[t, "EDAM"]) + av(WK[t, "GOUDA"])) / 2, bu=av(WK[t, "BUTTER"]), wh=av(WK[t, "WHEYPOWDER"]), now=av(MK[e - k] for k in range(3)), late=av(MK[e - 1 - k] for k in range(3)))
old = {n2(int(x["quarter"][:4]), int(x["quarter"][5])): x for x in csv.DictReader(open(H / "prices_q.csv", encoding="utf8"))}
print("2. prices: largest relative difference from prices_q.csv: %.1e" % max(abs(PR[t][k] / float(old[t][j]) - 1) for t in PR for k, j in (("ch", "cheese"), ("bu", "butter"), ("wh", "whey"), ("now", "milk"), ("late", "milk_lag"))))

# ---------- 3. forecasts ----------
S0 = n2(2007, 1)
def ch(t, k, s=1, P=None): P = P or PR; return P[t][k] / P[t - s][k]
def ours(t, P=None): return 1 - (1 - M[t - 1]) * .5 * (1 + (.3 + .7 * ch(t, "late", P=P)) / (.5 * ch(t, "ch", P=P) + .25 * ch(t, "bu", P=P) + .05 * ch(t, "wh", P=P) + .2))
def past(t, n): return av(M[t - k] for k in range(1, n + 1) if t - k >= S0)
def seas(t, n=1, least=2):                                   # usual gap to the n quarters before
    g = [M[t - 4 * y] - av(M[t - 4 * y - k] for k in range(1, n + 1)) for y in range(1, 6) if t - 4 * y - n >= S0]
    return av(g) if len(g) >= least else 0.
def slope(xy): return sum(x * y for x, y in xy) / sum(x * x for x, _ in xy) if len(xy) >= 8 else 0.
def learn(t, f): return f(t) * slope([(f(u), M[u] - M[u - 1]) for u in range(S0 + 1, t)])
def L(k, m): return lambda t: math.log(ch(t, "ch")) * m - math.log(ch(t, k))
def plain(base, milk, cheese, w): return 1 - (1 - base) * (1 - w + w * milk / cheese)
def y2(t, n): return av(M[t - 4 * y] for y in range(1, n + 1) if t - 4 * y >= S0)
def vs4(t, k): return PR[t][k] / av(PR[t - j][k] for j in range(1, 5))
last = lambda t: M[t - 1]; ago = lambda t: M[t - 4]
FROZEN0 = {"last quarter": last, "year ago": ago, "half last quarter, half year ago": lambda t: (last(t) + ago(t)) / 2, "last quarter + season": lambda t: last(t) + seas(t),
    "year ago + latest yearly change": lambda t: ago(t) + (M[t - 1] - M[t - 5] if t - 5 >= S0 else 0), "average of 3": lambda t: past(t, 3), "average of 4": lambda t: past(t, 4), "average of 6": lambda t: past(t, 6),
    "half last quarter, half average of 4": lambda t: (last(t) + past(t, 4)) / 2}
FROZEN1 = {"last, half plain change": lambda t: plain(last(t), ch(t, "now"), ch(t, "ch"), .5), "last, whole plain change": lambda t: plain(last(t), ch(t, "now"), ch(t, "ch"), 1),
    "last + 10-kilo gap": lambda t: last(t) + 10 * (PR[t - 1]["now"] / PR[t - 1]["ch"] - PR[t]["now"] / PR[t]["ch"]),
    "last, milk alone": lambda t: 1 - (1 - last(t)) * (.3 + .7 * ch(t, "now")),
    "average of 4, half plain change": lambda t: plain(past(t, 4), vs4(t, "now"), vs4(t, "ch"), .5), "last + learned plain change": lambda t: last(t) + learn(t, L("now", 1)),
    "last + season + learned plain change": lambda t: last(t) + seas(t) + learn(t, L("now", 1)), "last + learned milk change": lambda t: last(t) + learn(t, L("now", 0))}
FROZEN1["last, half milk move"] = lambda t: 1 - (1 - last(t)) * (.65 + .35 * ch(t, "now"))
NEW0 = {"1 average of 3 + season": lambda t: past(t, 3) + seas(t, 3), "2 average of 4 + season": lambda t: past(t, 4) + seas(t, 4), "3 average of 6 + season": lambda t: past(t, 6) + seas(t, 6),
    "4 same quarter, last two years": lambda t: y2(t, 2), "5 same quarter, up to five years": lambda t: y2(t, 5), "6 half last + season, half average of 4 + season": lambda t: (last(t) + seas(t) + past(t, 4) + seas(t, 4)) / 2,
    "7 last + season from one year on": lambda t: last(t) + seas(t, 1, 1), "8 half last + season, half year ago": lambda t: (last(t) + seas(t) + ago(t)) / 2}
c9 = lambda t: plain(last(t), ch(t, "late"), ch(t, "ch"), .5); c16 = lambda t: plain(ago(t), ch(t, "late", 4), ch(t, "ch", 4), .5)
NEW1 = {"9 last, half plain change, milk late": c9, "10 last, whole plain change, milk late": lambda t: plain(last(t), ch(t, "late"), ch(t, "ch"), 1), "11 last, half milk move, late": lambda t: 1 - (1 - last(t)) * (.65 + .35 * ch(t, "late")),
    "12 last + learned plain change, milk late": lambda t: last(t) + learn(t, L("late", 1)), "13 the same + season": lambda t: last(t) + seas(t) + learn(t, L("late", 1)), "14 last + learned milk change, late": lambda t: last(t) + learn(t, L("late", 0)),
    "15 average of 4, half plain change, milk late": lambda t: plain(past(t, 4), vs4(t, "late"), vs4(t, "ch"), .5), "16 year ago, half plain change, milk late": c16, "17 average of 9 and 16": lambda t: (c9(t) + c16(t)) / 2}
MIX = {"18 half last + season, half average of 4": lambda t: (last(t) + seas(t) + past(t, 4)) / 2, "19 last + half season": lambda t: last(t) + seas(t) / 2}
C = [t for t in range(n2(2008, 1), n2(2025, 4) + 1) if not 2020 <= t // 4 <= 2023]
def miss(f, T): return av(100 * abs(f(t) - M[t]) for t in T)
def word(n, w, l8, a, b):
    if n < 12: return "too few quarters to judge"
    if w / n >= .7 and l8 >= 5 and a < b: return "worth building" if (w - 1) / n >= .7 else "build with caution (one win from failing)"
    return "build with caution" if a <= .9 * b and w / n >= .5 else "skip"
def duel(f, T, g=ours):
    w = [abs(g(t) - M[t]) < abs(f(t) - M[t]) - 1e-12 for t in T]; a, b = miss(g, T), miss(f, T)
    return len(T), sum(w), sum(w[-8:]), a, b
def show(tag, F, T, g=ours):
    k = min(F, key=lambda k: miss(F[k], T)); d = duel(F[k], T, g)
    print(f"   {tag:46s} hardest: {k:47s} won {d[1]:2d}/{d[0]}, last 8 {d[2]}, {d[3]:.2f} v {d[4]:.2f} ({100 * (1 - d[3] / d[4]):.0f}% smaller) -> {word(*d)}")
    return k
print(f"\n3. our miss {miss(ours, C):.2f} points over {len(C)} counted quarters")
for tag, F in (("frozen, no prices", FROZEN0), ("frozen, prices (the nine nearest of 17)", FROZEN1), ("REVIEWER'S natural ones, no prices", NEW0), ("REVIEWER'S natural ones, prices", NEW1), ("mixtures, not used", MIX)):
    print(" ", tag)
    for k, f in F.items(): d = duel(f, C); print(f"    {d[4]:5.2f}  won {d[1]:2d}/{d[0]}  last 8 {d[2]}  {word(*d):20s} {k}")
R0 = {**FROZEN0, **NEW0}; R1 = {**R0, **FROZEN1, **NEW1}
print("\n4. verdicts"); show("frozen rivals only", {**FROZEN0, **FROZEN1}, C); h1 = show("SCORE 1, prices allowed", R1, C); h2 = show("SCORE 2, no prices", R0, C)

print("\n5. robustness (hardest rival chosen again on each set)")
E = lambda a, b: [t for t in C if a <= t // 4 <= b]
for h, F, s in ((h1, R1, "score 1"), (h2, R0, "score 2"), ("last quarter + season", {**FROZEN0, **FROZEN1}, "first score")):
    gain = lambda t: abs(F[h](t) - M[t]) - abs(ours(t) - M[t]); top = sorted(C, key=lambda t: -gain(t))
    for tag, T in (("2008 to 2009", E(2008, 2009)), ("2010 to 2019", E(2010, 2019)), ("2010 to 2025", E(2010, 2025)), ("2024 to 2025", E(2024, 2025)), ("without best two " + ", ".join(map(nm, top[:2])), [t for t in C if t not in top[:2]]),
                   ("without 2016Q1 (join of old and new average)", [t for t in C if nm(t) != "2016Q1"]), ("without 2016 to 2019", [t for t in C if not 2016 <= t // 4 <= 2019]), ("without 2016Q2, 2019Q4 (dates)", [t for t in C if nm(t) not in ("2016Q2", "2019Q4")])): show(f"{s}: {tag}", F, T)
    n, w, l8, a, b = duel(F[h], C); print(f"   {s}: one win lost -> {word(n, w - 1, l8 - 1, a, b)}; one win gained -> {word(n, w + 1, min(8, l8 + 1), a, b)}")
    ch1 = {}
    for x in C: ch1.setdefault(word(*duel(F[h], [t for t in C if t != x])), []).append(nm(x))
    print(f"   {s}: any one quarter left out ->", {k: len(v) if len(v) > 5 else v for k, v in ch1.items()})
    g = [100 * gain(t) for t in C]; m = av(g); print(f"   {s}: mean gain {m:.2f} points, standard error {math.sqrt(sum((x - m) ** 2 for x in g) / (len(g) - 1) / len(g)):.2f}")

print("\n6. what if prices in print then differed from today's file? 500 random tries, each price of each quarter moved")
random.seed(1)
for sd in (.01, .02, .03):
    res = {"first score": [], "score 1": [], "score 2": []}; mm = []
    for _ in range(500):
        P = {t: {k: v * (1 + random.gauss(0, sd)) for k, v in d.items()} for t, d in PR.items()}
        g = lambda t: ours(t, P); mm.append(miss(g, C))
        for s, f in (("first score", FROZEN0["last quarter + season"]), ("score 2", R0[h2])): res[s].append(word(*duel(f, C, g)))
        c9p = lambda t: plain(last(t), ch(t, "late", P=P), ch(t, "ch", P=P), .5); res["score 1"].append(word(*duel(c9p, C, g)))
    print(f"   {100 * sd:.0f}% noise: our miss {av(mm):.2f};", {s: {k: v.count(k) for k in sorted(set(v))} for s, v in res.items()}, "(score 1 here: rival 9)")

print("\n7. how fast prices appear: the spreadsheet of 23 December 2026 holds milk to %dm%02d and weekly prices to %s" % (max(MK) // 12, max(MK) % 12 + 1, max(x[0] for x in r if isinstance(x[0], dt.datetime)).date()))
