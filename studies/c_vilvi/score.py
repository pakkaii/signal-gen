"""Scores the Vilvi and Pieno zvaigzdes margin forecasts. Rules: frozen_choices.json. Fixed before any reported margin was listed.
Reads prices_q.csv and data/margins.csv (company, quarter, sales, cost, gross, release_date). Usage: score.py [margins file]"""
import csv, math, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
P = {r["quarter"]: {k: float(v) for k, v in r.items() if k != "quarter"} for r in csv.DictReader(open(H / "prices_q.csv", encoding="utf-8"))}
MF = sys.argv[1] if len(sys.argv) > 1 else H / "data/margins.csv"
W = 0.70                                              # milk's share of cost of sales
MIX = {"VLP": dict(cheese=.50, butter=.25, whey=.05, fresh=.20),   # sales weights
       "PZV": dict(cheese=.15, smp=.05, fresh=.80)}
SEEN = {"VLP": {"2024Q1"}, "PZV": set()}
def lab(i): return f"{i // 4}Q{i % 4 + 1}"
def idx(s): return int(s[:4]) * 4 + int(s[5]) - 1
def mean(x):
    x = list(x)
    return None if not x or any(v is None for v in x) else sum(x) / len(x)

def make(co, M):
    """returns forecast functions name -> f(i); M: dict index -> margin (share of sales)."""
    g = M.get
    def pr(i, k): return P[lab(i)][k]
    def rat(i, j, k): return pr(i, k) / pr(j, k)
    def prod(i, j, mix):                               # change of selling prices from quarter j to i, fresh held flat
        return sum(s * (1 if k == "fresh" else rat(i, j, k)) for k, s in mix.items())
    def move(m, i, j, mix, milk="milk_lag", w=W):      # margin m of quarter j carried to quarter i
        return None if m is None else 1 - (1 - m) * (1 - w + w * rat(i, j, milk)) / prod(i, j, mix)
    mix = MIX[co]; tot = 1 - mix["fresh"]
    nofresh = {k: v / tot for k, v in mix.items() if k != "fresh"}
    onlych = {"cheese": tot, "fresh": mix["fresh"]}
    def last(i): return g(i - 1)
    def yago(i): return g(i - 4)
    def avg(i, n):
        v = [g(i - k) for k in range(1, n + 1)]
        v = [x for x in v if x is not None] if i - n < idx("2007Q1") else v     # early quarters: as many as there are
        return mean(v)
    def season(i):                                     # usual step from the quarter before, last five years, at least two
        s = [g(i - 4 * y) - g(i - 4 * y - 1) for y in range(1, 6) if g(i - 4 * y) is not None and g(i - 4 * y - 1) is not None]
        return sum(s) / len(s) if len(s) >= 2 else 0.0
    def plus(a, b): return None if a is None or b is None else a + b
    def lr(i): return math.log(pr(i, "cheese") / pr(i, "milk"))
    def lk(i): return math.log(pr(i, "milk"))
    def lr4(i): return lr(i) - sum(lr(i - k) for k in range(1, 5)) / 4
    def slope(pairs):
        pairs = [(x, y) for x, y in pairs if y is not None]
        return sum(x * y for x, y in pairs) / sum(x * x for x, y in pairs) if len(pairs) >= 8 else 0.0
    def d(a, b): return None if a is None or b is None else a - b
    first = idx("2007Q1")
    def b1(i, f=lr): return slope([(f(t) - f(t - 1), d(g(t), g(t - 1))) for t in range(first + 1, i)])
    def b4(i): return slope([(lr(t) - lr(t - 4), d(g(t), g(t - 4))) for t in range(first + 4, i)])
    def ba(i): return slope([(lr4(t), d(g(t), mean(g(t - k) for k in range(1, 5)))) for t in range(first + 4, i)])
    full = {"cheese": 1.0}
    plain1 = lambda i: move(g(i - 1), i, i - 1, full, "milk", 1.0)
    plain4 = lambda i: move(g(i - 4), i, i - 4, full, "milk", 1.0)
    def plaina(i):
        m = avg(i, 4)
        if m is None: return None
        k = pr(i, "milk") / mean(pr(i - j, "milk") for j in range(1, 5)); c = pr(i, "cheese") / mean(pr(i - j, "cheese") for j in range(1, 5))
        return 1 - (1 - m) * k / c
    def gap(i): return 1 - 10 * pr(i, "milk") / pr(i, "cheese")      # 10 kg of milk to a kilo of cheese
    fit1 = lambda i: plus(g(i - 1), b1(i) * (lr(i) - lr(i - 1)))
    fit4 = lambda i: plus(g(i - 4), b4(i) * (lr(i) - lr(i - 4)))
    fullmove = lambda i: move(g(i - 1), i, i - 1, mix)
    def half(f): return lambda i: mean([f(i), g(i - 1)])      # only half of the computed move is believed
    main = half(fullmove)
    def share(i):                                      # side 3: share of the move learned from earlier quarters
        return slope([(fullmove(t) - g(t - 1), d(g(t), g(t - 1))) for t in range(first + 1, i) if g(t - 1) is not None])
    def s_avg(i):
        m = avg(i, 4)
        if m is None: return None
        def r(k): return pr(i, k) / mean(pr(i - j, k) for j in range(1, 5))
        return 1 - (1 - m) * (1 - W + W * r("milk_lag")) / sum(s * (1 if k == "fresh" else r(k)) for k, s in mix.items())
    noprice = {
        "last quarter": last, "year ago": yago, "half last quarter, half year ago": lambda i: mean([last(i), yago(i)]),
        "last quarter + usual season": lambda i: plus(last(i), season(i)),
        "year ago + latest yearly change": lambda i: yago(i) if i < idx("2008Q2") else plus(yago(i), d(g(i - 1), g(i - 5))),
        "average of last 3": lambda i: avg(i, 3), "average of last 4": lambda i: avg(i, 4), "average of last 6": lambda i: avg(i, 6),
        "half last quarter, half average of last 4": lambda i: mean([last(i), avg(i, 4)])}
    price = {
        "last quarter x plain cheese-to-milk change": plain1,
        "last quarter x half the plain change": lambda i: mean([plain1(i), last(i)]),
        "last quarter + change in the 10-kilo gap": lambda i: plus(last(i), gap(i) - gap(i - 1)),
        "last quarter, milk price alone": lambda i: move(last(i), i, i - 1, {"fresh": 1.0}, "milk"),
        "last quarter, half the milk move": half(lambda i: move(last(i), i, i - 1, {"fresh": 1.0}, "milk")),
        "last quarter, milk price alone, a month late": lambda i: move(last(i), i, i - 1, {"fresh": 1.0}, "milk_lag"),
        "last quarter, cheese price alone": lambda i: move(last(i), i, i - 1, full, "milk", 0.0),
        "year ago x plain cheese-to-milk change": plain4,
        "average of the two plain ones": lambda i: mean([plain1(i), plain4(i)]),
        "average of last 4 x plain change": plaina,
        "average of last 4 x half the plain change": lambda i: mean([plaina(i), avg(i, 4)]),
        "last quarter + fitted cheese-to-milk change": fit1,
        "last quarter + season + fitted change": lambda i: plus(fit1(i), season(i)),
        "last quarter + fitted milk change": lambda i: plus(last(i), b1(i, lk) * (lk(i) - lk(i - 1))),
        "year ago + fitted cheese-to-milk change": fit4,
        "average of the two fitted ones": lambda i: mean([fit1(i), fit4(i)]),
        "average of last 4 + fitted change": lambda i: plus(avg(i, 4), ba(i) * lr4(i))}
    shorter = {
        "the whole move, not half": fullmove,
        "milk not a month late": half(lambda i: move(last(i), i, i - 1, mix, "milk")),
        "fresh goods not held flat": half(lambda i: move(last(i), i, i - 1, nofresh)),
        "cheese only, no butter or powder": half(lambda i: move(last(i), i, i - 1, onlych)),
        "all cost is milk": half(lambda i: move(last(i), i, i - 1, mix, w=1.0)),
        "Lithuanian milk only": half(lambda i: move(last(i), i, i - 1, mix, "milk_lt_lag")),
        "product prices left out": half(lambda i: move(last(i), i, i - 1, {"fresh": 1.0})),
        "milk price left out": half(lambda i: move(last(i), i, i - 1, mix, w=0.0))}
    side = {
        "side 1: average of last 4 as the start": lambda i: mean([s_avg(i), avg(i, 4)]),
        "side 2: the whole move": fullmove,
        "side 3: share of the move learned": lambda i: None if last(i) is None else last(i) + share(i) * (fullmove(i) - last(i))}
    return main, noprice, price, shorter, side

def word(n, w, l8, a, b):
    if n < 12: return "too few quarters to judge"
    if w / n >= .7 and l8 >= 5 and a < b: return "worth building" if (w - 1) / n >= .7 else "build with caution (one flipped win undoes the pass)"
    if a <= .9 * b and w / n >= .5: return "build with caution"
    return "skip"

def compare(E, name, qs):
    a = sum(abs(E["main"][q]) for q in qs) / len(qs); b = sum(abs(E[name][q]) for q in qs) / len(qs)
    win = [abs(E["main"][q]) < abs(E[name][q]) - 1e-12 for q in qs]
    return len(qs), sum(win), sum(win[-8:]), a, b

def run(co, M, rel):
    main, noprice, price, shorter, side = make(co, M)
    allf = {"main": main, **noprice, **price, **shorter, **side}
    qs = [i for i in range(idx("2008Q1"), idx("2026Q3") + 1) if M.get(i) is not None]
    F = {n: {i: f(i) for i in qs} for n, f in allf.items()}
    ok = [i for i in qs if all(F[n][i] is not None for n in allf)]
    print(f"\n######## {co}: {len(qs)} quarters with a figure, {len(ok)} with every forecast; dropped: {[lab(i) for i in qs if i not in ok]}")
    late = [i for i in ok if rel.get(i) and rel[i] <= cutoff(i)]
    print("reported on or before the cut-off (dropped):", [lab(i) for i in late])
    early = [i for i in ok if rel.get(i - 1) and rel[i - 1] > cutoff(i)]
    print("quarter before not reported by the cut-off (dropped):", [lab(i) for i in early], "| release date unknown:", sum(not rel.get(i) for i in ok))
    ok = [i for i in ok if i not in late and i not in early]
    E = {n: {i: 100 * (F[n][i] - M[i]) for i in ok} for n in allf}
    C = [i for i in ok if not 2020 <= i // 4 <= 2023 and i // 4 != 2026]
    def pick(names, S): return min(names, key=lambda n: sum(abs(E[n][i]) for i in S))
    def line(tag, names, S, show=False):
        if not S: return print(tag, "none")
        h = pick(names, S); n, w, l8, a, b = compare(E, h, S)
        print(f"{tag}: n={n} hardest='{h}' won {w} ({100 * w / n:.0f}%), last 8: {l8}, our miss {a:.2f} pts, its miss {b:.2f} pts -> {word(n, w, l8, a, b)}")
        return h
    allr = list(noprice) + list(price)
    h1 = line("(1) VERDICT SCORE, rivals with prices", allr, C); h2 = line("(2) SIDE SCORE, rivals without prices", list(noprice), C)
    line("GRADE B, our formula with one step out", list(shorter), C)
    print("\naverage miss in points of sales, counted quarters | won by main | last 8 of counted | direction right")
    for n in allf:
        _, w, l8, a, b = compare(E, n, C)
        dr = sum((F[n][i] - M[i - 1]) * (M[i] - M[i - 1]) > 0 for i in C)
        print(f"  {b:6.2f}  main won {w:2d}/{len(C)}  {l8}/8  dir {dr:2d}  l8miss {sum(abs(E[n][i]) for i in C[-8:]) / 8:5.2f}  {n}")
    print()
    for tag, S in (("all quarters incl. 2020-23 and 2026", ok), ("incl. 2020-23, no 2026", [i for i in ok if i // 4 != 2026]), ("2008-2009", [i for i in C if i // 4 < 2010]), ("2010-2015", [i for i in C if 2010 <= i // 4 <= 2015]),
                   ("2016-2019", [i for i in C if 2016 <= i // 4 <= 2019]), ("2024-2025", [i for i in C if i // 4 >= 2024]), ("without 2008-2009", [i for i in C if i // 4 >= 2010]),
                   ("without quarters seen", [i for i in C if lab(i) not in SEEN[co]]), ("last 8", C[-8:]), ("2026, seen", [i for i in ok if i // 4 == 2026])):
        for t2, h in (("with prices", h1), ("without", h2)):
            if S:
                n, w, l8, a, b = compare(E, h, S)
                print(f"{tag:38s} vs hardest {t2:12s}: {w}/{n}, ours {a:.2f}, its {b:.2f}")
    print("\nleave one quarter out, verdict changes:")
    for t2, h in (("with prices", h1), ("without", h2)):
        base = word(*compare(E, h, C)); ch = [(lab(i), word(*compare(E, h, [j for j in C if j != i]))) for i in C]
        print(" ", t2, base, "| changes:", [c for c in ch if c[1] != base])
    x = [100 * (F["main"][i] - M[i - 1]) for i in C]; y = [100 * (M[i] - M[i - 1]) for i in C]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    cor = sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    print(f"\npredicted move against real move from last quarter: correlation {cor:.2f}; mean size of move predicted {sum(map(abs, x)) / len(x):.2f}, real {sum(map(abs, y)) / len(y):.2f} pts")
    print("biggest misses:", [(lab(i), round(E["main"][i], 1)) for i in sorted(C, key=lambda i: -abs(E["main"][i]))[:6]])
    with open(H / f"data/forecasts_{co}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["quarter", "counted", "reported"] + list(allf))
        for i in ok: w.writerow([lab(i), i in C, round(100 * M[i], 3)] + [round(100 * F[n][i], 3) for n in allf])

def cutoff(i):                                         # last day of the month after the quarter ends
    y, q = i // 4, i % 4 + 1
    return {1: f"{y}-04-30", 2: f"{y}-07-31", 3: f"{y}-10-31", 4: f"{y + 1}-01-31"}[q]

if __name__ == "__main__":
    rows = list(csv.DictReader(open(MF, encoding="utf-8")))
    for co in ("VLP", "PZV"):
        r = [x for x in rows if x["company"] == co]
        if r: run(co, {idx(x["quarter"]): float(x["gross"]) / float(x["sales"]) for x in r}, {idx(x["quarter"]): x["release_date"] for x in r})
