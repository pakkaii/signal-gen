"""Scorer for c_shenhua_power. Rules: frozen_choices.json. Prints percentages only, no revenue.
Reads data/revenue.csv, data/targets.csv, data/tariffs.csv and ../c_china_coal/volumes.csv.
Run: python -I -X utf8 score.py > out_first.txt"""
import csv, datetime as dt, math, pathlib, statistics as st
H = pathlib.Path(__file__).resolve().parent
D = dt.date.fromisoformat
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
LEAD = 5
LEFT_OUT = [qi(x) for x in ("2019Q1", "2019Q2", "2026Q2")]
rows = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf8")))

REV = {}                                    # (year-to-date quarter, kind) -> (print date, value); kind first | comp (year-ago column a year later)
for r in rows("revenue.csv"): REV[(qi(r["ytd"]), r["kind"])] = (D(r["printed"]), float(r["value"]))
TGT = {}                                    # year -> every printed version of the target; the newest in print is used (amendment 1)
for r in rows("targets.csv"): TGT.setdefault(int(r["year"]), []).append((D(r["printed"]), float(r["target"]), float(r["last_actual"])))
TAR = {qi(r["ytd"]): (D(r["printed"]), float(r["tariff"]), float(r["tariff_prior"])) for r in rows("tariffs.csv")}
VOL = {}
for r in csv.DictReader(open(H.parent / "c_china_coal" / "volumes.csv", encoding="utf8")):
    if r["company"] == "shenhua" and r["product"] == "power":
        VOL.setdefault(r["month"], (D(r["date"]), float(r["month_volume"] or "nan"), float(r["ytd_volume"] or "nan")))

def yvol(k):
    """Year-to-date electricity at the end of quarter k and the date of the notice that gives it."""
    y, m = k // 4, (k % 4 + 1) * 3
    a, b = f"{y}-{m:02d}", f"{y}-{m + 1:02d}"
    if a in VOL and VOL[a][2] == VOL[a][2]: return VOL[a][2], VOL[a][0]
    if b in VOL: return VOL[b][2] - VOL[b][1], VOL[b][0]      # June 2018: July's running total less July
    return None, None
def vspan(a, b):
    """Mean quarterly electricity over quarters a..b of one year."""
    e, s = yvol(b)[0], (yvol(a - 1)[0] if a % 4 else 0)
    return None if e is None or s is None else (e - s) / (b - a + 1)

def fleet(k): return "A" if k <= qi("2018Q4") else "mixed" if k == qi("2019Q1") else "B" if k <= qi("2026Q1") else "C"
def R(k, on, strict=True):
    """Average quarterly revenue of the shortest printed span that holds quarter k: (value, first quarter, last quarter) or None."""
    y, j = k // 4 * 4, k % 4 + 1
    has = lambda n: n == 0 or any((y + n - 1, w) in REV and REV[(y + n - 1, w)][0] <= on for w in ("first", "comp"))
    pts = [n for n in range(5) if has(n)]
    if strict and y == qi("2026Q1") and j >= 2: pts = [n for n in pts if n != 1]        # first quarter 2026 is on the old plants
    lo, hi = [n for n in pts if n < j], [n for n in pts if n >= j]
    if not lo or not hi: return None
    a, b = max(lo), min(hi)
    get = lambda n, w: 0.0 if n == 0 else REV[(y + n - 1, w)][1] if (y + n - 1, w) in REV and REV[(y + n - 1, w)][0] <= on else None
    for wa, wb in (("first", "first"), ("comp", "comp"), ("comp", "first"), ("first", "comp")):
        x, z = get(a, wa), get(b, wb)
        if x is not None and z is not None: return (z - x) / (b - a), y + a, y + b - 1
    return None

def forecasts(q, on, strict=True):
    fl = fleet if strict else (lambda k: "one")
    base = R(q - 1, on, strict)
    vq = vspan(q, q)
    if base is None or vq is None: return None
    B, a, b = base; vb = vspan(a, b); val = lambda k: (lambda x: x[0] if x else None)(R(k, on, strict))
    same = lambda x, y_: x is not None and y_ is not None
    ya = val(q - 4); ya_ok = ya if fl(q - 4) == fl(q - 1) else None
    prev = [val(k - 4) for k in range(a, b + 1)]; prev = sum(prev) / len(prev) if None not in prev else None
    growth = B / prev if prev and fl(q - 4) == fl(b - 4) else None
    def avg(n, back=1):
        v = [val(q - i) for i in range(back, back + n) if fl(q - i) == fl(q - 1)]; v = [x for x in v if x is not None]
        return sum(v) / len(v) if v else None
    steps = []
    for n in (1, 2, 3):
        x, p = val(q - 4 * n), [val(k - 4 * n) for k in range(a, b + 1)]
        if x and None not in p and len({fl(q - 4 * n)} | {fl(k - 4 * n) for k in range(a, b + 1)}) == 1: steps.append(math.log(x / (sum(p) / len(p))))
    ytd = max((k for k, w in REV if w == "first" and k < q and REV[(k, "first")][0] <= on), default=None)
    yg = REV[(ytd, "first")][1] / REV[(ytd - 4, "comp")][1] if ytd is not None and (ytd - 4, "comp") in REV else None
    four, eight = [val(q - i) for i in range(1, 5)], [val(q - i) for i in range(5, 9)]
    g4 = sum(four) / sum(eight) if None not in four + eight and len({fl(q - i) for i in range(1, 9)}) == 1 else None
    tk = max((k for k in TAR if k < q and TAR[k][0] <= on), default=None); tg = TAR[tk][1] / TAR[tk][2] if tk is not None else None
    s = {"last quarter": B, "year ago": ya_ok, "year ago x latest growth": ya * growth if ya and growth else None,
         "year ago x printed year-to-date growth": ya * yg if ya and yg else None,
         "year ago x four-quarter growth": ya * g4 if ya and g4 else None,
         "average of last 3": avg(3), "average of last 4": avg(4), "average of last 6": avg(6),
         "last quarter x usual season (up to 3 years)": B * math.exp(sum(steps) / len(steps)) if steps else None,
         "same quarter, last 2 years": (ya_ok + val(q - 8)) / 2 if ya_ok and val(q - 8) and fl(q - 8) == fl(q - 1) else None,
         "year ago x printed tariff change": ya_ok * tg if ya_ok and tg else None}
    days = lambda k: (dt.date(k // 4 + (k % 4 == 3), (k % 4 * 3 + 3) % 12 + 1, 1) - dt.date(k // 4, k % 4 * 3 + 1, 1)).days
    s["last quarter x number of days"] = B * days(q) / (sum(days(k) for k in range(a, b + 1)) / (b - a + 1))
    z = lambda k: s[k] if s[k] is not None else B
    s["half last, half year ago"] = (B + z("year ago")) / 2
    s["half last, half year ago x latest growth"] = (B + z("year ago x latest growth")) / 2
    s["half year ago, half year ago x latest growth"] = (z("year ago") + z("year ago x latest growth")) / 2
    s["half last, half average of last 4"] = (B + z("average of last 4")) / 2
    s["average of last 4 x usual season"] = None
    p4 = [val(q - 4 - i) for i in range(1, 5)]
    if ya and None not in p4 and len({fl(q - 4 - i) for i in range(0, 5)}) == 1: s["average of last 4 x usual season"] = z("average of last 4") * ya / (sum(p4) / 4)
    y, k = q // 4, q % 4; t = max((x for x in TGT.get(y, []) if x[0] <= on), default=None); rate = B / vb
    if t:
        s["guidance: year ago x target / last year's output"] = ya * t[1] / t[2] if ya else None
        rem = t[1] - (yvol(q - 1)[0] if k else 0)
        if rem > 0:
            s["guidance: rest of target spread evenly x last revenue per kWh"] = rem / (4 - k) * rate
            ly = [vspan(q - 4 + i, q - 4 + i) for i in range(4 - k)]
            if None not in ly: s["guidance: rest of target split as last year x last revenue per kWh"] = rem * ly[0] / sum(ly) * rate
    names = ["guidance: year ago x target / last year's output", "guidance: rest of target spread evenly x last revenue per kWh", "guidance: rest of target split as last year x last revenue per kWh"]
    for n in names: s.setdefault(n, None)
    fell = [n for n in s if s[n] is None]
    s = {n: (B if v is None else v) for n, v in s.items()}
    ours = B * vq / vb
    ra = R(q - 4, on, strict); va = vspan(ra[1], ra[2]) if ra else None
    yv = ra[0] * vq / va if ra and va else ours
    w = [(val(q - i), vspan(q - i, q - i)) for i in range(1, 5) if fl(q - i) == fl(q - 1)]
    w = [x for x in w if None not in x]
    short = {"year ago x yearly growth in electricity": yv, "average of ours and that": (ours + yv) / 2,
             "electricity x four-quarter revenue per kWh": vq * sum(x[0] for x in w) / sum(x[1] for x in w) if w and a == b else ours}
    return dict(ours=ours, base=B, simple=s, short=short, fell=fell, span=a != b)

def cases(strict=True, lead=LEAD):
    out = []
    for q in range(qi("2016Q1"), qi("2026Q3") + 1):
        if strict and q in LEFT_OUT: continue
        if (q, "first") not in REV: continue
        rd = REV[(q, "first")][0]; on = yvol(q)[1]; act = R(q, rd, strict)
        if act is None: continue
        if act[1] != act[2]: continue                          # the quarter did not stand alone on its results day
        if on is None or (rd - on).days < lead: continue
        f = forecasts(q, on, strict)
        if f: out.append(dict(q=q, a=act[0], lead=(rd - on).days, **f))
    return out

outside = lambda q: not 2020 <= q // 4 <= 2023
ms = lambda f, a: abs(f / a - 1) * 100
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    if mo <= .9 * mr and w / n >= .5: return "caution"
    return "skip"
def tally(C, ours, rival):
    m = [(ms(ours(c), c["a"]), ms(rival(c), c["a"])) for c in C]
    return sum(x < y for x, y in m), len(m), st.mean(x for x, _ in m), st.mean(y for _, y in m)
def line(name, C, ours, rival, flips=0):
    if not C: return print(f"  {name:62} none")
    w, n, a, b = tally(C, ours, rival); w8 = tally(C[-8:], ours, rival)
    print(f"  {name:62} won {w:2}/{n:<2} ours {a:5.1f}%  rival {b:5.1f}%  last 8: {w8[0]} ({w8[2]:.1f}% v {w8[3]:.1f}%)  {grade(w, n, w8[0], a, b)}")

if __name__ == "__main__":
    ALL = cases(); C = [c for c in ALL if outside(c["q"])]
    print(f"China Shenhua, power segment revenue. Counted quarters outside 2020 to 2023: {len(C)}: " + " ".join(qs(c["q"]) for c in C))
    print("days of lead:", " ".join(str(c["lead"]) for c in C), "| median", st.median(c["lead"] for c in C))
    ours = lambda c: c["ours"]; names = list(C[0]["simple"])
    rk = sorted(names, key=lambda n: st.mean(ms(c["simple"][n], c["a"]) for c in C))
    print("\nGRADE A: ours against each simple forecast that does not use the quarter's electricity (hardest first)")
    for n in rk: line(n + (f" [{sum(n in c['fell'] for c in C)} fell back]" if any(n in c["fell"] for c in C) else ""), C, ours, lambda c: c["simple"][n])
    hard = rk[0]; rv = lambda c: c["simple"][hard]; print("hardest:", hard)
    w, n, a, b = tally(C, ours, rv); w8 = tally(C[-8:], ours, rv)
    print(f"\nVERDICT (grade A): {grade(w, n, w8[0], a, b)}: {w} of {n}, {a:.2f}% against {b:.2f}%, last 8: {w8[0]}")
    f8 = [grade(w - 1, n, w8[0] - d, a, b) for d in (0, 1)]; print("with one win flipped (outside / inside the last 8):", f8)
    print("closest on any one quarter than every simple forecast at once:", sum(ms(c["ours"], c["a"]) < min(ms(v, c["a"]) for v in c["simple"].values()) for c in C), "of", len(C))
    print("\nGRADE B: ours against other ways of using the electricity (does not change the verdict)")
    for k in C[0]["short"]: line(k, C, ours, lambda c: c["short"][k])
    print("side versions against the hardest simple forecast")
    for k in C[0]["short"]: line(k, C, lambda c: c["short"][k], rv)
    print("\nVIEWS against the hardest simple forecast; (own hardest) = hardest picked again on that view")
    X = {"all quarters, 2020 to 2023 included": ALL, "2020 to 2023 only": [c for c in ALL if not outside(c["q"])], "before 2020": [c for c in C if c["q"] < qi("2020Q1")], "from 2024": [c for c in C if c["q"] > qi("2023Q4")]}
    no = lambda *L: [c for c in C if qs(c["q"]) not in L]
    X |= {"without 2018Q2 (no June notice)": no("2018Q2"), "without 2018Q2 and 2018Q3": no("2018Q2", "2018Q3"), "without 2024Q1 (base inside 2020 to 2023)": no("2024Q1"),
          "without all of 2024 (year ago inside 2020 to 2023)": no("2024Q1", "2024Q2", "2024Q3", "2024Q4"),
          "without quarters whose base is a half-year": [c for c in C if not c["span"]], "without 2019 and 2026 (plant changes)": [c for c in C if c["q"] // 4 not in (2019, 2026)]}
    N = [c for c in cases(False) if outside(c["q"])]; X["left-out quarters put back, no plant rule"] = N
    X["lead of 1 day is enough"] = [c for c in cases(True, 1) if outside(c["q"])]
    for k, v in X.items():
        line(k, v, ours, rv)
        if len(v) > 1:
            h = min(names, key=lambda n: st.mean(ms(c["simple"][n], c["a"]) for c in v))
            if h != hard: line(f"   (own hardest: {h})"[:62], v, ours, lambda c: c["simple"][h])
    print("\nLEAVE ONE OUT:", {qs(c["q"]): g for c in C for g in [(lambda D_: (lambda t, u: grade(t[0], t[1], u[0], t[2], t[3]))(tally(D_, ours, rv), tally(D_[-8:], ours, rv)))([x for x in C if x is not c])] if g != grade(w, n, w8[0], a, b)} or "no change")
    dirn = [(c["ours"] > c["base"]) == (c["a"] > c["base"]) for c in C]; print("direction from last quarter right:", sum(dirn), "of", len(dirn))
    big = sorted(C, key=lambda c: -abs(c["a"] / c["base"] - 1))[:len(C) // 3]; line("third of quarters that moved most", big, ours, rv)
    e = [(c["ours"] / c["a"] - 1) * 100 for c in C]; print(f"average signed miss {st.mean(e):+.1f}%; last 8 {st.mean(e[-8:]):+.1f}%")
    print("\nQUARTER BY QUARTER (misses, signed, %)")
    for c in ALL:
        x, y = (c["ours"] / c["a"] - 1) * 100, (rv(c) / c["a"] - 1) * 100
        print(f"  {qs(c['q'])} lead {c['lead']:2}  moved {(c['a'] / c['base'] - 1) * 100:+6.1f}  ours {x:+6.1f}  hardest {y:+6.1f}  {'won' if abs(x) < abs(y) else 'lost'}{'' if outside(c['q']) else '  (not counted)'}{'  half-year base' if c['span'] else ''}")
    print("\nput back (no plant rule):")
    for c in N:
        if c["q"] in LEFT_OUT: print(f"  {qs(c['q'])} ours {(c['ours'] / c['a'] - 1) * 100:+.1f}  hardest {(rv(c) / c['a'] - 1) * 100:+.1f}")
    # side version 3: half-years
    print("\nSIDE: HALF-YEARS, last half x growth in electricity")
    def half(y, h, on):
        a = REV.get((y * 4 + 1, "first")); b = REV.get((y * 4 + 3, "first"))
        if h == 1: return a[1] if a and a[0] <= on else None
        return b[1] - a[1] if a and b and b[0] <= on else None
    def hv(y, h): x, z = yvol(y * 4 + 1)[0], yvol(y * 4 + 3)[0]; return x if h == 1 else z - x if x and z else None
    T = []
    for y in range(2010, 2027):
        for h in (1, 2):
            if (y, h) in ((2019, 1), (2019, 2), (2026, 1)): continue
            k = y * 4 + (1 if h == 1 else 3)
            if (k, "first") not in REV or yvol(k)[1] is None: continue
            rd, on = REV[(k, "first")][0], yvol(k)[1]
            if (rd - on).days < LEAD: continue
            seq = [(y, h)]
            for _ in range(4): a_, b_ = seq[-1]; seq.append((a_, 1) if b_ == 2 else (a_ - 1, 2))
            act = half(y, h, rd); r = [half(*x, on) for x in seq]; v = [hv(*x) for x in seq]
            if act is None or r[1] is None or None in v[:2]: continue
            g = r[2] * r[1] / r[3] if None not in (r[1], r[2], r[3]) else r[1]; ya = r[2] if r[2] is not None else r[1]
            T.append(dict(q=k, a=act, ours=r[1] * v[0] / v[1], simple={"last half": r[1], "year ago": ya, "year ago x latest growth": g, "half last, half year ago": (r[1] + ya) / 2}))
    TC = [c for c in T if outside(c["q"])]
    for n in TC[0]["simple"]: line(n, TC, ours, lambda c: c["simple"][n])
