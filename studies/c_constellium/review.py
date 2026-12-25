"""Independent review of the Constellium metal price lag test (26 December 2026).
Written from frozen_choices.json; shares no code with score.py. Reads only the committed inputs.
Everything under "AFTER THE FREEZE" is information: it cannot improve the verdict."""
import csv, calendar, datetime as dt, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
rd = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
idx = lambda q: int(q[:4]) * 4 + int(q[5]) - 1
name = lambda i: f"{i // 4}Q{i % 4 + 1}"
mi = lambda y, m: y * 12 + m - 1                       # month number
LME, FX = {}, {}
for r in rd("prices.csv"):
    k = mi(int(r["month"][:4]), int(r["month"][5:])); LME[k], FX[k] = float(r["lme_usd"]), float(r["usd_per_eur"])
M0, M1 = min(LME), max(LME)
RATES = [(dt.date.fromisoformat(r["start"]), float(r["rate"])) for r in rd("duty.csv")]
LAG = {idx(r["period"]): (float(r["lag"]), r["unit"], r["print"], r["release_date"]) for r in rd("figures.csv")}
CO = {idx(r["period"]): r for r in rd("company.csv")}
SHARE = sorted((dt.date.fromisoformat(r["printed"]), float(r["us_share"])) for r in rd("us_share.csv"))
qm = lambda i: [i * 3 + j for j in range(3)]           # months of quarter i (same origin as mi)
usd = lambda i: i >= idx("2024Q4")
qfx = lambda i: st.mean(FX[m] for m in qm(i))
KT = lambda i: float(CO[i]["shipments_kt"]) if i in CO and CO[i]["shipments_kt"] else None


def dutyof(m, table=RATES):
    y, mo = divmod(m, 12); mo += 1; n = calendar.monthrange(y, mo)[1]
    return sum(max((s, r) for s, r in table if s <= dt.date(y, mo, d))[1] for d in range(1, n + 1)) / n


def act(i, dollar):
    """first print, moved to the wanted currency at the quarter's own rate"""
    v, u, *_ = LAG[i]
    return v if (u == "USD") == dollar else v * qfx(i) if dollar else v / qfx(i)


def stock(i):
    while i in CO or i > idx("2012Q4"):
        r = CO.get(i)
        if r and r["inventories"]:
            return float(r["inventories"]) / float(r["cost_for_stock"]) * float(r["cost_months"])
        i -= 1


def fday(i):
    y, mo = divmod(qm(i)[2] + 1, 12)
    return dt.date(y, mo + 1, 7)


def formula(i, dollar=None, duty=RATES, shift=0, n=None, u=None, kt=None, pure=False):
    dollar = usd(i) if dollar is None else dollar
    kt = kt or KT(i - 1); n = n or stock(i - 1)
    if not kt or not n: return None
    if u is None: u = [s for d, s in SHARE if d <= fday(i)][-1] if SHARE[0][0] <= fday(i) else SHARE[0][1]
    ca = cb = None; tot = 0
    for m in range(M0 + shift, qm(i)[2] + 1):
        s = m - shift
        a, b = LME[s] * (1 + (dutyof(s, duty) if duty else 0)), LME[s] / FX[s]
        ca = a if ca is None else (n * ca + a) / (n + 1); cb = b if cb is None else (n * cb + b) / (n + 1)
        if m in qm(i):
            ga, gb = u * (a - ca), (1 - u) * (b - cb)
            tot += (ga + gb * FX[m] if dollar else ga / FX[m] + gb) * kt / 3000
    return tot


def dp(i, dollar, lag=0, duty=None, inusd=False, back=3):
    """tonnes x (average price of the quarter - average of the `back` months before it), both `lag` months older"""
    if not KT(i - 1): return None
    p = lambda m: LME[m] * (1 + (dutyof(m) if duty else 0)) / (1 if dollar or inusd else FX[m])
    now = st.mean(p(m - lag) for m in qm(i)); old = st.mean(p(qm(i)[0] - 1 - j - lag) for j in range(back))
    return KT(i - 1) * (now - old) / 1000 / (qfx(i) if inusd and not dollar else 1)


def fit(x, i, dollar, least=6, last=None):
    """slope through zero on earlier quarters only; returns slope and the average miss it had there"""
    P = [(x(p, dollar), act(p, dollar)) for p in sorted(LAG) if p < i]; P = [z for z in P if z[0] is not None]
    if last: P = P[-last:]
    if len(P) < least: return None, None
    b = sum(a * c for a, c in P) / sum(a * a for a, _ in P)
    return b, st.mean(abs(c - b * a) for a, c in P)


def slope(i, dollar=None, x=dp, **k):
    dollar = usd(i) if dollar is None else dollar
    b, _ = fit(x, i, dollar, **k); return b * x(i, dollar)


def best_of(cands, i, dollar=None, **k):
    """the candidate with the smallest miss on EARLIER quarters, with its own slope"""
    dollar = usd(i) if dollar is None else dollar
    z = min(((*fit(x, i, dollar, **k)[::-1], j) for j, x in enumerate(cands)))
    return z[1] * cands[z[2]](i, dollar), z[2]


def rivals(i, dollar=None):
    dollar = usd(i) if dollar is None else dollar
    a = lambda k: act(i - k, dollar)
    return {"zero": 0, "last quarter": a(1), "year ago": a(4), "last + change": 2 * a(1) - a(2),
            "last four": (a(1) + a(2) + a(3) + a(4)) / 4, "price slope": slope(i, dollar)}


ALL = [i for i in sorted(LAG) if LAG[i][2] == "first"]
CORE = [i for i in ALL if not 2020 <= i // 4 <= 2023]
E1619, E24, E2526 = ([i for i in CORE if a <= i // 4 <= b] for a, b in ((2016, 2019), (2024, 2024), (2025, 2026)))
SEEN = [idx(q) for q in ("2025Q1", "2025Q2", "2025Q3", "2026Q1", "2026Q2", "2026Q3")]
MID = [i for i in ALL if i not in CORE]
A = {i: act(i, usd(i)) for i in ALL}
SETS = (("counted 24", CORE), ("last 8", CORE[-8:]), ("2016-2019", E1619), ("2024", E24), ("2025-2026", E2526), ("not 2025-26", E1619 + E24), ("not seen", [i for i in CORE if i not in SEEN]))


def cmp(f, g, qs, w=None, a=A):
    """miss of f, miss of g, quarters f was closer; w = divisor of each quarter's miss"""
    w = w or {i: 1 for i in qs}
    ef, eg = ([abs(z[i] - a[i]) / w[i] for i in qs] for z in (f, g))
    return st.mean(ef), st.mean(eg), sum(x < y for x, y in zip(ef, eg))


def word(m, r, w, n):
    if n < 12: return "too few"
    return "caution" if m <= .9 * r and w >= n / 2 else "skip"


def show(label, f, g, w=None, a=A, unit="m", fmt="5.1f"):
    print(f"{label:44s}" + " | ".join((lambda m, r, n: f"{m:{fmt}} {r:{fmt}} {n:2d}/{len(qs)}")(*cmp(f, g, qs, w, a)) for _, qs in SETS), "|", word(*cmp(f, g, CORE, w, a), len(CORE)), "/ without 2025-26:", word(*cmp(f, g, E1619 + E24, w, a), len(E1619 + E24)))


MAIN = {i: formula(i) for i in ALL}; RV = {i: rivals(i) for i in ALL}; HARD = {i: RV[i]["price slope"] for i in ALL}
S1 = {i: formula(i, duty=None) for i in ALL}; S2 = {i: formula(i, shift=1) for i in ALL}
if __name__ == "__main__":
    print("1. REBUILD\nquarter  reported    main  no duty  month older  price slope")
    for i in ALL: print(f"{name(i)} {A[i]:9.0f} {MAIN[i]:8.1f} {S1[i]:8.1f} {S2[i]:9.1f} {HARD[i]:12.1f}")
    # against the first run, line by line
    bad = n = 0
    for l in open("out_first.txt", encoding="utf-8"):
        t = l.split()
        if len(t) > 12 and t[0][4:5] == "Q" and t[1] in ("EUR", "USD"):
            i = idx(t[0]); n += 1
            mine = [MAIN[i], S1[i], S2[i]]
            theirs = [float(x) for x in t[5:8]]
            sl = float(t[t.index("lead") - 3])
            bad += any(abs(x - y) > .06 for x, y in zip(mine + [HARD[i]], theirs + [sl]))
    print(f"quarters compared with out_first.txt: {n}, different by more than rounding: {bad}")
    print("\nmisses on the counted quarters:", {"main": round(st.mean(abs(MAIN[i] - A[i]) for i in CORE), 1), **{k: (round(cmp(MAIN, {i: RV[i][k] for i in CORE}, CORE)[1], 1), cmp(MAIN, {i: RV[i][k] for i in CORE}, CORE)[2]) for k in RV[CORE[0]]}})
    print("sign right:", sum(MAIN[i] * A[i] > 0 for i in CORE), "of 24; direction right:", sum((MAIN[i] - RV[i]["last quarter"]) * (A[i] - RV[i]["last quarter"]) > 0 for i in CORE), "of 24")
    print("\n2. BY ERA. Each cell: main miss, rival miss, main closer. Columns:", ", ".join(k for k, _ in SETS))
    show("main against the frozen hardest rival", MAIN, HARD)
    for k in ("last quarter", "last four", "zero", "year ago"): show("main against " + k, MAIN, {i: RV[i][k] for i in ALL})

    print("\n3. CURRENCY")
    REV = dict(zip(CORE, (1161, 1328, 1382, 1279, 1248, 1386, 1474, 1428, 1398, 1536, 1538, 1461, 1372, 1731, 1795, 1639, 1721, 1979, 2103, 2166, 2201, 2461, 2748, 2639)))
    show("misses as % of the quarter's revenue", MAIN, HARD, {i: REV[i] / 100 for i in CORE}, fmt="5.2f")
    for c, lab in ((False, "euros"), (True, "dollars")):
        f, g, a = {i: formula(i, c) for i in ALL}, {i: slope(i, c) for i in ALL}, {i: act(i, c) for i in ALL}
        show(f"everything in {lab}", f, g, a=a)
        show(f"  same, misses per tonne sold ({lab})", f, g, {i: KT(i) / 1000 for i in ALL}, a)
    for d, qs in (("euro", [i for i in CORE if not usd(i)]), ("dollar", [i for i in CORE if usd(i)])):
        m, r, w = cmp(MAIN, HARD, qs); print(f"{d} quarters alone ({len(qs)}): {m:.1f} {r:.1f} {w}/{len(qs)}")

    print("\n4. HARDER RIVALS (AFTER THE FREEZE)")
    lagc = [lambda i, c, L=L: dp(i, c, L) for L in range(4)]
    lagu = [lambda i, c, L=L: dp(i, c, L, inusd=True) for L in range(4)]
    win = [lambda i, c, L=L, B=B: dp(i, c, L, back=B) for L in range(3) for B in range(1, 7)]
    R = {}
    for lab, cs in (("lag 0-3 months and slope learned", lagc), ("same, dollar price", lagu), ("lag, look-back 1-6 months, slope learned", win)):
        z = {i: best_of(cs, i) for i in ALL}; R[lab] = {i: z[i][0] for i in ALL}
        show(lab, MAIN, R[lab]); print("     chosen:", [z[i][1] for i in CORE])
    for L in range(4): show(f"slope, lag fixed at {L} months", MAIN, {i: slope(i, x=lagc[L]) for i in ALL})
    R["slope from last 8 quarters only"] = {i: slope(i, last=8) for i in ALL}
    z = {i: best_of(lagc, i, last=8) for i in ALL}; R["lag and slope from last 8 quarters"] = {i: z[i][0] for i in ALL}
    z = {i: best_of(lagc, i, last=4, least=4) for i in ALL}; R["lag and slope from last 4 quarters"] = {i: z[i][0] for i in ALL}
    z = {i: best_of(lagc + [lambda i, c, L=L: dp(i, c, L, duty=1) for L in range(4)], i) for i in ALL}; R["lag, slope and duty or not learned"] = {i: z[i][0] for i in ALL}
    for k in list(R)[3:]: show(k, MAIN, R[k])
    b = [lambda i, c: (dp(i, c, 0) or 0) * (stock(i - 1) or 0) / 2 if KT(i - 1) and stock(i - 1) else None]
    R["slope x price change x stock months"] = {i: slope(i, x=b[0]) for i in ALL}; show("slope x price change x stock months", MAIN, R["slope x price change x stock months"])
    show("month-older formula against lag learned", S2, R["lag 0-3 months and slope learned"])

    print("\n5. FLAT STOCK AGES instead of the company's own stock days")
    GR = [1, 1.5, 2, 2.5, 3]
    for n in GR: show(f"main against same formula, flat {n} months", MAIN, {i: formula(i, n=n) for i in ALL})
    for n in GR: show(f"no duty: own stock days against flat {n}", S1, {i: formula(i, n=n, duty=None) for i in ALL})
    def learned(i, **k):
        P = [p for p in ALL + [idx("2015Q4"), idx("2016Q1"), idx("2016Q2"), idx("2016Q3")] if p < i and formula(p, n=2)]
        if len(P) < 3: return formula(i, n=2, **k)
        return formula(i, n=min(GR, key=lambda n: st.mean(abs(formula(p, usd(i), n=n, **k) - act(p, usd(i))) for p in P)), **k)
    FL = {i: learned(i) for i in ALL}; show("main against flat months learned before", MAIN, FL)
    FN = {i: learned(i, duty=None) for i in ALL}; show("no-duty main against flat, learned, no duty", S1, FN)

    print("\n6. DUTY")
    show("no duty against the frozen rival", S1, HARD); show("main against no duty", MAIN, S1)
    print("quarters whose winner against the frozen rival changes with the duty:", [(name(i), "won only with duty" if abs(MAIN[i] - A[i]) < abs(HARD[i] - A[i]) else "won only without") for i in CORE if (abs(MAIN[i] - A[i]) < abs(HARD[i] - A[i])) != (abs(S1[i] - A[i]) < abs(HARD[i] - A[i]))])
    print("money saved by the duty, quarter by quarter (>1):", {name(i): round(abs(S1[i] - A[i]) - abs(MAIN[i] - A[i]), 1) for i in CORE if abs(abs(S1[i] - A[i]) - abs(MAIN[i] - A[i])) > 1})
    D = dt.date; z0 = (D(2000, 1, 1), 0.)
    for lab, t in (("duty from the day it was signed", [z0, (D(2018, 3, 8), .1), (D(2025, 2, 10), .25), (D(2025, 6, 3), .5)]), ("half of each duty rise", [z0, (D(2018, 3, 23), .05), (D(2025, 3, 12), .125), (D(2025, 6, 4), .25)]), ("duty of 2018 only", RATES[:2]), ("duty of 2025 only", [z0, (D(2025, 3, 12), .25), (D(2025, 6, 4), .5)])):
        show(lab, {i: formula(i, duty=t) for i in ALL}, HARD)
    for lab, r in list(R.items()): show("no duty against: " + lab, S1, r)
    print("the 2018 duty, judged on 2018 to 2019 alone, main and no duty:", *(f"{st.mean(abs(z[i] - A[i]) for i in CORE if 2018 <= i // 4 <= 2019):.1f}" for z in (MAIN, S1)))

    print("\n7. NEIGHBOURS AND SINGLE QUARTERS")
    for lab, k in (("stock +0.5 month", .5), ("stock -0.5 month", -.5)): show(lab, {i: formula(i, n=stock(i - 1) + k) for i in ALL}, HARD)
    for k in (-.05, .05): show(f"US share {k:+.2f}", {i: formula(i, u=[s for d, s in SHARE if d <= fday(i)][-1] + k) for i in ALL}, HARD)
    old = {i: [s for d, s in SHARE if d <= dt.date(fday(i).year - 1, 6, 30)][-1] for i in ALL}
    show("US share of the report one year earlier", {i: formula(i, u=old[i]) for i in ALL}, HARD)
    show("tonnes of the same quarter a year ago", {i: formula(i, kt=KT(i - 4)) for i in ALL}, HARD)
    show("prices one month older (S2)", S2, HARD)
    r = [(cmp(MAIN, HARD, [j for j in CORE if j != i]), name(i)) for i in CORE]
    print("leave one out: main miss", *(f"{f(x[0][0] for x in r):.1f}" for f in (min, max)), "rival", *(f"{f(x[0][1] for x in r):.1f}" for f in (min, max)), "wins", min(x[0][2] for x in r), "to", max(x[0][2] for x in r), "of 23; words:", {word(*x[0], 23) for x in r})
    order = sorted(CORE, key=lambda i: abs(MAIN[i] - A[i]) - abs(HARD[i] - A[i]))
    for k in range(1, 8):
        rest = [i for i in CORE if i not in order[:k]]; m, h, w = cmp(MAIN, HARD, rest)
        print(f"  without the {k} best quarters ({name(order[k - 1])} out): {m:.1f} {h:.1f} {w}/{len(rest)} {word(m, h, w, len(rest))}")
    print("\n8. TIMING: US share in print on the forecast day for every counted quarter:", all(any(d <= fday(i) for d, _ in SHARE) for i in CORE), "| lead in days:", sorted((dt.date.fromisoformat(LAG[i][3]) - fday(i)).days for i in CORE))
