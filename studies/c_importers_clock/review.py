"""Independent review, 26 December 2026. Own rebuild of the frozen forecast, every rival and the verdict,
written from frozen_choices.json; nothing is imported from score.py. Prints totals only (out_review.txt).
Reads fx.csv and the local data/figures.csv; quarter-by-quarter output goes to data/review/ (not in git)."""
import csv, math, os
from datetime import date
from statistics import correlation, mean, median

FX = {}
with open("fx.csv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        y, m = map(int, r["month"].split("-"))
        FX[y, m] = {c: float(r[c]) for c in ("sek_per_usd", "nok_per_usd", "sek_per_nok")}


def back(ym, n):
    t = ym[0] * 12 + ym[1] - 1 - n
    return t // 12, t % 12 + 1


def fxq(col, ym, lag):
    """average of a quarter's three months, `lag` months back (a part month is taken pro rata)"""
    whole = int(math.floor(lag)); part = lag - whole; tot = 0
    for j in range(3):
        tot += (1 - part) * FX[back(ym, j + whole)][col]
        if part > 1e-12: tot += part * FX[back(ym, j + whole + 1)][col]
    return tot / 3


FIRM = {"clas": ("sek_per_usd", .32, .5, 6, .40), "kid": ("nok_per_usd", .90, 1., 9, 0.), "europris": ("nok_per_usd", .334, 1., 6, 0.)}
Q = {}
with open("data/figures.csv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        y, m = map(int, r["period_end"].split("-"))
        Q[r["firm"], (y, m)] = dict(gm=float(r["gm"]), cogs=float(r["cogs"]) if r["cogs"] else None, inv=float(r["inventory"]) if r["inventory"] else None,
            rel=date.fromisoformat(r["release_date"]) if r["release_date"] else None, brk=r["broken"] == "1")


BREAK = {"clas": (2025, 7), "kid": (2016, 12), "europris": (2021, 3)}      # first quarter on the new accounting basis
NEW = {}                                                                 # older quarters restated to the new basis by the firm, and since when in print
if os.path.exists("data/review/restated.csv"):
    with open("data/review/restated.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh): NEW[r["firm"], tuple(map(int, r["period_end"].split("-")))] = (float(r["gm_new_basis"]), date.fromisoformat(r["in_print"]))
SAME = False      # False: the tester's frozen reading. True: every comparison uses the firm's own restated figures once they are in print


def day(q): n = back(q, -1); return date(n[0], n[1], 7)
def G(f, q, ref=None):
    """margin of quarter q, as first printed; with SAME on, on the accounting basis of quarter ref"""
    if (f, q) not in Q: return None
    if SAME and ref and ref >= BREAK[f] > q and f != "europris": return NEW[f, q][0] if (f, q) in NEW else None
    return Q[f, q]["gm"]
def open_(f, q):
    """may quarter q be compared with a year earlier?"""
    if not Q[f, q]["brk"]: return True
    y = back(q, 12)
    return SAME and (f, y) in NEW and NEW[f, y][1] < day(q)
def usable(f, q): return (f, q) in Q and G(f, back(q, 12), q) is not None and (open_(f, q) or (SAME and (f, back(q, 12)) in NEW))


def stock(f, q):
    rows = [Q[f, back(q, i)] for i in (3, 6, 9, 12) if (f, back(q, i)) in Q]
    rows = [r for r in rows if r["inv"] and r["cogs"]]
    return 3 * sum(r["inv"] for r in rows) / sum(r["cogs"] for r in rows) if rows else None


def known(d, skip=()):
    return [(f, q) for (f, q), r in Q.items() if usable(f, q) and r["rel"] and r["rel"] < d and q[0] not in skip]


def effect(f, q, age=None, hedge=True, dollar=True, krone=True):
    col, w, h, H, n = FIRM[f]; g = G(f, back(q, 12), q); s = age or stock(f, q)
    if g is None or s is None: return None
    if not hedge: h = 0
    eff = lambda p: (1 - h) * fxq(col, p, s + 2) + h * fxq(col, p, s + 2 + H)
    e = -w * math.log(eff(q) / eff(back(q, 12))) if dollar else 0
    if n and krone:
        kr = lambda p: .5 * fxq("sek_per_nok", p, 0) + .5 * fxq("sek_per_nok", p, 6)
        e += n * math.log(kr(q) / kr(back(q, 12)))
    return (100 - g) * e


def share(q, skip=(), prior=(.35, 8), **o):
    xy = [(effect(f, p, **o), G(f, p) - G(f, back(p, 12), p)) for f, p in known(day(q), skip)]
    xy = [a for a in xy if a[0] is not None]
    if not xy: return prior[0]
    s = sum(x * x for x, _ in xy) / len(xy)
    return max(0, min(1, (sum(x * y for x, y in xy) + prior[0] * prior[1] * s) / (sum(x * x for x, _ in xy) + prior[1] * s)))


def ours(f, q, carry=.5, k=None, skip=(), prior=(.35, 8), **o):
    if k is None: k = share(q, skip, prior, **o)
    p = back(q, 3); u = 0
    if usable(f, p) and effect(f, p, **o) is not None: u = G(f, p) - G(f, back(p, 12), p) - k * effect(f, p, **o)
    return G(f, back(q, 12), q) + k * effect(f, q, **o) + carry * u


# ---- rivals
def g_(f, q, *ls): return [G(f, back(q, l), q) for l in ls]
def r_half(f, q, c=.5):
    p = back(q, 3); return G(f, back(q, 12), q) + (c * (G(f, p) - G(f, back(p, 12), p)) if usable(f, p) else 0)
def r_season(f, q, amended=True):
    a, b = g_(f, q, 3, 6, 9, 12), g_(f, q, 12, 15, 18, 21)
    if None in a or None in b or (amended and not SAME and Q[f, back(q, 12)]["brk"]): return r_half(f, q)
    return mean(a) + b[0] - mean(b)
LAGS = (0, 3, 6, 9, 12, 15, 18)
def move(f, q, lag, span):
    col, *_, n = FIRM[f]
    lv = lambda p: math.log(fxq(col, p, lag)) - (n * math.log(fxq("sek_per_nok", p, lag)) if n else 0)
    return 100 * (lv(q) - lv(back(q, span)))
memo = {}
def learn(f, q, span, pooled, skip=()):
    key = (f, q, span, pooled, skip)
    if key not in memo:
        pts = [(a, p) for a, p in known(day(q), skip) if G(a, back(p, span), p) is not None]
        own = [t for t in pts if t[0] == f]
        if not pooled and len(own) >= 6: pts = own
        res = (0, 0.)
        if len(pts) >= 6:
            tries = []
            for l in LAGS:
                x = [move(a, p, l, span) for a, p in pts]; y = [G(a, p) - G(a, back(p, span), p) for a, p in pts]
                b = sum(i * j for i, j in zip(x, y)) / sum(i * i for i in x)
                tries.append((sum((j - b * i) ** 2 for i, j in zip(x, y)), l, b))
            res = min(tries)[1:]
        memo[key] = res
    return memo[key]
def r_dollar(f, q, span=12, pooled=False, carry=.5, skip=()):
    l, b = learn(f, q, span, pooled, skip); u = 0; p = back(q, 3)
    if span == 12 and usable(f, p): u = G(f, p) - G(f, back(p, 12), p) - b * move(f, p, l, 12)
    return G(f, back(q, span), q) + b * move(f, q, l, span) + carry * u
NAMED = {"last quarter": lambda f, q: g_(f, q, 3)[0], "year ago": lambda f, q: g_(f, q, 12)[0],
    "average of last four": lambda f, q: mean(g_(f, q, 3, 6, 9, 12)), "year ago + latest change": lambda f, q: r_half(f, q, 1),
    "year ago + half the latest change": r_half, "halfway last / average": lambda f, q: (mean(g_(f, q, 3, 6, 9, 12)) + g_(f, q, 3)[0]) / 2,
    "last + last change": lambda f, q: 2 * g_(f, q, 3)[0] - g_(f, q, 6)[0], "average of last four with season": r_season,
    "plain dollar on year ago, own": r_dollar, "plain dollar on year ago, pooled": lambda f, q: r_dollar(f, q, pooled=True),
    "plain dollar on last quarter, own": lambda f, q: r_dollar(f, q, 3), "plain dollar on last quarter, pooled": lambda f, q: r_dollar(f, q, 3, True)}
# not named by the tester; same information, no company data beyond printed margins
def two_years(f, q):
    a = g_(f, q, 12, 24); return mean(a) if None not in a and not back(q, 24) < BREAK[f] <= q else a[0]
EXTRA = {"halfway year ago / average of last four": lambda f, q: (g_(f, q, 12)[0] + mean(g_(f, q, 3, 6, 9, 12))) / 2,
    "average of year ago and two years ago": two_years,
    "plain dollar on year ago, own, no carry": lambda f, q: r_dollar(f, q, carry=0),
    "plain dollar on year ago, pooled, no carry": lambda f, q: r_dollar(f, q, pooled=True, carry=0)}
OUT_YEARS = (2020, 2021, 2022, 2023)
VERS = {"main": ours, "S1 no hedge": lambda f, q: ours(f, q, hedge=False), "S2 nothing carried": lambda f, q: ours(f, q, 0), "S3 full effect": lambda f, q: ours(f, q, k=1.),
    "no dollar": lambda f, q: ours(f, q, dollar=False), "no krone term": lambda f, q: ours(f, q, krone=False), "slope without 2020-23": lambda f, q: ours(f, q, skip=OUT_YEARS),
    **{f"flat age {a}": (lambda a: lambda f, q: ours(f, q, age=a))(a) for a in (3, 4, 5, 6)}}
AFTER = {"carry a quarter": lambda f, q: ours(f, q, .25), "carry all": lambda f, q: ours(f, q, 1.), "nothing carried, slope without 2020-23": lambda f, q: ours(f, q, 0, skip=OUT_YEARS),
    "slope fixed at 0.25": lambda f, q: ours(f, q, k=.25), "slope fixed at 0.35": lambda f, q: ours(f, q, k=.35), "nothing carried, slope 0.35": lambda f, q: ours(f, q, 0, k=.35),
    "start value 0.35 at weight 0": lambda f, q: ours(f, q, prior=(.35, 1e-9)), "start value 0.35 at weight 24": lambda f, q: ours(f, q, prior=(.35, 24))}


def build(versions):
    rows = []
    for (f, q), r in sorted(Q.items()):
        if q < (2016, 1) or not open_(f, q): continue
        assert Q[f, back(q, 3)]["rel"] < day(q) < r["rel"], (f, q)
        rows.append(dict(f=f, q=q, y=r["gm"], F={n: g(f, q) for n, g in versions.items()}))
    return rows


def err(r, n): return abs(r["F"][n] - r["y"])
def fmiss(T, f, n): return mean(err(r, n) for r in T if r["f"] == f)
def pool(T, n): return mean(fmiss(T, f, n) for f in sorted({r["f"] for r in T}))
def won(T, a, b): return sum(err(r, a) < err(r, b) - 1e-9 for r in T)
def verdict(T, a="main", rivals=tuple(NAMED)):
    fs = sorted({r["f"] for r in T}); h = min(rivals, key=lambda n: pool(T, n)); w = won(T, a, h) / len(T)
    L = [r for f in fs for r in [r for r in T if r["f"] == f][-8:]]; own = {}; beat = 0
    for f in fs:
        S = [r for r in T if r["f"] == f]; o = min(rivals, key=lambda n: fmiss(S, f, n)); own[f] = (fmiss(S, f, a), o, fmiss(S, f, o), won(S, a, o), len(S))
        beat += own[f][0] < own[f][2] and 2 * own[f][3] >= len(S)
    m, mr, most = pool(T, a), pool(T, h), 2 * beat > len(fs)
    word = "too few" if len(T) < 12 else "worth building" if w >= .7 and won(L, a, h) >= .625 * len(L) and m < mr and most else "caution" if m <= .9 * mr and w >= .5 and most else "skip"
    return dict(word=word, h=h, m=m, mr=mr, w=won(T, a, h), n=len(T), w8=won(L, a, h), n8=len(L), own=own, beat=beat)
def show(label, v): print(f"  {label:44s} {v['m']:.3f} against {v['mr']:.3f} ({v['h']}), closer {v['w']}/{v['n']}, last eights {v['w8']}/{v['n8']}, firms {v['beat']} -> {v['word']}")


if __name__ == "__main__":
    ALL = {**VERS, **AFTER, **NAMED, **EXTRA, "season rival before the change": lambda f, q: r_season(f, q, False)}
    A = build(ALL); C = [r for r in A if r["q"][0] not in OUT_YEARS]
    print("1. Rebuild. Misses in percentage points, plain average of the firms' averages")
    show("counted quarters", verdict(C)); show("all quarters", verdict(A)); show("2016 to 2019", verdict([r for r in C if r["q"][0] < 2020])); show("2024 on", verdict([r for r in C if r["q"][0] > 2023]))
    for f, o in verdict(C)["own"].items(): print(f"     {f:9s} {o[0]:.3f} against {o[2]:.3f} ({o[1]}), closer {o[3]}/{o[4]}")
    print("\n2. Every forecast on the counted quarters: pool, clas, europris, kid; how often the main formula is closer")
    for grp, D in (("tester's versions", VERS), ("tester's rivals", NAMED), ("my extra rivals", EXTRA), ("my variants after the fact", AFTER)):
        print(" " + grp)
        for n in D: print(f"  {n:44s} {pool(C, n):.3f}  " + " ".join(f"{fmiss(C, f, n):.3f}" for f in ("clas", "europris", "kid")) + (f"  {won(C, 'main', n)}/{len(C)}" if n != "main" else ""))
    print("\n3. By currency, against the pool's hardest rival"); h = verdict(C)["h"]
    for lbl, fs in (("krona", ("clas",)), ("krone", ("kid", "europris")), ("krone: Kid", ("kid",)), ("krone: Europris", ("europris",))):
        S = [r for r in C if r["f"] in fs]; print(f"  {lbl:16s} {won(S, 'main', h)}/{len(S)}, same miss in {sum(abs(err(r, 'main') - err(r, h)) <= 1e-9 for r in S)}")
    print("\n4. The rival changed after the figures were in: before", round(pool(C, "season rival before the change"), 3), "after", round(pool(C, "average of last four with season"), 3),
          "| quarters touched", [(r["f"], "%d-%02d" % r["q"]) for r in A if abs(r["F"]["season rival before the change"] - r["F"]["average of last four with season"]) > 1e-9])
    print("\n5. Whole verdict rule for other versions (after the fact, decide nothing)")
    for n in ("S1 no hedge", "S2 nothing carried", "S3 full effect", "slope without 2020-23", *AFTER): show(n, verdict(C, n))
    print(" the same, when every rival may also drop the carry"); R = tuple(NAMED) + tuple(EXTRA)
    for n in ("main", "S2 nothing carried", "nothing carried, slope without 2020-23", "nothing carried, slope 0.35"): show(n, verdict(C, n, R))
    print(" the same, rivals without any dollar"); R = tuple(n for n in NAMED if "dollar" not in n)
    for n in ("main", "S2 nothing carried", "nothing carried, slope without 2020-23", "nothing carried, slope 0.35"): show(n, verdict(C, n, R))
    print("\n6. Leaving out one piece at a time, whole rule")
    for lbl, key in (("result", lambda r: (r["f"], r["q"])), ("year", lambda r: r["q"][0]), ("firm", lambda r: r["f"])):
        V = {k: verdict([r for r in C if key(r) != k]) for k in {key(r) for r in C}}; print(f"  each {lbl}: {len(V)} cases, words {sorted({v['word'] for v in V.values()})}, ratio of misses {min(v['m'] / v['mr'] for v in V.values()):.3f} to {max(v['m'] / v['mr'] for v in V.values()):.3f}")
    print("\n7. A fairer reading: quarters after the accounting changes counted too, wherever the firm's own restated year-ago figures were in print on the forecast day (needs the local list of restated margins)")
    SAME = True; memo.clear(); A2 = build(ALL); C2 = [r for r in A2 if r["q"][0] not in OUT_YEARS]
    show("main, counted quarters", verdict(C2)); show("main, all quarters", verdict(A2)); [print(f"     {f:9s} {o[0]:.3f} against {o[2]:.3f} ({o[1]}), closer {o[3]}/{o[4]}") for f, o in verdict(C2)["own"].items()]
    for lbl, fs in (("krona", ("clas",)), ("krone", ("kid", "europris"))): S = [r for r in C2 if r["f"] in fs]; print(f"     {lbl}: {won(S, 'main', verdict(C2)['h'])}/{len(S)}")
    for n in ("S1 no hedge", "S2 nothing carried", "S3 full effect", "slope without 2020-23", *AFTER): show(n, verdict(C2, n))
    print("  misses of the rivals:", ", ".join(f"{n} {pool(C2, n):.3f}" for n in (*NAMED, *EXTRA)))
    old = {(r["f"], r["q"]) for r in C}; X = [r for r in C2 if (r["f"], r["q"]) not in old]; print(f"  the {len(X)} added quarters: right direction on a year ago, full effect {sum(effect(r['f'], r['q']) * (r['y'] - r['F']['year ago']) > 0 for r in X)}; misses: main {mean(err(r, 'main') for r in X):.2f}, full effect {mean(err(r, 'S3 full effect') for r in X):.2f}, year ago {mean(err(r, 'year ago') for r in X):.2f}, plain dollar pooled {mean(err(r, 'plain dollar on year ago, pooled') for r in X):.2f}")
    for f in ("clas", "kid"): S = [r for r in X if r["f"] == f]; print(f"     {f}: main {mean(err(r, 'main') for r in S):.2f}, full effect {mean(err(r, 'S3 full effect') for r in S):.2f}, year ago {mean(err(r, 'year ago') for r in S):.2f}, last quarter {mean(err(r, 'last quarter') for r in S):.2f}")
    print("  leaving out one result:", sorted({verdict([r for r in C2 if r is not z])["word"] for z in C2}), "one year:", sorted({verdict([r for r in C2 if r["q"][0] != y])["word"] for y in {r["q"][0] for r in C2}}))
    print("  slope at the end of 2025 and in November 2026:", round(share((2025, 12)), 2), round(share((2026, 10)), 2))
    Y = [r for r in C2 if r["f"] == "clas" and r["q"] >= (2024, 1)]; print(f"  Clas Ohlson from 2024, {len(Y)} quarters: correlation of full effect and margin change {correlation([effect(r['f'], r['q']) for r in Y], [r['y'] - r['F']['year ago'] for r in Y]):+.2f}")
    show("without the quarter named in the idea notes", verdict([r for r in C2 if (r["f"], r["q"]) != ("clas", (2025, 7))]))
    SAME = False; memo.clear(); print("\n8. Other claims")
    for lbl, T in (("2016 to 2019", [r for r in C if r["q"][0] < 2020]), ("2024 on", [r for r in C if r["q"][0] > 2023])): print(f"  {lbl}: correlation of full effect and margin change {correlation([effect(r['f'], r['q']) for r in T], [r['y'] - r['F']['year ago'] for r in T]):+.2f}")
    print("  slope learned by the end of each year:", ", ".join(f"{y} {share((y, 12)):.2f}" for y in range(2015, 2026)))
    print("  middle lead in days:", {f: median((Q[f, r["q"]]["rel"] - day(r["q"])).days for r in C if r["f"] == f) for f in FIRM})
    if os.path.exists("data/company_numbers.csv"):
        with open("data/company_numbers.csv", encoding="utf-8") as fh: N = {(r["firm"], tuple(map(int, r["period_end"].split("-")))): float(r["number"]) for r in csv.DictReader(fh)}
        T = [dict(r, F=dict(r["F"], company=N.get((r["f"], r["q"]), r["F"][h]))) for r in C]; print(f"  Kid's remark in place of the hardest rival: ours closer {won(T, 'main', 'company')}/{len(T)}, misses {pool(T, 'main'):.3f} against {pool(T, 'company'):.3f}")
    for col in ("sek_per_usd", "nok_per_usd"):
        M = [(m, FX[m][col]) for m in sorted(FX) if m >= (2013, 12)]; turns = 0; way = 0; hi = lo = M[0][1]
        for _, v in M:
            hi, lo = max(hi, v), min(lo, v)
            if way <= 0 and v >= 1.1 * lo: turns, way, hi = turns + 1, 1, v
            elif way >= 0 and v <= hi / 1.1: turns, way, lo = turns + 1, -1, v
        print(f"  {col}: swings of at least 10% since the end of 2013: {turns}")
    os.makedirs("data/review", exist_ok=True)
    with open("data/review/detail.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["firm", "quarter", "margin", *ALL]); [w.writerow([r["f"], "%d-%02d" % r["q"], r["y"], *(round(r["F"][n], 3) for n in ALL)]) for r in A2]
