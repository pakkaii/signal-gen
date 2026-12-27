"""Independent review of the Maxim Power study, 27 December 2026. Own code, written from frozen_choices.json; reads the raw AESO files, not data/hourly.csv.
Needs the local files in data/ (git-ignored). Prints scores and quarterly totals only. Run:  python -X utf8 review.py > out_review.txt"""
import csv, glob, gzip, io, itertools, re, subprocess
from collections import defaultdict
from datetime import date, datetime, timedelta
import numpy as np

OLD = "2018Q3 2018Q4 2019Q1 2019Q2 2019Q3 2019Q4".split()
NEW = "2024Q1 2024Q2 2024Q3 2024Q4 2025Q1 2025Q2 2025Q3 2025Q4 2026Q1 2026Q2 2026Q3".split()
ALL = OLD + NEW; LAST8 = ALL[-8:]
SEEN2 = {"2025Q3", "2026Q3"}; SEEN = SEEN2 | {"2024Q1", "2025Q1", "2025Q4", "2026Q1", "2026Q2"}
def quarter(d): return f"{d.year}Q{(d.month - 1) // 3 + 1}"
def shift(q, n):
    k = int(q[:4]) * 4 + int(q[-1]) - 1 + n; return f"{k // 4}Q{k % 4 + 1}"
def qend(q): y, k = int(q[:4]), int(q[-1]); return date(y + (k == 4), k * 3 % 12 + 1, 1) - timedelta(1)

# ---------------------------------------------------------------- 1. raw files
price = {}
for f in sorted(glob.glob("data/aeso/price_*.csv.gz")):
    for m in re.finditer(r'"(\d\d)/(\d\d)/(\d{4}) (\d\d\*?)","(-?[\d.]+)"', gzip.open(f, "rt", encoding="utf-8").read()):
        k = (date(int(m[3]), int(m[1]), int(m[2])), m[4]); v = float(m[5]); assert price.get(k, v) == v; price[k] = v
out, volprice = {}, {}
for f in sorted(glob.glob("data/aeso/vol_*.csv.gz")):
    day = labels = None
    for line in gzip.open(f, "rt", encoding="utf-8"):
        m = re.match(r'"([A-Z][a-z]+ \d\d, \d{4})\."', line)
        if m: day = datetime.strptime(m[1], "%B %d, %Y").date(); continue
        if '"HRM"' in line or line.startswith('"-","-","-"'):
            r = next(csv.reader([line]))
            if r[0] == "-" and "Hour" in line: labels = [x.replace("Hour", "").strip() for x in r[3:]]; labels = [x.rstrip("*").zfill(2) + ("*" if "*" in x else "") for x in labels]
            elif r[0] == "-": volprice.update({(day, h): float(x) for h, x in zip(labels, r[3:]) if x not in ("", "-")})
            elif r[2] == "HRM":
                assert len(r) - 3 == len(labels), (day, len(r), len(labels))
                for h, x in zip(labels, r[3:]):
                    if x.strip() not in ("", "-"): assert (day, h) not in out; out[(day, h)] = float(x)
Hrs = defaultdict(list)
for (d, h), p in sorted(price.items()):
    if date(2018, 4, 1) <= d < date(2018, 6, 13): continue                      # the plant restarted on 13 June 2018
    Hrs[quarter(d)].append((d, p, out.get((d, h), np.nan)))
D = {q: np.array([x[0] for x in v]) for q, v in Hrs.items()}; P = {q: np.array([x[1] for x in v]) for q, v in Hrs.items()}; M = {q: np.array([x[2] for x in v]) for q, v in Hrs.items()}
C = {r["quarter"]: r for r in csv.DictReader(open("company.csv", encoding="utf-8"))}
def c(q, k): v = C[q][k]; return float(v) if v else None
A = {q: c(q, "revenue_kcad") for q in ALL}
GAS = {(int(r["year"]), int(r["month"])): float(r["cad_per_gj"]) for r in csv.DictReader(open("data/gas.csv"))}
main = {q: float(np.nansum(P[q] * M[q])) / 1000 for q in ALL}

print("1. RAW FILES. quarter, hours expected, priced, metered; meter / printed output - 1; day-saving days")
for q in ALL:
    a, z = date(int(q[:4]), int(q[-1]) * 3 - 2, 1), qend(q); exp = ((z - a).days + 1) * 24 + {"1": -1, "4": 1}.get(q[-1], 0)
    per = defaultdict(int)
    for d in D[q]: per[d] += 1
    print(f"  {q} {exp} {len(P[q])} {np.isfinite(M[q]).sum()}  {(np.nansum(M[q]) / c(q, 'mwh') - 1) * 100:+.3f}%  {[f'{d:%d %b}: {n}' for d, n in per.items() if n != 24] or ''}")
both = set(price) & set(volprice); print(f"  price in the two reports compared in {len(both)} hours, different in {sum(abs(price[k] - volprice[k]) > .011 for k in both)}; negative output hours: {sum(v < 0 for v in out.values())}")

# ---------------------------------------------------------------- 2. rivals, from the frozen file
SIZE = {"2018Q2": 150, "2018Q3": 150, "2018Q4": 150, "2019Q1": 70, "2019Q2": 70, "2019Q3": 80, "2019Q4": 90}
NOYA = {"2018Q3", "2018Q4", "2019Q1", "2019Q2", "2024Q1", "2024Q2", "2024Q3"}
KNOWN = {"2024Q2": (date(2024, 5, 25), date(2024, 6, 10)), "2024Q4": (date(2024, 10, 1), date(2024, 10, 14))}
def floor(q): return "2018Q2" if q[0:4] < "2020" else "2023Q4"
class World:
    """All prices multiplied by keep(q, day): 1 for the frozen rivals, 1 less the published loss charge for the loss step."""
    def __init__(s, net=None, dispatch_net=True):
        s.net = net or {q: np.ones(len(P[q])) for q in P}; s.dn = dispatch_net; s.memo = {}
        s.avg = {q: float(np.mean(P[q] * s.net[q])) for q in s.net}
    def rev(s, q): return c(q, "revenue_kcad") * (91 / 18 if q == "2018Q2" else 1)
    def rule(s, q, L, true, moved):
        k = (q, L, true, moved)
        if k in s.memo: return s.memo[k]
        b = max(shift(q, -1), floor(q)); g = {}
        for m in range(int(q[-1]) * 3 - 2, int(q[-1]) * 3 + 1): g[m] = GAS[(int(q[:4]), m if true or m % 3 else m - 1)]
        gd = np.array([g[d.month] for d in D[q]]); mwh = c(b, "mwh")
        if q >= "2023Q4": cost = c(b, "gas_gj") / mwh * gd + c(b, "carbon_kcad") * 1000 / mwh; size = 300
        else:
            base = np.mean([GAS[(int(b[:4]), m)] for m in range(int(b[-1]) * 3 - 2, int(b[-1]) * 3 + 1)])
            cost = c(b, "fuel_kcad") * 1000 / mwh * (gd / base if moved else np.ones(len(gd))); size = SIZE[q]
        run = P[q] * (s.net[q] if s.dn else 1) > cost
        stop = KNOWN.get(q) or ((date(2025, 10, 1), date(2025, 10, 1) + timedelta(L - 1)) if q == "2025Q4" else None)
        if stop: run &= ~((D[q] >= stop[0]) & (D[q] <= stop[1]))
        s.memo[k] = float(np.sum(size * P[q] * s.net[q] * run)) / 1000 * (91 / 18 if q == "2018Q2" else 1); return s.memo[k]
    def rivals(s, q):
        b = shift(q, -1); y = shift(q, -4) if q not in NOYA else b; a = s.avg; r = {}
        hist = lambda n: [x for x in (shift(q, -i) for i in range(1, n + 1)) if x >= floor(q)]
        r["last"], r["ya"] = s.rev(b), s.rev(y); r["half"] = (r["last"] + r["ya"]) / 2
        yb = shift(q, -5); r["ya_growth"] = r["ya"] * (s.rev(b) / s.rev(yb) if q not in NOYA and b not in NOYA and yb >= floor(q) else 1)
        for n in (3, 4, 6): r[f"avg{n}"] = np.mean([s.rev(x) for x in hist(n)]); r[f"avg{n}_p"] = np.mean([s.rev(x) / a[x] for x in hist(n)]) * a[q]
        r["last_p"], r["ya_p"] = s.rev(b) * a[q] / a[b], s.rev(y) * a[q] / a[y]; r["half_p"] = (r["last_p"] + r["ya_p"]) / 2
        for n, e in (("out", b), ("out_ya", y)): r[n] = c(e, "mwh") / len(P[e]) * len(P[q]) * c(e, "realised") * a[q] / a[e] / 1000
        rules = {}
        for L, t, g in itertools.product((14, 28, 42), (0, 1), (0, 1)):
            n = f"rule{L}{'t' if t else ''}{'g' if g else ''}"; x = s.rule(q, L, t, g); av = c(b, "availability") or 90; f = lambda e: s.rev(e) / s.rule(e, L, t, g)
            rules |= {n: x, n + "_90": .9 * x, n + "_av": av / 100 * x, n + "_last": x * f(b), n + "_ya": x * f(y)} | {f"{n}_avg{k}": x * np.mean([f(e) for e in hist(k)]) for k in (3, 4, 6)}
        base = ["last_p", "avg4_p", "out", "half_p"]
        pairs = {f"{i}+{j}": (r[i] + r[j]) / 2 for i, j in itertools.combinations(base, 2)} | {f"{i}+{j}": (r[i] + rules[j]) / 2 for i in base for j in rules}
        return r | rules | pairs
def m(f, q): return abs(f / A[q] - 1) * 100
def avg(F, T): return float(np.mean([m(F[q], q) for q in T]))
def wins(F, G, T): return int(sum(m(F[q], q) < m(G[q], q) for q in T))
def col(R, k): return {q: R[q][k] for q in ALL}
def hardest(R, T, names=None): return min(names or R[ALL[0]], key=lambda k: avg(col(R, k), T))
def word(F, G, T=ALL, T8=LAST8, flip=0):
    n, w, w8, a, b = len(T), wins(F, G, T) - flip, wins(F, G, T8) - flip, avg(F, T), avg(G, T)
    return "worth building" if w >= .7 * n and w8 >= 5 and a < b else "caution" if a <= .9 * b and w >= n / 2 else "skip"
def line(name, F, G, T=ALL): print(f"  {name:62s} rival {avg(G, T):5.2f}%  ours {avg(F, T):5.2f}%  won {wins(F, G, T):2d} of {len(T)}, last 8: {wins(F, G, LAST8)}  -> {word(F, G)}; one win flipped: {word(F, G, flip=1)}")

W0 = World(); R0 = {q: W0.rivals(q) for q in ALL}
names = list(R0[ALL[0]]); single = [k for k in names if "+" not in k]
h = hardest(R0, ALL); hs = hardest(R0, ALL, single)
print(f"\n2. THE SCORE REBUILT. {len(names)} rivals, {len(single)} of them single; hardest {h}, hardest single {hs}\n  quarter ours, miss, rival miss, won")
for q in ALL: print(f"  {q} {main[q]:7.0f} {(main[q] / A[q] - 1) * 100:+7.2f} {(R0[q][h] / A[q] - 1) * 100:+6.1f} {'yes' if m(main[q], q) < m(R0[q][h], q) else 'no'}")
for n, T in (("all", ALL), ("last 8", LAST8), ("without the 2 lined up", [q for q in ALL if q not in SEEN2]), ("without all 7 seen", [q for q in ALL if q not in SEEN]), ("old", OLD), ("new", NEW)):
    print(f"  {n:24s} ours {avg(main, T):5.2f} rival {avg(col(R0, h), T):5.2f} won {wins(main, col(R0, h), T)} of {len(T)}")

print("\n3. WHICH RIVALS? (frozen rivals, no loss step)")
SENS = ["last", "ya", "avg4", "last_p", "ya_p", "avg4_p", "out", "rule28g_last"]            # written down before scoring them: one plain form of each idea
MIX = SENS + ["avg4_p+rule28g_last", "last_p+rule28g_last"]
line(f"hardest single ({hs})", main, col(R0, hs)); k = hardest(R0, ALL, SENS); line(f"small set a person would name ({k})", main, col(R0, k))
k = hardest(R0, ALL, MIX); line(f"small set plus two plain halves ({k})", main, col(R0, k)); line(f"all {len(names)} ({h})", main, col(R0, h))
ws = [wins(main, col(R0, k), ALL) for k in names]; vs = [word(main, col(R0, k)) for k in names]
near = [k for k in names if avg(col(R0, k), ALL) < 12]
print(f"  words over all {len(names)} rivals one by one: " + ", ".join(f"{w} {vs.count(w)}" for w in sorted(set(vs))) + f"; wins from {min(ws)} to {max(ws)}; the {len(near)} rivals that miss by under 12%: skip against {sum(word(main, col(R0, k)) == 'skip' for k in near)}")
pick = {}
for i, q in enumerate(ALL): pick[q] = R0[q][min(names, key=lambda k: np.mean([m(R0[e][k], e) for e in ALL[:i]]))] if i >= 4 else np.nan
T = ALL[4:]; print(f"  rival chosen before each quarter by past record only (13 quarters): rival {avg(pick, T):.2f}%, ours {avg(main, T):.2f}%, won {wins(main, pick, T)} of {len(T)}")

# ---------------------------------------------------------------- 4. the loss step
txt = lambda f: subprocess.run(["pdftotext", "-raw", f, "-"], capture_output=True).stdout.decode("utf8", "replace")
pc = lambda s: (-1 if "(" in s else 1) * float(re.sub(r"[^\d.]", "", s)) / 100
hrm = lambda f: pc(re.search(r"^HRM H\. R\. Milner.*?(\(?[\d.]+%\)?)\s*$", txt("data/loss/" + f), re.M)[1])
lists = [(date(2018, 1, 1), date(2018, 4, 24), "2018-Loss-Factors-Effective-1-Jan-2018-2018-04-24.pdf"), (date(2019, 1, 1), date(2019, 7, 16), "2019-Loss-Factors-Effective-1-Jan-2019-2020-05-05.pdf"),
         (date(2023, 6, 1), date(2023, 5, 30), "2023-Loss-Factors-Effective-1-Jun-2023-2023-05-30.pdf"), (date(2024, 1, 1), date(2023, 10, 2), "2024-Loss-Factors-Effective-1-Jan-2024-2024-05-17.pdf"),
         (date(2024, 9, 1), date(2024, 8, 30), "2024-Loss-Factors-Effective-1-Sep-2024.pdf"), (date(2025, 1, 1), date(2024, 12, 16), "2025-Loss-Factors-Effective-1-Jan-2025.pdf"), (date(2026, 1, 1), date(2025, 12, 19), "2026-Loss-Factors-Effective-1-Jan-2026-2025-12-16.pdf")]
lists = [(a, b, hrm(f)) for a, b, f in lists]                                      # in force from, first posted (AESO's own page), factor
E = {}
for f in glob.glob("data/loss/*ider-E*.pdf"):
    g = re.search(r"Rider E Calibration Factor Q(\d) (\d{4})\s*(\(?[\d.]+%\)?)", txt(f)); E[f"{g[2]}Q{g[1]}"] = pc(g[3])
def keep(q, today, rider=True):
    f = lambda d: [v for a, b, v in lists if a <= d and b <= today][-1]
    byday = {d: 1 - f(d) - (E[q] if rider else 0) for d in set(D[q])}; return np.array([byday[d] for d in D[q]])
need = [q for q in P if q in E and (q >= "2023Q4" or q < "2020")]
def step_world(rider, dn, printed):
    if not printed: w = World({q: keep(q, date(2030, 1, 1), rider) for q in need}, dn); return {q: w.rivals(q) for q in ALL}
    o = {}
    for q in ALL:                                                                   # only lists posted by the forecast day, 20 days after the quarter
        t = qend(q) + timedelta(20); o[q] = World({e: keep(e, t, rider) for e in need if e <= q}, dn).rivals(q)
    return o
a1 = {q: float(np.nansum(P[q] * M[q] * keep(q, qend(q) + timedelta(20)))) / 1000 for q in ALL}
a1f = {q: float(np.nansum(P[q] * M[q] * keep(q, date(2030, 1, 1)))) / 1000 for q in ALL}
print("\n4. THE LOSS STEP (published yearly factor and quarterly correction). quarter: miss with lists in print on the forecast day; with final lists; gap in thousand dollars")
for q in ALL: print(f"  {q} {(a1[q] / A[q] - 1) * 100:+7.2f} {(a1f[q] / A[q] - 1) * 100:+7.2f} {A[q] - a1f[q]:7.0f}   must-run printed {C[q]['mustrun_kcad'] or '-'}")
print(f"  within 1.2%: {sum(m(a1f[q], q) < 1.2 for q in ALL)} of 17 (in print: {sum(m(a1[q], q) < 1.2 for q in ALL)}); within C$10,000: {sum(abs(A[q] - a1f[q]) < 10.5 for q in ALL)}")
print("\n5. THE FROZEN FORMULA AGAINST RIVALS THAT GET THE LOSS STEP AS A FREE STEP (a published rate; no meter needed)")
RW = {}
for rider, dn, pr in ((1, 1, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (0, 0, 1)):
    R = step_world(rider, dn, pr); RW[(rider, dn, pr)] = R; tag = f"{'factor and correction' if rider else 'factor only'}, {'also' if dn else 'not'} in the run rule, {'in print' if pr else 'final lists'}"
    k = hardest(R, ALL); print(f"  [{tag}]"); line(f"all: {k}", main, col(R, k)); k = hardest(R, ALL, single); line(f"hardest single: {k}", main, col(R, k))
    line("the frozen hardest rival, now with the step", main, col(R, h)); k = hardest(R, ALL, SENS); line(f"small set: {k}", main, col(R, k)); k = hardest(R, ALL, MIX); line(f"small set plus two halves: {k}", main, col(R, k))
R = RW[(1, 1, 1)]; k = hardest(R, ALL); G = col(R, k)
near = sorted(names, key=lambda x: avg(col(R, x), ALL))[:25]; print("  the 25 hardest with the step:", {w: sum(word(main, col(R, x)) == w for x in near) for w in ("worth building", "caution", "skip")}, "wins", sorted(wins(main, col(R, x), ALL) for x in near))
print("  the deciding rival quarter by quarter (its miss, ours):", ", ".join(f"{q} {(G[q] / A[q] - 1) * 100:+.1f}/{(main[q] / A[q] - 1) * 100:+.1f}" for q in ALL))
print("  leave one quarter out (rival chosen again): ", end="")
for x in ALL: T = [q for q in ALL if q != x]; kk = hardest(R, T); print(x, word(main, col(R, kk), T, T[-8:]), wins(main, col(R, kk), T), end="; ")
print("\n  the same on the frozen rivals, chosen again:      ", end="")
for x in ALL: T = [q for q in ALL if q != x]; kk = hardest(R0, T); print(x, word(main, col(R0, kk), T, T[-8:]), wins(main, col(R0, kk), T), end="; ")
print("\n\n6. THE SECOND FORMULA (cannot count) against rivals with the same step")
line(f"with the loss step, all: {k}", a1, G); kk = hardest(R, ALL, single); line(f"with the loss step, hardest single: {kk}", a1, col(R, kk)); kk = hardest(R, LAST8); print(f"  last 8, hardest there {kk}: {avg(col(R, kk), LAST8):.2f}%, ours {avg(a1, LAST8):.2f}%, won {wins(a1, col(R, kk), LAST8)}")
mr = {q: c(shift(q, -1), "mustrun_kcad") or 0 for q in ALL}; print("  quarters where the gap is over C$500,000:", [q for q in ALL if A[q] - a1f[q] > 500], "all with revenue above the sum; gaps under -C$500,000:", [q for q in ALL if A[q] - a1f[q] < -500])

print("\n7. REVISIONS AND NOISE")
import os
same = []
for y, base in ((2026, "../idea_scout/data/scout_B/vol_{:02d}012026.csv"), (2025, "../idea_scout/data/scout_B/q25/vol_{:02d}012025.csv")):
    for mo in (7, 8, 9):
        if os.path.exists(base.format(mo)):
            pickrows = lambda t: [l.strip() for l in t.splitlines() if l.startswith('"') and "Report Date" not in l]
            x, z = pickrows(open(base.format(mo), encoding="utf-8").read()), pickrows(gzip.open(f"data/aeso/vol_{y}_{mo:02d}.csv.gz", "rt", encoding="utf-8").read()); same.append((f"{y}-{mo:02d}", len(x), sum(i != j for i, j in zip(x, z)) + abs(len(x) - len(z))))
print("  meter files saved on 22 December (an earlier scout) against 27 December: month, lines for all plants, lines that differ:", same)
print("  meter now against output printed 36 to 80 days after the quarter: largest gap", f"{max(abs(np.nansum(M[q]) / c(q, 'mwh') - 1) for q in ALL) * 100:.2f}% (2019Q4);", "MWh apart elsewhere at most", round(max(abs(np.nansum(M[q]) - c(q, 'mwh')) for q in ALL if q != "2019Q4"), 1))
for n, GG in (("frozen hardest", col(R0, h)), ("hardest with the loss step", G)):
    flips = {s: wins({q: main[q] * (1 + s / 100) for q in ALL}, GG, ALL) for s in (-2, -1, -.5, .5, 1, 2)}; print(f"  wins if every meter sum were off by the same %, {n}: {flips}")
    d = sorted(ALL, key=lambda q: abs(m(main[q], q) - m(GG[q], q)))[:4]; print("    closest quarters, points between the two misses (+ is a win):", ", ".join(f"{q} {m(GG[q], q) - m(main[q], q):+.2f}" for q in d))
alt = {**A, "2025Q2": 21416.0}; print(f"  April to June 2025: the release's table prints 21,416, the report 21,426 (the half-year total proves the second); our miss {abs(main['2025Q2'] / 21416 - 1) * 100:.2f}% instead of {m(main['2025Q2'], '2025Q2'):.2f}%")
