"""Independent review, 28 December 2026. Own reader, own arithmetic; score.py and make_*.py are not imported.
Reads the exchange's files in data/ (local). Prints misses, counts and equal / different only, never a figure of the exchange's by period."""
import csv
import math
import pathlib
import statistics as st

import openpyxl

D = pathlib.Path(__file__).resolve().parent / "data"
print("INDEPENDENT REVIEW OF THE WARSAW EXCHANGE TEST. Rebuilt with own code.\n")


def num(x):
    return float(x) if isinstance(x, (int, float)) else None


def step(q, n):
    k = int(q[:4]) * 4 + int(q[-1]) - 1 + n
    return "%dQ%d" % (k // 4, k % 4 + 1)


# ---------------------------------------------------------------- 1. volumes: rows found by their order under each market's heading
FIELDS = ("total", "book", "block", "ncbook", "ncblock", "pspot", "pfwd", "gspot", "gfwd", "cspot", "cfwd")


def sheet(path):
    """{field: (month, month a year ago, year to date, year to date a year ago)} plus days (from value / daily average)"""
    rows = [[c.value for c in r[:6]] for r in openpyxl.load_workbook(path, data_only=True).worksheets[0].iter_rows()]
    lab = [str(r[0] or "").strip() for r in rows]
    at = lambda text, start=0: next(i for i in range(start, len(rows)) if lab[i].startswith(text))
    pick = lambda i: tuple(num(rows[i][c]) for c in (1, 2, 4, 5))
    m, n = at("Główny Rynek"), at("NewConnect")
    p, c, g = at("Energia elektryczna"), at("Prawa majątkowe"), at("Gaz ziemny")
    out = {"total": pick(m + 2), "book": pick(m + 3), "block": pick(m + 4), "ncbook": pick(n + 3), "ncblock": pick(n + 4),
           "pspot": pick(p + 1), "pfwd": pick(p + 2), "gspot": pick(g + 1), "gfwd": pick(g + 2), "cspot": pick(c + 1)}
    out["cfwd"] = pick(c + 2) if "terminowe" in lab[c + 2] else (0, 0, 0, 0)
    out["cfwd"] = tuple(x or 0 for x in out["cfwd"])
    for i, t in ((m + 2, "łącznie"), (m + 3, "arkusz"), (m + 4, "pakiet"), (n + 3, "arkusz"), (p + 1, "spot"), (p + 2, "termin"), (g + 1, "spot"), (g + 2, "termin"), (c + 1, "spot")):
        assert t in lab[i], (path.name, i, lab[i])
    w = at("WIG na koniec", m)
    a = at("Średnie dzienne", m)
    assert a < n
    out["wig"] = pick(w)
    out["days"] = tuple(round(x / y) for x, y in zip(out["book"], pick(a + 1)))
    return out


S = {p.stem: sheet(p) for p in sorted((D / "files").glob("*.xlsx"))}
apr = sheet(D / "extra" / "2024-04.xlsx")
YTD, MON, WIG = {}, {}, {}
for q, s in S.items():
    YTD[q] = {f: s[f][2] for f in FIELDS + ("days",)}
    MON[q] = {f: s[f][0] for f in FIELDS + ("days",)}
    WIG[q] = s["wig"][0]
for k in "1234":        # 2016 from the comparison columns of the 2017 files
    s = S["2017Q" + k]
    YTD["2016Q" + k] = {f: s[f][3] for f in FIELDS + ("days",)}
    MON["2016Q" + k] = {f: s[f][1] for f in FIELDS + ("days",)}
    WIG["2016Q" + k] = s["wig"][1]
YTD["2024Q1"] = {f: apr[f][2] - apr[f][0] for f in FIELDS + ("days",)}
MON["2024Q1"] = {f: S["2025Q1"][f][1] for f in FIELDS + ("days",)}       # only for list 1 no. 7 and list 2
WIG["2024Q1"] = S["2025Q1"]["wig"][1]
V = {q: {f: YTD[q][f] - (YTD[step(q, -1)][f] if q[-1] != "1" else 0) for f in FIELDS + ("days",)} for q in sorted(YTD)}

print("1. VOLUMES")
print("  files read:", len(S), "quarter-end files and April 2024; quarters built:", len(V))
T = {r["quarter"]: r for r in csv.DictReader(open(D / "volumes.csv", encoding="utf-8"))}
pair = dict(book="main_book", block="main_block", ncbook="nc_book", ncblock="nc_block", pspot="power_spot", pfwd="power_fwd", gspot="gas_spot", gfwd="gas_fwd", cspot="cert_spot", cfwd="cert_fwd", days="sessions")
same = diff = 0
for q in V:
    for f, g in pair.items():
        a, b = V[q][f], float(T[q][g])
        if abs(a - b) <= max(1e-6 * abs(b), .6):
            same += 1
        else:
            diff += 1
            print("   DIFFERENT", q, f)
print(f"  my reader against the tester's table: {same} entries equal, {diff} different (quarters: {sorted(V) == sorted(T)})")
print("  largest gap between total and book + blocks:", "%.4f%%" % max(100 * abs(s[a][2] / (s["book"][2] + s["block"][2]) - 1) for s in S.values() for a in ("total",)))
gaps = {f: 100 * (YTD["2024Q1"][f] / S["2025Q1"][f][3] - 1) for f in FIELDS if S["2025Q1"][f][3]}
print("  2024Q1 built from the April 2024 file against the comparison column printed a year later, largest gap:", "%.3f%%" % max(map(abs, gaps.values())), "| days equal:", YTD["2024Q1"]["days"] == S["2025Q1"]["days"][3])
rev = []
for q, s in S.items():
    y = "%dQ%s" % (int(q[:4]) + 1, q[-1])
    if y in S:
        rev += [(abs(S[y][f][3] / s[f][2] - 1), q, f) for f in FIELDS if s[f][2]]
rev.sort(reverse=True)
print("  same number printed a year later:", len(rev), "pairs,", sum(r[0] > .005 for r in rev), "moved by more than 0.5%:", [(q, f, "%.1f%%" % (100 * r)) for r, q, f in rev if r > .005])
ok = bad = 0
for r in csv.DictReader(open(D / "review_volumes_typed.csv", encoding="utf-8")):
    q, f, v = r["quarter"], r["field"], float(r["value"])
    src = V if r["kind"] == "quarter" else YTD
    dec = .05 + 1e-9
    if f == "main_total_bn":
        got = src[q]["total"] / 1e9
    elif f == "book_yoy_pct":
        got = 100 * (YTD[q]["book"] / YTD["%d%s" % (int(q[:4]) - 1, q[4:])]["book"] - 1)
    else:
        got = (YTD[q]["cspot"] + YTD[q]["cfwd"] if f == "cert" else YTD[q][{"power_spot": "pspot", "power_fwd": "pfwd", "gas_spot": "gspot", "gas_fwd": "gfwd"}[f]]) / 1e6
    if abs(got - v) <= dec:
        ok += 1
    else:
        bad += 1
        print(f"   volume in the periodic report differs from the file: {q} {f} by {100 * (got / v - 1):+.1f}% ({r['where']})")
print(f"  trading printed in the periodic reports, typed by the reviewer from the pages: {ok} agree to the last printed digit, {bad} do not")

# ---------------------------------------------------------------- 2. revenue
print("\n2. REVENUE")
ws = openpyxl.load_workbook(D / "workbook.xlsx", data_only=True)["Rachunek wyników"]
name = {}
for r in range(5, 40):
    name.setdefault(str(ws.cell(r, 2).value or "").strip(), []).append(r)
row = {"A": name["Akcje i inne instrumenty o charakterze udziałowym"][0], "trade": name["Obsługa obrotu"][1], "settle": name["Rozliczenia transakcji"][0],
       "certs": name["Obrót prawami majątkowymi do świadectw pochodzenia"][0], "farm": name["Obrót towarami rolno-spożywczymi"][0], "other": name["Inne opłaty od uczestników rynku"][1]}
pw, gs = name["Obrót energią elektryczną"][0], name["Obrót gazem"][0]
R = {}
for c in range(3, ws.max_column + 1):
    h = ws.cell(4, c).value
    if h is None:
        continue
    if hasattr(h, "year"):
        y, m = h.year, h.month
    else:
        t = str(h).split(".")
        if len(t) < 3 or not t[1].isdigit():
            continue
        y, m = int(t[2][:4]), int(t[1])
    z = lambda r: num(ws.cell(r, c).value) or 0.0
    q = f"{y}Q{m // 3}"
    x = {k: z(r) for k, r in row.items()}
    x.update(pspot=z(pw + 1), pfwd=z(pw + 2) + z(pw + 3), gspot=z(gs + 1), gfwd=z(gs + 2) + z(gs + 3))
    R[q] = x              # the quarterly block stands right of the yearly one, so a later column wins
TR = {r["quarter"]: r for r in csv.DictReader(open(D / "revenue.csv", encoding="utf-8"))}
qs = [step("2016Q1", i) for i in range(43)]
print("  my reading of the workbook against the tester's table, 2016Q1 to 2026Q3, shares, trading and settlement:",
      "all equal" if all(abs(R[q][a] - float(TR[q][b])) < .6 for q in qs for a, b in (("A", "shares"), ("trade", "trading"), ("settle", "settlement"))) else "DIFFERENT")
typed = [r for r in csv.DictReader(open(D / "review_typed.csv", encoding="utf-8"))]
cum = {}
alone = {}
for r in typed:
    for k, f in (("A", "shares"), ("trade", "trading"), ("settle", "settlement")):
        if r[f]:
            (alone if (r["months"] == "3" and r["quarter"][-1] != "1") else cum)[(r["quarter"], k)] = float(r[f])
P = {}
for (q, k), v in cum.items():
    p = (step(q, -1), k)
    if q[-1] == "1":
        P[(q, k)] = v
    elif p in cum:
        P[(q, k)] = v - cum[p]
for key, v in alone.items():
    if key in P and abs(P[key] - v) > 1.01:
        print("   a quarter printed alone differs from the subtraction", key)
    P.setdefault(key, v)
COUNT = [step("2017Q1", i) for i in range(12)] + [step("2024Q1", i) for i in range(11)]
for k, nm in (("A", "shares"), ("trade", "commodity trading"), ("settle", "settlement")):
    have = [q for q in COUNT if (q, k) in P]
    d = [q for q in have if abs(P[(q, k)] - R[q][k]) > 1.51]
    print(f"  {nm}: typed from papers on disk for {len(have)} of 23 counted quarters, equal to the workbook in {len(have) - len(d)}, different {d}, not on any paper {[q for q in COUNT if q not in have]}")
print("  fourth quarters by subtraction, shares:", {q: ("equal" if abs(P[(q, 'A')] - R[q]['A']) <= 1.51 else "DIFFERENT") if (q, 'A') in P else "workbook only" for q in COUNT if q[-1] == "4"})

# ---------------------------------------------------------------- 3. the two scores
F = .75
A = {q: x["A"] for q, x in R.items()}
B = {q: x["trade"] + x["settle"] for q, x in R.items()}
for q in V:
    V[q]["mine"] = V[q]["book"] + V[q]["ncbook"]
    V[q]["certs"] = V[q]["cspot"] + V[q]["cfwd"]
LN = ("pspot", "pfwd", "gspot", "gfwd", "certs")


def part(g, f=F):
    return 1 + f * (g - 1)


def main_a(q, f=F, what="mine"):
    p = step(q, -1)
    return A[p] * part(V[q][what] / V[p][what], f)


def main_b(q, hold=()):
    p = step(q, -1)
    new = {k: R[p][k] * (V[q][k] / V[p][k] if k not in hold and R[p][k] and V[p][k] else 1) for k in LN}
    return sum(new.values()) + R[p]["farm"] + R[p]["other"] + R[p]["settle"] * sum(new.values()) / sum(R[p][k] for k in LN)


def level(q):
    return (WIG[q] + WIG.get(step(q, -1), WIG[q])) / 2


def g(q, b, days=True, index=True):
    return (V[q]["days"] / V[b]["days"] if days else 1) * (level(q) / level(b) if index else 1)


def common(S, q):
    L = [S[step(q, -i)] for i in range(9)]
    ratio = [L[i] / L[i + 4] for i in range(1, 5)]
    sea = st.mean(S[step(q, -4 * k)] / S[step(q, -4 * k - 1)] for k in (1, 2, 3))
    r = {"last quarter": L[1], "year ago": L[4], "half and half": (L[1] + L[4]) / 2, "year ago x latest growth": L[4] * ratio[0],
         "average of last 3": st.mean(L[1:4]), "average of last 4": st.mean(L[1:5]), "average of last 6": st.mean(L[1:7]),
         "last quarter x season": L[1] * sea, "half season, half growth": (L[1] * sea + L[4] * ratio[0]) / 2, "year ago x average growth of 4": L[4] * st.mean(ratio)}
    return r, sea


def frozen_a(q):
    r, _ = common(A, q)
    p, y = step(q, -1), step(q, -4)
    for n, d, i in (("days", 1, 0), ("index", 0, 1), ("days x index", 1, 1)):
        r[f"last quarter x {n}"] = A[p] * g(q, p, d, i)
        r[f"last quarter x {n}, 0.75"] = A[p] * part(g(q, p, d, i))
    r["half and half, each x days x index"] = (A[p] * g(q, p) + A[y] * g(q, y)) / 2
    return r


def pace(q):
    p = step(q, -1)
    m = MON[p]
    return ((m["book"] + m["ncbook"]) / m["days"]) / (V[p]["mine"] / V[p]["days"])


def learned(q):
    xy = []
    b = step(q, -1)
    while b >= "2016Q2":
        a = step(b, -1)
        xy.append((math.log(g(b, a)), math.log(A[b] / A[a])))
        b = a
    return F if len(xy) < 8 else sum(x * y for x, y in xy) / sum(x * x for x, _ in xy)


def new_a(q):
    """list 1 of review_candidates.md"""
    p, y = step(q, -1), step(q, -4)
    r0, sea = common(A, q)
    d, end = V[q]["days"] / V[p]["days"], WIG[q] / WIG[p]
    r = {}
    for t, f in (("", 1), (", 0.75", F)):
        r["1 last quarter x index at quarter's end" + t] = A[p] * part(end, f)
        r["1 last quarter x days x index at quarter's end" + t] = A[p] * part(end * d, f)
        r["2 year ago x days x index" + t] = A[y] * part(g(q, y), f)
        for n in (2, 3, 4):
            r[f"4 average of last {n}, each x days x index" + t] = st.mean(A[step(q, -i)] * part(g(q, step(q, -i)), f) for i in range(1, n + 1))
        r["5 last quarter x season x index" + t] = A[p] * sea * part(level(q) / level(p), f)
        r["7 pace of the month before the quarter x days" + t] = A[p] * part(pace(q) * d, f)
        r["7 pace of the month before x days x index" + t] = A[p] * part(pace(q) * d * level(q) / WIG[p], f)
    r["7 half the pace step x days"] = A[p] * d * (1 + pace(q)) / 2
    r["3 half and half, each x days x index, 0.75"] = (A[p] * part(g(q, p)) + A[y] * part(g(q, y))) / 2
    r["6 last quarter x (days x index) at a learned power"] = A[p] * g(q, p) ** learned(q)
    r["8 middle of three"] = st.median((A[p] * g(q, p), A[y] * g(q, y), r0["average of last 4"]))
    return r


def new_b(q):
    p = step(q, -1)
    m, v = MON[p], V[p]
    mm = dict(pspot=m["pspot"], pfwd=m["pfwd"], gspot=m["gspot"], gfwd=m["gfwd"], certs=m["cspot"] + m["cfwd"])
    new = {k: R[p][k] * ((mm[k] / m["days"]) / (v[k] / v["days"]) * V[q]["days"] / v["days"] if v[k] and R[p][k] else 1) for k in LN}
    return {"7 pace of the month before the quarter, line by line": sum(new.values()) + R[p]["farm"] + R[p]["other"] + R[p]["settle"] * sum(new.values()) / sum(R[p][k] for k in LN),
            "average of last 2": (B[p] + B[step(q, -2)]) / 2,
            "8 middle of three": st.median((B[p], B[step(q, -4)], st.mean(B[step(q, -i)] for i in range(1, 5))))}


def word(m, h, Q, flip=True):
    n = len(Q)
    if n < 12:
        return "too few"
    w = [m[q] < h[q] for q in Q]
    a, b = st.mean(m[q] for q in Q), st.mean(h[q] for q in Q)
    if sum(w) >= .7 * n and sum(w[-8:]) >= 5 and a < b:
        if flip and not (sum(w) - 1 >= .7 * n and sum(w[-8:]) - 1 >= 5):
            return "build with caution (one flip loses the pass)"
        return "worth building"
    return "build with caution" if a <= .9 * b and sum(w) >= n / 2 else "skip"


def miss(S, fn, Q):
    return {q: abs(fn(q) / S[q] - 1) for q in Q}


ALL = [step("2017Q1", i) for i in range(39)]
first = {}
for l in open(pathlib.Path(__file__).resolve().parent / "out_first.txt", encoding="utf-8"):
    first.setdefault("B" if "LINE B" in l or "B" in first else "A", []).append(l)


def show(line, S, mainf, frozen, extra):
    print("\n" + "=" * 90 + f"\n3. {line}")
    m = miss(S, mainf, ALL)
    fr = {k: {q: abs(frozen(q)[k] / S[q] - 1) for q in ALL} for k in frozen("2026Q3")}
    hard = min(fr, key=lambda k: st.mean(fr[k][q] for q in COUNT))
    h = fr[hard]
    txt = "".join(first["A" if S is A else "B"])
    agree = sum(f"{100 * (mainf(q) / S[q] - 1):+6.1f}%  {100 * h[q]:5.1f}%" in next(l for l in txt.splitlines() if l.strip().startswith(q)) for q in ALL)
    print(f"  rebuilt quarters equal to out_first.txt (our signed miss and the rival's): {agree} of 39")
    print(f"  hardest frozen rival: {hard}")

    def lineout(t, Q, mm=m, hh=h):
        print(f"  {t:58s}won {sum(mm[q] < hh[q] for q in Q):2d} of {len(Q):2d}  {100 * st.mean(mm[q] for q in Q):5.2f}% against {100 * st.mean(hh[q] for q in Q):5.2f}%  last 8: {sum(mm[q] < hh[q] for q in Q[-8:])}  {word(mm, hh, Q)}")
    lineout("counted", COUNT)
    print("  --- rivals added in review (list 1). They can lower the verdict, never raise it")
    ex = {k: {q: abs(extra(q)[k] / S[q] - 1) for q in COUNT} for k in extra("2026Q3")}
    for k in sorted(ex, key=lambda k: st.mean(ex[k].values())):
        lineout("  " + k, COUNT, hh=ex[k])
    pool = {**{k: v for k, v in fr.items()}, **ex}
    print("  all", len(pool), "no-signal rivals, fewest wins of ours against any:", min((sum(m[q] < v[q] for q in COUNT), k) for k, v in pool.items()))
    print("  words against each of them:", {w: sum(word(m, v, COUNT) == w for v in pool.values()) for w in {word(m, v, COUNT) for v in pool.values()}})
    print("  won against the closest of ALL of them at once:", sum(m[q] < min(v[q] for v in pool.values()) for q in COUNT), "of 23")
    print("  --- parts of the record, each against the rival that is hardest in that part")
    for t, Q in (("2016 to 2019 (all counted quarters are 2017 to 2019)", COUNT[:12]), ("since 2024 alone", COUNT[12:]), ("2020 to 2023, not counted", [q for q in ALL if q not in COUNT]), ("all 39", ALL),
                 ("without the three whose file date is unproven", [q for q in COUNT if q not in ("2017Q1", "2017Q2", "2017Q3")]),
                 ("the same, and without 2024Q1 (shown 14 days early only)", [q for q in COUNT if q not in ("2017Q1", "2017Q2", "2017Q3", "2024Q1")]),
                 ("without 2025Q4 (workbook only) and 2026Q1 (built on it)", [q for q in COUNT if q not in ("2025Q4", "2026Q1")]),
                 ("without the six half-year quarters seen before the score", [q for q in COUNT if q[:4] < "2020" or q in ("2024Q3", "2024Q4", "2025Q3", "2025Q4", "2026Q3")]),
                 ("without those and 2018Q1 to Q3 (partly seen)", [q for q in COUNT if q not in ("2018Q1", "2018Q2", "2018Q3") and (q[:4] < "2020" or q in ("2024Q3", "2024Q4", "2025Q3", "2025Q4", "2026Q3"))])):
        kk = min(fr, key=lambda k: st.mean(fr[k][q] for q in Q))
        lineout(t, Q, hh=fr[kk])
        print(" " * 60 + kk)
    print("  each counted quarter left out in turn:", {w: n for w, n in ((w, [word(m, h, [q for q in COUNT if q != x]) for x in COUNT].count(w)) for w in ("worth building", "build with caution (one flip loses the pass)", "build with caution", "skip")) if n})
    Q = COUNT
    for n in range(1, 6):
        close = sorted((q for q in Q if m[q] < h[q]), key=lambda q: h[q] - m[q])[:n]
        mm = dict(m)
        for q in close:
            mm[q] = h[q]
        print(f"  the {n} closest win{'s' if n > 1 else ''} turned into {'losses' if n > 1 else 'a loss'}: won {sum(mm[q] < h[q] for q in Q)}, {word(mm, h, Q, flip=False)}")
    best = sorted(Q, key=lambda q: m[q] - h[q])
    for n in (3, 5):
        lineout(f"without our {n} best quarters", [q for q in Q if q not in best[:n]])
    gain = [h[q] - m[q] for q in Q]
    print(f"  mean gain {100 * st.mean(gain):.1f} points, standard error {100 * st.stdev(gain) / len(gain) ** .5:.1f}")
    return m, h, fr


ma, ha, fa = show("SHARES", A, main_a, frozen_a, new_a)
mb, hb, fb = show("COMMODITIES", B, main_b, lambda q: common(B, q)[0], new_b)

# ---------------------------------------------------------------- 4. second grade
print("\n" + "=" * 90 + "\n4. SECOND GRADE, SHARES: forms that use this quarter's trading (they do not touch the verdict)")


def two(q, f=1):
    p = step(q, -1)
    v = (V[q]["mine"] - MON[q]["book"] - MON[q]["ncbook"]) / (V[q]["days"] - MON[q]["days"])
    return A[p] * part(v * V[q]["days"] / V[p]["mine"], f)


def last(q, f=1):
    p = step(q, -1)
    v = (MON[q]["book"] + MON[q]["ncbook"]) / MON[q]["days"]
    return A[p] * part(v * V[q]["days"] / V[p]["mine"], f)


for t, fn in (("one for one (last quarter x growth in trading)", lambda q: main_a(q, 1)), ("blocks included, 0.75", lambda q: A[step(q, -1)] * part((V[q]["total"] + V[q]["ncbook"] + V[q]["ncblock"]) / (V[step(q, -1)]["total"] + V[step(q, -1)]["ncbook"] + V[step(q, -1)]["ncblock"]))),
              ("main market 'total' row, one for one", lambda q: main_a(q, 1, "total")), ("first two months only", two), ("first two months only, 0.75", lambda q: two(q, F)), ("last month only", last), ("last month only, 0.75", lambda q: last(q, F))):
    x = miss(A, fn, COUNT)
    print(f"  {t:50s} its miss {100 * st.mean(x.values()):5.2f}% | ours beats it in {sum(ma[q] < x[q] for q in COUNT):2d} of 23 (last 8: {sum(ma[q] < x[q] for q in COUNT[-8:])}): {word(ma, x, COUNT)} | itself against the hardest rival: {sum(x[q] < ha[q] for q in COUNT)}, {word(x, ha, COUNT)}")
for t, f in (("0.5", .5), ("0.65", .65), ("0.75", .75), ("0.9", .9), ("1", 1), ("1.1", 1.1)):
    x = miss(A, lambda q: main_a(q, f), COUNT)
    print(f"  fraction {t:5s} miss {100 * st.mean(x.values()):.2f}%  won {sum(x[q] < ha[q] for q in COUNT)}  {word(x, ha, COUNT)}")
print("  one for one, by part: 2017 to 2019 %.2f%%, since 2024 %.2f%%" % tuple(100 * st.mean(abs(main_a(q, 1) / A[q] - 1) for q in Q) for Q in (COUNT[:12], COUNT[12:])))
print("\n  COMMODITIES, second grade")
for t, fn in (("certificates held at last quarter", lambda q: main_b(q, ("certs",))),):
    x = miss(B, fn, COUNT)
    print(f"  {t:50s} its miss {100 * st.mean(x.values()):5.2f}% | ours beats it in {sum(mb[q] < x[q] for q in COUNT)} of 23: {word(mb, x, COUNT)} | itself against the hardest rival: {sum(x[q] < hb[q] for q in COUNT)}, {word(x, hb, COUNT)}")

# ---------------------------------------------------------------- 4b. the verdict against the hardest forecast of both lists
print("\n" + "=" * 90 + "\n4b. SHARES AGAINST THE HARDEST FORECAST OF BOTH LISTS (smallest average miss, no trading of this quarter used)")
K = "7 pace of the month before x days x index, 0.75"
hn = {q: abs(new_a(q)[K] / A[q] - 1) for q in ALL}
for t, Q in (("counted: THE VERDICT", COUNT), ("2017 to 2019", COUNT[:12]), ("since 2024", COUNT[12:]), ("last 8", COUNT[-8:]), ("2020 to 2023, not counted", [q for q in ALL if q not in COUNT]),
             ("without 2017Q1 to Q3 (file dates unproven)", COUNT[3:]), ("without 2025Q4 and 2026Q1", [q for q in COUNT if q not in ("2025Q4", "2026Q1")]),
             ("without the six quarters seen before the score", [q for q in COUNT if q[:4] < "2020" or q in ("2024Q3", "2024Q4", "2025Q3", "2025Q4", "2026Q3")])):
    print(f"  {t:50s}won {sum(ma[q] < hn[q] for q in Q):2d} of {len(Q):2d}  {100 * st.mean(ma[q] for q in Q):5.2f}% against {100 * st.mean(hn[q] for q in Q):5.2f}%  {word(ma, hn, Q)}")
print("  quarters we lose:", [q for q in COUNT if ma[q] >= hn[q]], "| our lead or gap there in points:", ["%.1f" % (100 * (ma[q] - hn[q])) for q in COUNT if ma[q] >= hn[q]])
print("  each counted quarter left out in turn:", {w: n for w, n in ((w, [word(ma, hn, [q for q in COUNT if q != x]) for x in COUNT].count(w)) for w in ("worth building", "build with caution (one flip loses the pass)", "build with caution", "skip")) if n})
z = {q: (0 if q == max((x for x in COUNT if ma[x] >= hn[x]), key=lambda x: hn[x] - ma[x]) else ma[q]) for q in COUNT}
print("  with one loss turned into a win:", sum(z[q] < hn[q] for q in COUNT), word(z, hn, COUNT))
z1 = sorted((q for q in COUNT if ma[q] < hn[q]), key=lambda q: hn[q] - ma[q])
print("  wins that could turn into losses before it falls to skip:", next(n for n in range(1, 17) if word({q: (hn[q] if q in z1[:n] else ma[q]) for q in COUNT}, hn, COUNT, flip=False) == "skip"))
print("  mean gain %.1f points, standard error %.1f" % (100 * st.mean(hn[q] - ma[q] for q in COUNT), 100 * st.stdev([hn[q] - ma[q] for q in COUNT]) / 23 ** .5))
for t, f in (("0.65", .65), ("0.75", .75), ("0.9", .9), ("one for one", 1)):
    x = miss(A, lambda q: main_a(q, f), COUNT)
    print(f"  our formula with fraction {t:12s} won {sum(x[q] < hn[q] for q in COUNT)} of 23, {100 * st.mean(x.values()):.2f}%  {word(x, hn, COUNT)}   (information only)")
fr2 = {}
for f in (.5, .6, .65, .7, .75, .8, .85, .9, 1):
    y = {q: abs(A[step(q, -1)] * part(pace(q) * V[q]["days"] / V[step(q, -1)]["days"] * level(q) / WIG[step(q, -1)], f) / A[q] - 1) for q in COUNT}
    fr2[f] = "%d wins, %.1f%%" % (sum(ma[q] < y[q] for q in COUNT), 100 * st.mean(y.values()))
print("  the same rival with other fractions (information only):", fr2)

# ---------------------------------------------------------------- 5. how much is bookkeeping; the fee per zloty
print("\n5. BOOKKEEPING AND FEES")
fee = {q: A[q] / V[q]["mine"] for q in V if q in A}
ch = {q: 100 * (fee[q] / fee[step(q, -1)] - 1) for q in COUNT}
print("  revenue per zloty of order-book trading, change on the quarter before: average size %.1f%%, largest %.1f%% (%s)" % (st.mean(map(abs, ch.values())), max(ch.values(), key=abs), max(ch, key=lambda q: abs(ch[q]))))
print("  size of the change in trading itself on the quarter before: average %.1f%%" % (100 * st.mean(abs(V[q]["mine"] / V[step(q, -1)]["mine"] - 1) for q in COUNT)))
print("  fee per zloty in 2026: largest change in one quarter %+.1f%%" % min(ch[q] for q in ("2026Q1", "2026Q2", "2026Q3")), "| change over the four quarters to 2026Q3 against the four before: %+.1f%%" % (100 * (sum(A[step("2026Q3", -i)] for i in range(4)) / sum(V[step("2026Q3", -i)]["mine"] for i in range(4)) / (sum(A[step("2025Q3", -i)] for i in range(4)) / sum(V[step("2025Q3", -i)]["mine"] for i in range(4))) - 1)))
xs = [(math.log(V[q]["mine"] / V[step(q, -1)]["mine"]), math.log(A[q] / A[step(q, -1)])) for q in COUNT]
print("  share of the move in trading that reaches revenue (fitted on all counted quarters, hindsight): %.2f" % (sum(a * b for a, b in xs) / sum(a * a for a, _ in xs)))

# ---------------------------------------------------------------- 6. downloads, dates, order
import datetime as dt
import email.utils
import hashlib
import re
import zipfile

print("\n6. DOWNLOADS AND DATES")
H = D.parent
L = [r for r in csv.DictReader(open(H / "requests_log.csv", encoding="utf-8")) if r["host"] == "www.gpw.pl"]
cut = {}
for r in L:
    x = re.search(r"IncompleteRead\((\d+) bytes read, (\d+) more", r["status"])
    if x:
        cut.setdefault(r["url"], []).append(int(x[1]) + int(x[2]))
whole = {r["url"]: (int(r["bytes"]), r["saved_as"]) for r in L if r["status"] == "200" and r["saved_as"]}
print(f"  requests to www.gpw.pl {len(L)}, broken off {sum(map(len, cut.values()))}, touching {len(cut)} files; {sum(u in whole for u in cut)} arrived whole later, {sum(u not in whole for u in cut)} never")
print("  size of each file that arrived later equals the full size announced when it broke off:", all(whole[u][0] == n == (H / whole[u][1]).stat().st_size for u, v in cut.items() if u in whole for n in v))
print("  a broken-off answer has a saved file name in the log:", any(r["saved_as"] for r in L if r["status"].startswith("ERR")))
print("  requests logged after 16:10:00 UTC:", sum(r["utc_time"][11:19] > "16:10:00" for r in L), "| last:", max(r["utc_time"] for r in L)[11:19])
hs = [l.split("  ") for l in (H / "input_hashes.txt").read_text(encoding="utf-8").splitlines() if l]
print("  files on disk with the committed fingerprint:", sum(hashlib.sha256((H / p).read_bytes()).hexdigest() == a for a, p in hs), "of", len(hs))
print("  all spreadsheets open and pass the archive test:", all(zipfile.ZipFile(p).testzip() is None for p in [*(D / "files").glob("*.xlsx"), D / "extra" / "2024-04.xlsx", D / "workbook.xlsx"]),
      "| all PDFs carry their end mark:", all(b"%%EOF" in p.read_bytes()[-2048:] for p in (D / "reports").glob("*.pdf")))
RES = "2017-04-27 2017-07-27 2017-10-30 2018-02-28 2018-04-27 2018-07-31 2018-10-30 2019-02-28 2019-04-29 2019-07-31 2019-10-30 2020-04-07 2024-05-16 2024-08-22 2024-11-07 2025-03-25 2025-05-14 2025-08-20 2025-11-17 2026-03-23 2026-05-25 2026-09-03 2026-11-16".split()
RES = dict(zip(COUNT, map(dt.date.fromisoformat, RES)))
fd = {r["quarter"]: email.utils.parsedate_to_datetime(r["server_date"]).date() for r in csv.DictReader(open(H / "file_dates.csv", encoding="utf-8"))}
fd.update({"2017Q4": dt.date(2018, 1, 4), "2025Q3": dt.date(2025, 10, 1), "2024Q1": dt.date(2024, 5, 2)})       # request log of the idea search; April 2024 file
lead = {q: (RES[q] - fd[q]).days for q in COUNT}
print("  days from the file's server date to the results:", {q: n for q, n in lead.items()})
print("  at least 5 days:", sum(n >= 5 for n in lead.values()), "of 23; shortest among them", min(n for n in lead.values() if n >= 5), "| not provable:", [q for q, n in lead.items() if n < 5])
srv = {r["saved_as"][-10:-4]: email.utils.parsedate_to_datetime(r["last_modified"]).date() for r in L if r["saved_as"].startswith("data/reports/")}
print("  results date equal to the report file's server date:", sum(RES[q] == srv[q] for q in COUNT if q in srv), "of", sum(q in srv for q in COUNT), "| others:", {q: str(srv[q]) for q in COUNT if q in srv and srv[q] != RES[q]})
