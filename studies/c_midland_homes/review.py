"""Independent review, 2 January 2027. Own rebuild from frozen_choices.json, the raw Registry files and the papers; nothing is taken from score.py.
Prints counts, averages and wins only. Everything by period stays in memory or in data/ (local). Lists of rivals were written after the first score was known."""
import csv, itertools, json, pathlib, re, sys
import pdfplumber, xlrd
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
avg = lambda v: sum(v) / len(v)
# ---------- 1. papers: the home column read again from the PDF pages themselves
def paper(p):
    """first two rows 'from external customers' under a 'Residential' heading: this period, year before"""
    with pdfplumber.open(D / f"pdf/results_{p}.pdf") as f: L = "\n".join(x.extract_text() or "" for x in f.pages[:16]).splitlines()
    got = []
    for i, s in enumerate(L):
        if re.match(r"\s*(revenues? from external|external)", s, re.I) and "esidential" in " ".join(L[max(0, i - 15):i]):
            n = [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+", s + " " + (L[i + 1] if not re.search(r"\d,\d{3}", s) else ""))]
            if len(n) >= 3: got.append(n[0])
    return got[:2]
held = {(r["period"], r["column"]): float(r["residential"]) for r in csv.DictReader(open(D / "segment.csv", encoding="utf-8"))}
OPEN = ["2009FY", "2010H1", "2012FY", "2013H1", "2014FY", "2016H1", "2016FY", "2017H1", "2018H1", "2018FY", "2019H1", "2019FY", "2024H1", "2024FY", "2025H1", "2025FY", "2026H1"]
same = tot = 0; odd = []
for p in OPEN:
    g = paper(p)
    for c, v in zip(("cur", "prev"), g): tot += 1; same += v == held[p, c]
    if len(g) < 2 or any(v != held[p, c] for c, v in zip(("cur", "prev"), g)): odd.append(p)
print(f"1. papers read again from the PDF: {len(OPEN)}; home-column figures equal to the held table: {same} of {tot}; papers to look at by eye: {len(odd)}", odd)
# ---------- inputs; halves are numbered (year, 1 or 2) -> 2*year + h
k = lambda y, h: 2 * y + h
R = {k(2007, 1): held["2008H1", "prev"]}
for y in range(2008, 2027): R[k(y, 1)] = held[f"{y}H1", "cur"]
for y in range(2007, 2026): R[k(y, 2)] = held[f"{y}FY", "cur"] - R[k(y, 1)]
reg = {}
NAME = {"new": "Consideration of Primary Sales for ASP Residential Building Units", "used": "Consideration of Secondary Sales for ASP Residential Building Units", "home": "Consideration of ASP for Residential Building Units",
        "allv": "Consideration of ASP for All Building Units", "alln": "Number of ASP for All Building Units", "homen": "Number of ASP for Residential Building Units"}
MON = "jan feb mar apr may jun jul aug sep oct nov dec".split()
for f in (D / "lr").glob("agt*.json"):
    for r in json.loads(f.read_text(encoding="utf-8")):
        m = str(r["Month"]).strip(); m = int(m) if m.isdigit() else MON.index(m[:3].lower()) + 1; ym = 12 * int(r["Year"]) + m - 1
        for a, n in NAME.items():
            v = str(r.get(n, "")).replace(",", "").strip()
            if v not in ("", "-"): reg.setdefault(ym, {})[a] = float(v)
assert max(reg) == 12 * 2026 + 5
start = lambda t: 12 * ((t - 1) // 2) + 6 * ((t - 1) % 2)                       # first calendar month of the half
S = lambda t, f, shift, n=6, frm=0: sum(f(reg[start(t) + shift + i]) for i in range(frm, n))
two = lambda m: m["used"] + 2 * m["new"]
turn = {}
for r in csv.DictReader(open(H.parent / "c_hkex/turnover_daily.csv", encoding="utf-8")):
    y, m = int(r["date"][:4]), int(r["date"][5:7])
    if (y, m) <= (2026, 6): turn.setdefault(k(y, 1 + (m > 6)), []).append(float(r["turnover_hkd"]))
turn = {t: avg(v) for t, v in turn.items()}
hp, y = {}, None                                                                  # home price index, all classes, Rating and Valuation Department
sh = xlrd.open_workbook(D / "review/his_data_4.xls").sheet_by_index(0)
for i in range(10, sh.nrows):
    v = [str(c).strip() for c in sh.row_values(i)]; v = [c for c in v if c not in ("", "*")]
    if len(v) < 8 or not re.fullmatch(r"\d+(\.0)?", v[0]): continue
    if float(v[0]) > 1900: y = int(float(v[0])); v = v[1:]
    if (y, int(float(v[0]))) <= (2026, 6): hp[12 * y + int(float(v[0])) - 1] = float(v[-1])
assert all(i in hp for i in range(12 * 2006, 12 * 2026 + 6))
ALL = list(range(k(2010, 1), k(2026, 1) + 1)); C = [t for t in ALL if not 2020 <= (t - 1) // 2 <= 2023]; MID = [t for t in ALL if t not in C]
def main(t, f=two, shift=1, rate=(1, 2), months=5, full=None):
    full = full or 6 / months
    return sum(R[t - i] for i in rate) / sum(S(t - i, f, shift) for i in rate) * full * S(t, f, shift, months)
mean_act = avg([R[t] for t in C])
def miss(f, m, Z=None, base=None): Z = Z or C; return 100 * avg([abs(f[t] - R[t]) / (R[t] if m == 0 else (base or avg([R[z] for z in Z]))) for t in Z])
def word(o, g, m, Z=None, strict=True):
    Z = Z or C; w = [abs(o[t] - R[t]) < abs(g[t] - R[t]) for t in Z]; n = len(w); a, b = miss(o, m, Z), miss(g, m, Z)
    ok = lambda x, l: x / n >= .7 and l >= 5 and a < b
    v = "too few" if n < 12 else "worth building" if ok(sum(w) - strict, sum(w[-8:]) - strict) else "caution" if ok(sum(w), sum(w[-8:])) or (a <= .9 * b and sum(w) / n >= .5) else "skip"
    return f"{sum(w)} of {n}, last 8 {sum(w[-8:])}, {a:.1f}% v {b:.1f}%: {v}", v
O = {t: main(t) for t in ALL}
# ---------- rivals
def bases(J, t, wide=False):
    a = lambda *i: avg([J[t - x] for x in i if t - x in J])
    b = {"last": J[t - 1], "ago": J[t - 2], "same2": a(2, 4), "same3": a(2, 4, 6), "agoxgrowth": J[t - 2] * J[t - 1] / J[t - 3], "lastxseason": J[t - 1] * J[t - 2] / J[t - 3], **{f"avg{n}": a(*range(1, n + 1)) for n in (2, 3, 4, 6, 8)}}
    if wide:
        b.update({f"avg{n}": a(*range(1, n + 1)) for n in (5, 7)})
        for g in (.2, .3, .4, .5, .6, .7, .8):                                   # smoother averages: weight g on the newest half
            e = None
            for x in sorted(z for z in J if z < t): e = J[x] if e is None else g * J[x] + (1 - g) * e
            b[f"smooth{g}"] = e
        s = lambda n: avg([J[t - 2 * i] / avg([J[t - 2 * i], J[t - 2 * i + 1] if t - 2 * i + 1 < t else J[t - 2 * i - 1]]) for i in range(1, n + 1) if t - 2 * i - 1 in J])
        for q in (2, 3):                                                          # usual season from two or three earlier years
            for n in ("last", "avg2", "avg4", "avg6"): b[f"{n}xseason{q}"] = (b[n] * s(q) if n != "last" else J[t - 1] * s(q) / (2 - s(q)))
        b["median3"] = sorted(J[t - i] for i in (1, 2, 3))[1]; b["median5"] = sorted(J[t - i] for i in range(1, 6))[2]; b["last+halfchange"] = J[t - 1] + .5 * (J[t - 1] - J[t - 2]); b["last-halfchange"] = J[t - 1] - .5 * (J[t - 1] - J[t - 2])
    return b
def family(movers, wide=False, mix=True):
    out = {}
    for t in ALL:
        for n, f in movers.items():
            b = bases({r: R[r] * f(t, r) for r in range(max(t - 8, k(2007, 1)), t)}, t, wide)
            if mix: b.update({f"{x} + {y}": (b[x] + b[y]) / 2 for x, y in itertools.combinations(list(b), 2)})
            for x, v in b.items(): out.setdefault((x, n), {})[t] = v
    return out
half = lambda f: (lambda t, r: 1 + (f(t, r) - 1) / 2)
def both(d): return {**d, **{n + ", half": half(f) for n, f in d.items()}}
before = lambda a, shift=0: (lambda t, r: S(t - 1, lambda m: m[a], shift) / S(r - 1, lambda m: m[a], shift))
FROZEN = {"as it is": lambda t, r: 1, **both({"share turnover": lambda t, r: turn[t] / turn[r], "home value before": before("home"), "home number before": before("homen"), "total before": before("allv")})}
def hardest(fam, m):
    rk = sorted(fam, key=lambda n: miss(fam[n], m)); a = rk[0]; b = next((x for x in rk if x[0] != a[0]), a)
    duo = {t: (fam[a][t] + fam[b][t]) / 2 for t in ALL}
    return (a, fam[a]) if miss(fam[a], m) <= miss(duo, m) else (("average of", a, b), duo)
def show(title, fam, o=O):
    print(f"\n{title} ({len(fam)})"); res = []
    for m in (0, 1):
        n, g = hardest(fam, m); s, v = word(o, g, m); res.append(v); w = {}
        for x in fam: z = word(o, fam[x], m)[1]; w[z] = w.get(z, 0) + 1
        print(f"   measure {m + 1}: hardest {n}\n      {s} | each alone as the judge: {w}")
    return res
F = family(FROZEN)
show("2. The frozen score rebuilt: rivals without this half's Registry figures", F)
h = [hardest(F, m)[1] for m in (0, 1)]
print("   2020 to 2023:", [word(O, h[m], m, MID)[0] for m in (0, 1)])
# ---------- 3. second reading: this half's total property deals given to the rivals
now = lambda a, shift=0, n=6: (lambda t, r: 6 / n * S(t, lambda m: m[a], shift, n) / S(r, lambda m: m[a], shift))
T0 = {"total value": now("allv"), "total number": now("alln")}
show("3a. Second reading as the tester printed it: total deals of this half, full move, no mixes", family(T0, mix=False))
show("3b. Second reading done in full: the same with half moves, mixes and the one-month shift", family(both({**T0, "total value, a month later": now("allv", 1, 5), "total number, a month later": now("alln", 1, 5)})))
n, g = hardest(family(T0, mix=False), 0); print("   does total deals alone beat the no-signal rivals?", [word(g, h[m], m)[0] for m in (0, 1)])
# ---------- 4. harder rivals without this half's Registry figures
show("4a. Smoother averages, medians, usual season over 2 and 3 years, and their mixes", family({"as it is": lambda t, r: 1}, wide=True))
mth = lambda a, n, late=0: (lambda t, r: avg([reg[start(t) - 1 - i + late][a] for i in range(n)]) / avg([reg[start(r) - 1 - i + late][a] for i in range(n)]))
pace = lambda a, n: (lambda t, r: avg([reg[start(t) - 1 - i][a] for i in range(n)]) / avg([reg[start(r) + i][a] for i in range(6)]))
LM = {}
for a in ("home", "homen", "allv"):
    LM |= {f"{a}, last month before v that of then": mth(a, 1), f"{a}, last month before v whole half": pace(a, 1), f"{a}, last 3 months before v whole half": pace(a, 3), f"{a}, half before a month later": before(a, 1)}
LM["two-times sum, half before a month later"] = lambda t, r: S(t - 1, two, 1) / S(r - 1, two, 1)
show("4b. Newest Registry month(s) of the half before, full and half move", family(both(LM)))
half_px = lambda t, n=6: avg([hp[start(t) + i] for i in range(n)])
TV = {"turnover": lambda t, r: turn[t] / turn[r], "turnover, root": lambda t, r: (turn[t] / turn[r]) ** .5, "turnover, quarter move": lambda t, r: 1 + .25 * (turn[t] / turn[r] - 1)}
show("4c. This half's share turnover, other strengths", family(both(TV)))
PX = {"home price, five months in print": lambda t, r: half_px(t, 5) / half_px(r), "home price, newest month": lambda t, r: hp[start(t) + 4] / half_px(r), "home price change twice": lambda t, r: (half_px(t, 5) / half_px(r)) ** 2}
PX |= {"home price and turnover root": lambda t, r: half_px(t, 5) / half_px(r) * (turn[t] / turn[r]) ** .5, "home price and home number before": lambda t, r: half_px(t, 5) / half_px(r) * before("homen")(t, r)}
show("4d. Official home price index given to every frozen base and mix", family(both(PX)))
plain = [x for x, n in F if n == "as it is"]                                      # the frozen 66 bases and mixes
rise = lambda t: hp[start(t) + 4] / hp[start(t) - 1]                             # December to May, June to November: in print on the forecast day
MOM = {c: {(x, f"x price rise within the half, strength {c}"): {t: F[(x, "as it is")][t] * rise(t) ** c for t in ALL} for x in plain} for c in (.5, 1, 1.5, 2, 2.5, 3)}
show("4e. Price rise inside the half as a sign of a busy market, one for one (no number chosen)", MOM[1])
print("   other strengths, chosen with the results in view, so a warning and not a judge; rivals of 66 that would turn the word to skip:", {c: sum("skip" in [word(O, g, m)[1] for m in (0, 1)] for g in G.values()) for c, G in MOM.items()})
import math
print("   strength learned only from halves already in print; the smallest number of halves to learn from is my choice, so five are shown (measure 1 || measure 2)")
for least in (4, 6, 8, 10, 12):
    LEARN = {}
    for x in plain:
        b0 = F[(x, "as it is")]; LEARN[x] = {}
        for t in C:
            Z = range(k(2010, 1), t)
            if len(Z) >= least: LEARN[x][t] = b0[t] * rise(t) ** (sum(math.log(rise(z)) * math.log(R[z] / b0[z]) for z in Z) / sum(math.log(rise(z)) ** 2 for z in Z))
    ZL = sorted(LEARN[plain[0]]); ns = [min(LEARN, key=lambda x: miss(LEARN[x], m, ZL)) for m in (0, 1)]
    print(f"      from {least}: " + " || ".join(f"{ns[m]}: {word(O, LEARN[ns[m]], m, ZL)[0]}" for m in (0, 1)))
EV = {**F, **family({"as it is": lambda t, r: 1}, wide=True), **family(both(LM)), **family(both(TV)), **family(both(PX)), **MOM[1]}
show("4f. All of these together", EV)
# lines learned only from halves already in print
def line(xs, t, n):
    Z = [z for z in range(max(k(2008, 1), t - n), t)]
    X = [[1] + [x(z) for x in xs] for z in Z]; Y = [R[z] / R[z - 1] - 1 for z in Z]; p = len(xs) + 1
    A = [[sum(r[i] * r[j] for r in X) + (1e-9 if i == j else 0) for j in range(p)] + [sum(r[i] * y for r, y in zip(X, Y))] for i in range(p)]
    for i in range(p):
        q = max(range(i, p), key=lambda j: abs(A[j][i])); A[i], A[q] = A[q], A[i]
        for j in range(p):
            if j != i: c = A[j][i] / A[i][i]; A[j] = [u - c * v for u, v in zip(A[j], A[i])]
    return R[t - 1] * (1 + sum(A[i][p] / A[i][i] * v for i, v in enumerate([1] + [x(t) for x in xs])))
dp = lambda t: hp[start(t) + 4] / hp[start(t) - 1] - 1; dt = lambda t: turn[t] / turn[t - 1] - 1; rv = lambda t: R[t - 1] / avg([R[t - i] for i in (1, 2, 3) if t - i in R]) - 1
Z12 = [t for t in C if t - k(2008, 1) >= 10]; print(f"\n4g. Lines learned from past halves (at least 10), scored on {len(Z12)} halves")
for nm, xs in {"price rise": [dp], "turnover": [dt], "distance from the average": [rv], "price rise + distance": [dp, rv], "price rise + turnover + distance": [dp, dt, rv]}.items():
    for n in (99, 16):
        g = {t: line(xs, t, n) for t in Z12}; print(f"   {nm}, {'all' if n == 99 else 'last 16'}:", " || ".join(word(O, g, m, Z12)[0] for m in (0, 1)))
# ---------- 5. timing
print("\n5. What is in print on 7 January and 7 July, v the hardest frozen rival")
mixr = lambda t: S(t, two, 1, 4) / S(t, lambda m: m["home"], 1, 4) * reg[start(t) + 5]["home"]
V = {"as frozen: split figures of the June or December month used": O, "split only to May or November (four months, scaled up)": {t: main(t, months=4) for t in ALL},
     "the same + the total for homes of June or December at the four months' mix": {t: sum(R[t - i] for i in (1, 2)) / sum(S(t - i, two, 1) for i in (1, 2)) * 1.2 * (S(t, two, 1, 4) + mixr(t)) for t in ALL},
     "no shift, June or December included": {t: main(t, shift=0, months=6) for t in ALL}, "no shift, five months only": {t: main(t, shift=0, months=5) for t in ALL}}
for n, o in V.items(): print(f"   {n}: " + " || ".join(word(o, h[m], m)[0] for m in (0, 1)))
hm = [hardest(EV, m)[1] for m in (0, 1)]
print("   and v the hardest rival of 4f: as frozen", " || ".join(word(O, hm[m], m)[0] for m in (0, 1)), "\n      split only to May or November:", " || ".join(word(V["split only to May or November (four months, scaled up)"], hm[m], m)[0] for m in (0, 1)))
# ---------- 6. how firm
print("\n6. Fragility, v the hardest frozen rival (measure 1 || measure 2)")
def drop(j):
    w = [{}, {}]
    for out in itertools.combinations(C, j):
        Z = [t for t in C if t not in out]
        for m in (0, 1): v = word(O, h[m], m, Z)[1]; w[m][v] = w[m].get(v, 0) + 1
    return w
print("   any one half out:", drop(1), "| any two out:", drop(2))
for w_ in (1.25, 1.5, 1.75, 2.25, 2.5, 3): o = {t: main(t, f=lambda m: m["used"] + w_ * m["new"]) for t in ALL}; print(f"   new homes count {w_}:", " || ".join(word(o, h[m], m)[0] for m in (0, 1)))
for rt in ((1,), (1, 2, 3), (1, 2, 3, 4)): o = {t: main(t, rate=rt) for t in ALL}; print(f"   rate of the last {len(rt)} halves:", " || ".join(word(o, h[m], m)[0] for m in (0, 1)))
g1 = [(abs(h[1][t] - R[t]) - abs(O[t] - R[t])) / mean_act * 100 for t in C]
print(f"   share of the gain (measure 2) made in second halves: {100 * sum(g for g, t in zip(g1, C) if t % 2 == 0) / sum(g1):.0f}%")
top = sorted(C, key=lambda t: -abs(g1[C.index(t)])); fy = [t for t in top if t % 2 == 0][:2]; print("   the two second halves that move the score most come from papers read again above:", all(f"{(t - 1) // 2}{x}" in OPEN for t in fy for x in ("H1", "FY")))
