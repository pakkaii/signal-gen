"""Independent rebuild for the review, written from frozen_choices.json. Reads the hand-made notes in in/ and the ECB file only;
does not import score.py, cal.py or build_inputs.py. Output: out_review.txt"""
import calendar as C
import csv
import datetime as dt
import io
import random
import statistics as st
import sys
import zipfile
from pathlib import Path
from dateutil.easter import easter

sys.stdout.reconfigure(encoding="utf-8")
H = Path(__file__).resolve().parent
D, T = dt.date, dt.timedelta
G = ["Indutrade", "Randstad", "Securitas", "Lagercrantz", "Addtech", "Loomis"]
DIST = ("Indutrade", "Lagercrantz", "Addtech")
QS = [(y, n) for y in (2016, 2017, 2018, 2019, 2024, 2025, 2026) for n in (1, 2, 3, 4) if (y, n) <= (2026, 3)]
name = lambda q: f"{q[0]}Q{q[1]}"


def prev(q, k=1):
    x = q[0] * 4 + q[1] - 1 - k
    return x // 4, x % 4 + 1


def span(q):
    m = 3 * q[1]
    return D(q[0], m - 2, 1), D(q[0], m, C.monthrange(q[0], m)[1])


def note(g, k):
    p = H / "in" / f"{g.lower()}_{k}.txt"
    return [l.strip() for l in p.read_text(encoding="utf-8").splitlines() if l.strip() and l[0] != "#"] if p.exists() else []


# ---------- figures
FIG = {}
for g in G:
    for l in note(g, "fig"):
        q, r, rev, o, p = l.split()[:5]
        n = lambda a: None if a == "." else float(a)
        FIG[g, (int(q[:4]), int(q[5]))] = [float(rev), None if r == "-" else D.fromisoformat(r), n(o), n(p)]
    rel = {l.split()[0]: D.fromisoformat(l.split()[1]) for l in note(g, "rel")}
    tab = {l.split()[0]: [float(x) for x in l.split()[1:6]] for l in note(g, "tab")}
    minus = lambda *a: [x - sum(y) for x, *y in zip(*a)]
    for y in sorted({k[:4] for k in tab}):
        t = lambda s: tab.get(y + s)
        # fill in whichever quarters the printed half-year, nine-month and full-year rows leave open
        for _ in range(3):
            for a, whole, parts in (("Q1", "H1", ["Q2"]), ("Q2", "H1", ["Q1"]), ("Q3", "M9", ["H1"]), ("Q3", "FY", ["Q4", "H1"]), ("Q2", "M9", ["Q3", "Q1"])):
                if not t(a) and t(whole) and all(t(p) for p in parts):
                    tab[y + a] = minus(t(whole), *(t(p) for p in parts))
    for k, (now, ago, cur, a1, a0) in tab.items():
        if k[4] == "Q" and k in rel:
            FIG[g, (int(k[:4]), int(k[5]))] = [now, rel[k], 100 * ((now + cur + a1) / (ago + a0) - 1), 100 * (a0 - a1) / ago]

# ---------- weights: label -> currency, calendar (frozen labels)
LAB = {"Sweden": "SEK SE", "Finland": "EUR FI", "Norway": "NOK NO", "Denmark": "DKK DK", "Germany": "EUR DE", "Netherlands": "EUR NL", "Benelux": "EUR NL",
       "Belgium": "EUR BE", "France": "EUR FR", "Spain": "EUR ES", "Iberia": "EUR ES", "Italy": "EUR IT", "Switzerland": "CHF CH", "UK": "GBP UK",
       "US": "USD US", "North America": "USD US", "Other Europe": "EUR DE", "Baltics Russia Poland": "EUR PL", "Rest of world": "USD -", "Asia": "USD -",
       "Other": "USD -", "EUR": "EUR DE"}
AREA = [1283, 2234, 1249, 2446, 938, 3772]
I15 = {"Asia": "1 3 1 0 15 8", "Baltics Russia Poland": "2 6 18 5 2 1", "Benelux": "1 0 1 1 2 23", "Denmark": "0 14 13 4 2 1", "Finland": "89 7 1 11 2 0",
       "North America": "0 0 3 0 19 8", "Norway": "0 10 9 14 1 0", "Switzerland": "0 0 0 0 1 14", "UK": "1 8 2 0 3 22", "Sweden": "1 49 46 63 30 0",
       "Germany": "3 2 2 1 11 10", "Other": "2 1 4 1 12 13"}
WT = {}
for g in G:
    a = None
    for l in note(g, "w"):
        if l.startswith("@@"):
            WT[g, 2015] = [(sum(int(x) * s for x, s in zip(v.split(), AREA)) / 100, k) for k, v in I15.items()]
        elif l[0] == "@":
            a = int(l[1:5])
        else:
            v, lab = l.split(" ", 1)
            v = float(v)
            WT.setdefault((g, a), []).extend([(v * .6, "Denmark"), (v * .4, "Norway")] if lab == "Denmark and Norway" else [(v, lab)])


def weights(g, day, relabel=None):
    m = (7, 31) if g in ("Addtech", "Lagercrantz") else (4, 30)
    have = sorted(a for x, a in WT if x == g)
    ok = [a for a in have if D(a + 1, *m) < day] or have[:1]
    s = sum(v for v, _ in WT[g, ok[-1]])
    out = []
    for v, lab in WT[g, ok[-1]]:
        for f, l in (relabel(g, ok[-1], lab) if relabel else [(1, lab)]):
            cur, cal = (l if " " in l and l not in LAB else LAB[l]).split()
            out.append((v * f / s, cur, cal))
    return out


# ---------- currency
Z = zipfile.ZipFile(H / "data" / "eurofxref-hist-2026-12-23.zip")
E = [(D.fromisoformat(r["Date"]), r) for r in csv.DictReader(io.TextIOWrapper(Z.open(Z.namelist()[0])))]
MEM = {}


def rate(cur, home, q):
    if cur == home:
        return 1.0
    if (cur, home, q) not in MEM:
        a, b = span(q)
        p = lambda r, c: 1.0 if c == "EUR" else float(r[c])
        MEM[cur, home, q] = st.mean(p(r, home) / p(r, cur) for d, r in E if a <= d <= b)
    return MEM[cur, home, q]


# ---------- working days: own list of days off. EXTRA adds two real holidays the frozen calendar lacks
EXTRA = [False]


def off(c, y):
    e = easter(y)
    x = lambda s: {D(y, int(a[:2]), int(a[2:])) for a in s.split()}
    r = lambda *k: {e + T(i) for i in k}
    mids = lambda: {d for d in (D(y, 6, i) for i in range(19, 26)) if d.weekday() == 4}
    if c == "SE": return x("0101 0106 0501 0606 1224 1225 1226 1231") | r(-2, 1, 39) | mids()
    if c == "FI": return x("0101 0106 0501 1206 1224 1225 1226") | r(-2, 1, 39) | mids()
    if c == "NO": return x("0101 0501 0517 1225 1226") | r(-3, -2, 1, 39, 50)
    if c == "DK": return x("0101 0605 1224 1225 1226") | r(-3, -2, 1, 39, 50) | (r(26) if y < 2024 else set())
    if c == "DE": return x("0101 0501 1003 1225 1226") | r(-2, 1, 39, 50) | (x("1031") if y == 2017 and EXTRA[0] else set())   # Reformation Day 2017 was nationwide
    if c == "NL": return x("0101 1225 1226") | r(1, 39, 50) | {D(y, 4, 26 if D(y, 4, 27).weekday() == 6 else 27)}
    if c == "BE": return x("0101 0501 0721 0815 1101 1111 1225") | r(1, 39, 50)
    if c == "FR": return x("0101 0501 0508 0714 0815 1101 1111 1225") | r(1, 39, 50)
    if c == "ES": return x("0101 0106 0501 0815 1012 1101 1206 1208 1225") | r(-2)
    if c == "IT": return x("0101 0106 0425 0501 0602 0815 1101 1208 1225 1226") | r(1)
    if c == "CH": return x("0101 0801 1225 1226") | r(-2, 1, 39, 50)
    if c == "PL": return x("0101 0106 0501 0503 0815 1101 1111 1225 1226") | r(1, 60) | (x("1224") if y >= 2025 and EXTRA[0] else set())  # free since 2025
    if c in ("UK", "US"):
        wk = lambda m, wd: [D(y, m, i) for i in range(1, C.monthrange(y, m)[1] + 1) if D(y, m, i).weekday() == wd]
        if c == "US":
            def ob(d): return d + T(1) if d.weekday() == 6 else d - T(1) if d.weekday() == 5 and d.month > 1 else d
            return {ob(D(y, 1, 1)), wk(5, 0)[-1], ob(D(y, 7, 4)), wk(9, 0)[0], wk(11, 3)[3], ob(D(y, 12, 25))}
        s = r(-2, 1) | {D(2020, 5, 8) if y == 2020 else wk(5, 0)[0], D(2022, 6, 2) if y == 2022 else wk(5, 0)[-1], wk(8, 0)[-1]}
        ny = D(y, 1, 1)
        s.add(ny + T({5: 2, 6: 1}.get(ny.weekday(), 0)))
        w = D(y, 12, 25).weekday()
        s |= {4: x("1225 1228"), 5: x("1227 1228"), 6: x("1226 1227")}.get(w, x("1225 1226"))
        return s | {2022: x("0603 0919"), 2023: x("0508")}.get(y, set())
    return set()


DM = {}


def days(c, q):
    if (c, q, EXTRA[0]) not in DM:
        a, b = span(q)
        n = (b - a).days + 1
        h = off(c, q[0]) if c != "all" else ()
        DM[c, q, EXTRA[0]] = n if c == "all" else sum((a + T(i)).weekday() < 5 and a + T(i) not in h for i in range(n))
    return DM[c, q, EXTRA[0]]


# ---------- deals: first day owned, yearly sales, day in print, name
DEAL = {g: [] for g in G}
for g in G:
    for l in note(g, "deals"):
        if l[0] == "@":
            continue
        d, s, nm = l.split(" ", 2)
        full = len(d) == 10
        a = D.fromisoformat(d if full else d + "-01")
        k = D.fromisoformat(nm.split("known=")[1][:10]) if "known=" in nm else a if full else D(a.year, a.month, C.monthrange(a.year, a.month)[1])
        DEAL[g].append((a, float(s), k, nm))


def owned(a, q):
    s, e = span(q)
    return max(0, (e - max(s, a)).days + 1)


BASE_B = {g: .5 if g in DIST else 1. for g in G}


def model(g, q, b=None, cut="known", relabel=None, fxover=None):
    l, y = prev(q), prev(q, 4)
    try:
        A, L, Y, LY = FIG[g, q], FIG[g, l], FIG[g, y], FIG[g, prev(q, 5)]
    except KeyError:
        return None
    if L[2] is None or L[3] is None or L[1] is None:
        return None
    day = span(q)[1] + T(1)
    assert L[1] < day
    home = "EUR" if g == "Randstad" else "SEK"
    w = weights(g, day, relabel)
    fx = sum(s * (rate(c, home, q) / rate(c, home, y) - 1) for s, c, _ in w)
    if fxover is not None and fxover.get((g, q)) is not None:
        fx = fxover[g, q]
    be = (b or BASE_B)[g]
    dd = lambda p: sum(s * (days(k if g not in ("Securitas", "Loomis") else "all", p) / days(k if g not in ("Securitas", "Loomis") else "all", prev(p, 4)) - 1) for s, _, k in w)
    dn, dl = dd(q), 0 if g == "Randstad" else dd(l)
    lim = L[1]
    take = [(a, s) for a, s, k, _ in DEAL[g] if {"known": k <= lim, "strict": a <= lim, "all": a <= day}[cut]]
    P = sum(s * (owned(a, q) - owned(a, y)) / 365 for a, s in take)
    o, p = L[2] / 100, L[3] / 100
    step = (1 + be * dn) / (1 + be * dl)
    H4 = [FIG.get((g, prev(q, k))) for k in (1, 2, 3, 4)]
    os = [x[2] / 100 for x in H4 if x and x[2] is not None]
    ps = [x[3] / 100 for x in H4 if x and x[3] is not None]
    R4 = Y[0]
    f = {"MAIN": R4 * (1 + o) * step * (1 + fx) + P, "R1": R4 * L[0] / LY[0], "R2": R4 * (1 + o) * (1 + fx), "R3": R4 * (1 + o + p) * (1 + fx),
         "LAST": L[0], "YEAR": R4, "R3days": R4 * (1 + o + p) * step * (1 + fx),
         "R1fx": R4 * L[0] / LY[0] * (1 + fx),
         "ORG4": R4 * (1 + st.mean(os)) * (1 + fx), "ORG4+p": R4 * (1 + st.mean(os) + p) * (1 + fx),
         "ORG4+p4": R4 * (1 + st.mean(os) + st.mean(ps)) * (1 + fx),
         "ORG4+p days": R4 * (1 + st.mean(os) + p) * (1 + be * dn) * (1 + fx), "ORG4+P": R4 * (1 + st.mean(os)) * (1 + be * dn) * (1 + fx) + P,
         "ORG2+p": R4 * (1 + st.mean(os[:2]) + p) * (1 + fx), "ORG2+p days": R4 * (1 + st.mean(os[:2]) + p) * (1 + be * dn) * (1 + fx)}
    return dict(g=g, q=q, act=A[0], f=f, m={k: abs(v / A[0] - 1) * 100 for k, v in f.items()}, fx=fx, n4=len(os), lead=(A[1] - day).days + 1, P=P / R4 * 100)


def run(**k):
    return [r for g in G for q in QS for r in [model(g, q, **k)] if r]


def pool(R, k, how="group"):
    if how == "row":
        return st.mean(r["m"][k] for r in R)
    key = "g" if how == "group" else "q"
    return st.mean(st.mean(r["m"][k] for r in R if r[key] == x) for x in {r[key] for r in R})


def verdict(R, rv="R3", a="MAIN", how="group"):
    """frozen rule against one rival: word, pool a, pool rival, won, groups on their own"""
    A, B = pool(R, a, how), pool(R, rv, how)
    w = sum(r["m"][a] < r["m"][rv] for r in R)
    gs = sorted({r["g"] for r in R})
    own = 0
    for g in gs:
        x = [r for r in R if r["g"] == g]
        own += sum(r["m"][a] < r["m"][rv] for r in x) > len(x) / 2 and st.mean(r["m"][a] for r in x) < st.mean(r["m"][rv] for r in x)
    ok = A <= .9 * B and w >= len(R) / 2 and own > len(gs) / 2
    return ("caution" if ok else "skip"), A, B, w, own, len(gs)


def show(t, R, rv="R3", a="MAIN", how="group"):
    v, A, B, w, own, n = verdict(R, rv, a, how)
    print(f"  {t:<62}{A:5.2f} v {B:5.2f} ({100 * (A / B - 1):+6.1f}%) won {w}/{len(R)} own {own}/{n} -> {v}")


if __name__ == "__main__":
    R = run()
    print("1. REBUILD, own code. Quarters", len(R))
    show("main against R3", R)
    show("main against R2", R, "R2")
    print("  pool miss: " + ", ".join(f"{k} {pool(R, k):.2f}" for k in R[0]["f"]))
    L8 = [r for r in R if r["q"] >= (2024, 4)]
    show("last 8 quarters", L8)
    show("2016 to 2019", [r for r in R if r["q"] < (2020, 1)])
    show("2024 on", [r for r in R if r["q"] > (2020, 1)])
    # line by line against the tester's print
    their = {}
    for l in (H / "out_first.txt").read_text(encoding="utf-8").splitlines():
        p = l.split("|")
        if len(p) == 4 and p[0].split()[0] in G:
            a, m = p[0].split(), p[1].split()
            their[a[0], (int(a[1][:4]), int(a[1][5]))] = [float(x) for x in m]
    diff = [(abs(r["f"][k] / t - 1) * 100, r["g"], name(r["q"]), k) for r in R for k, t in zip(("MAIN", "R2", "R3"), their[r["g"], r["q"]])]
    print("  forecasts compared with out_first.txt:", len(diff), "| differ by more than 0.1%:", [(round(a, 2), *b) for a, *b in diff if a > .1])

    print("\n2. FRAGILITY")
    for h, t in (("group", "average of company averages (frozen)"), ("row", "every company-quarter equal"), ("q", "average of calendar-quarter averages")):
        show(t, R, how=h)
    for g in G:
        show("without " + g, [r for r in R if r["g"] != g])
    for h in ("group", "row", "q"):
        v = [(name(q), verdict([r for r in R if r["q"] != q], how=h)) for q in QS]
        gap = sorted((100 * (x[1] / x[2] - 1), q) for q, x in v)
        print(f"  each calendar quarter out, averaged by {h}: gap {gap[0][0]:+.1f}% to {gap[-1][0]:+.1f}%; skip without", [f"{q} {a:+.1f}%" for a, q in gap if dict(v)[q][0] == "skip"])
    one = [(f"{r['g']} {name(r['q'])}", verdict([x for x in R if x is not r])[0]) for r in R]
    print("  each single company-quarter out: skip in", [a for a, b in one if b == "skip"])
    yrs = [(y, verdict([r for r in R if r["q"][0] != y])) for y in (2016, 2017, 2018, 2019, 2024, 2025, 2026)]
    print("  each year out:", ", ".join(f"{y} {100 * (v[1] / v[2] - 1):+.1f}% {v[0]}" for y, v in yrs))
    random.seed(7)
    c = 0
    for _ in range(3000):
        S = [r for q in random.choices(QS, k=len(QS)) for r in R if r["q"] == q]
        c += verdict(S)[0] == "skip"
    print(f"  calendar quarters redrawn 3000 times: skip in {c / 30:.0f}%")

    print("\n3. THE HARDEST RIVAL WITH THE WORKING-DAY STEP, and rivals not named")
    show("main against R3 with days", R, "R3days")
    show("the same, last 8", L8, "R3days")
    show("the same, 2024 on", [r for r in R if r["q"] > (2020, 1)], "R3days")
    show("the same, by calendar quarter", R, "R3days", how="q")
    for k in ("R1", "R1fx", "ORG2+p", "ORG2+p days", "ORG4", "ORG4+p", "ORG4+p4", "ORG4+p days"):
        show("main against " + k, R, k)
    full = [r for r in R if r["n4"] == 4]
    print("  only where four quarters of growth are in hand:")
    for k in ("R3", "ORG4+p", "ORG4+p days"):
        show("  main against " + k, full, k)

    print("\n4. NEIGHBOURS AND READINGS (against R3 unless said)")
    show("deals cut on first day owned, the frozen words", run(cut="strict"))
    show("days share of distributors 0.25", run(b={**BASE_B, **{g: .25 for g in DIST}}))
    show("days share of distributors 0.75", run(b={**BASE_B, **{g: .75 for g in DIST}}))
    show("days share of distributors 1", run(b={**BASE_B, **{g: 1. for g in DIST}}))
    lo = lambda g, a, l: [(1, "Other")] if g == "Loomis" and l == "EUR" else [(1, l)]
    show("Loomis other countries before 2022 as US dollar (frozen words)", run(relabel=lo))
    show("both frozen-words readings", run(cut="strict", relabel=lo))
    half = lambda g, a, l: [(.5, "Other Europe"), (.5, "Other")] if g in ("Indutrade", "Addtech") and l == "Other" and (g, a) not in (("Addtech", 2022), ("Addtech", 2024), ("Indutrade", 2015)) else [(1, l)]
    show("the half-euro reading taken back", run(relabel=half))
    show("both frozen-words readings, against R3 with days", run(cut="strict", relabel=lo), "R3days")

    print("  all combinations of the readings (deal date, Loomis dollar or euro, Other as dollar or half euro):")
    both = lambda x, y: (lambda g, a, l: x(g, a, l) if g == "Loomis" else y(g, a, l))
    same = lambda g, a, l: [(1, l)]
    for c in ("known", "strict"):
        for n1, f1 in (("euro", same), ("dollar", lo)):
            for n2, f2 in (("dollar", same), ("half euro", half)):
                show(f"  deal date {c}, Loomis {n1}, Other {n2}", run(cut=c, relabel=both(f1, f2)))
    EXTRA[0] = True
    show("calendar with 31 Oct 2017 (Germany) and 24 Dec 2025 (Poland)", run())
    EXTRA[0] = False

    print("\n5. CURRENCY OF SECURITAS AND LOOMIS")
    truth = {}
    for g in ("Securitas", "Loomis"):
        for q in QS:
            f, y = FIG.get((g, q)), FIG.get((g, prev(q, 4)))
            if f and y and f[2] is not None:
                truth[g, q] = (f[0] / y[0]) / (1 + f[2] / 100 + f[3] / 100) - 1
        d = [100 * (r["fx"] - truth[g, r["q"]]) for r in R if r["g"] == g and (g, r["q"]) in truth]
        print(f"  {g}: our currency step less the printed one, average {st.mean(d):+.2f} points, 2016-19 {st.mean(d[:16]):+.2f}, 2024 on {st.mean(d[16:]):+.2f}")
    X = run(fxover=truth)
    show("printed currency effect used for both (not known in time)", X)
    show("the same against R3 with days", X, "R3days")
    tr = lambda sh_s, sh_l: (lambda g, a, l: [(1 - s, l), (s, "TRY -")] if (s := {("Securitas", "Other Europe"): sh_s, ("Loomis", "EUR"): sh_l, }.get((g, l), 0)) else [(1, l)])
    show("lira: 4% of Securitas Other Europe, 4% of Loomis other", run(relabel=tr(.04, .04)))
    print("  lead days: shortest", min(r["lead"] for r in R), "middle", st.median(r["lead"] for r in R))

    print("\n6. THE FROZEN WORDS TAKEN LITERALLY (deal date = first day owned, Loomis other countries in dollars)")
    X = run(cut="strict", relabel=lo)
    show("against R3", X)
    show("against R2", X, "R2")
    show("against R3 with days", X, "R3days")
    show("last 8 quarters", [r for r in X if r["q"] >= (2024, 4)])
    for g in G:
        show("without " + g, [r for r in X if r["g"] != g])
    print("  skip without the calendar quarter:", [name(q) for q in QS if verdict([r for r in X if r["q"] != q])[0] == "skip"], "of", len(QS))
    n = sum(1 for r in R for a, s, k, _ in DEAL[r["g"]] if a <= FIG[r["g"], prev(r["q"])][1] < k and owned(a, r["q"]) != owned(a, prev(r["q"], 4)))
    print("  times a deal passes the frozen cut but is dropped by the month-end print date:", n)
    print("  Securitas quarters won by the least:", sorted((round(r["m"]["R3"] - r["m"]["MAIN"], 2), name(r["q"])) for r in R if r["g"] == "Securitas" and r["m"]["MAIN"] < r["m"]["R3"])[:3])
