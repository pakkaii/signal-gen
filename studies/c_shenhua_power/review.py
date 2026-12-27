"""Independent review of c_shenhua_power. Own code, written from frozen_choices.json; score.py is not imported.
Volumes are read again from the monthly notices, revenue again from the results papers (studies/c_china_coal/data, local only).
Prints percentages and counts, no table of the company's figures. Run: python -X utf8 review.py > out_review.txt"""
import csv, datetime as dt, hashlib, json, math, pathlib, re, statistics as st
from math import comb
H = pathlib.Path(__file__).resolve().parent; T = H.parent / "c_china_coal" / "data"
day = lambda s: dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
Q = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
name = lambda q: f"{q // 4}Q{q % 4 + 1}"
load = lambda f: list(csv.DictReader(open(f, encoding="utf8")))

# ---------- 1. read the notices and the papers again ----------
import logging; logging.disable(logging.WARNING)
import pdfplumber
MON = "January February March April May June July August September October November December".split()
vol = {}                                                    # month -> (day, month alone, running total)
unread = []
for p in sorted((T / "shenhua" / "monthly").glob("*.pdf")):
    if p.name[:4] < "2014": continue
    text = "\n".join(x.extract_text() or "" for x in pdfplumber.open(p).pages[:2])
    a = re.search(r"\bOF\s*(" + "|".join(m.upper() for m in MON) + r")\s*,?\s*(20\d\d)", text)
    b = re.search(r"Total\s*power\s*output\s*dispatch\s*Billion\s*kwh\s+([\d.,]+)\s+([\d.,]+)", text, re.I)
    if not (a and b): unread.append(p.name); continue
    m = [x.upper() for x in MON].index(a[1]) + 1
    vol.setdefault(f"{a[2]}-{m:02d}", (day(p.name), float(b[1]), float(b[2])))
old = {r["month"]: r for r in load(H.parent / "c_china_coal" / "volumes.csv") if r["company"] == "shenhua" and r["product"] == "power" and r["month"] > "2013-12"}
bad = [m for m in old if m not in vol or abs(vol[m][1] - float(old[m]["month_volume"])) > 1e-9 or abs(vol[m][2] - float(old[m]["ytd_volume"])) > 1e-9 or str(vol[m][0]) != old[m]["date"]]
print(f"1. READ AGAIN\nmonthly notices since 2014: {len(vol)} read, {len(unread)} without a power line or not readable; tester's months {len(old)}, of which different or missing: {bad or 'none'}; not readable: {unread or 'none'}")
print("data/review_typed.json sha256", hashlib.sha256((H / 'data' / 'review_typed.json').read_bytes()).hexdigest()[:16])

first, comp = {}, {}                                         # running total to quarter -> (day printed, value)
tab = load(H / "data" / "revenue.csv"); same = 0; eye = []
for r in tab:
    (first if r["kind"] == "first" else comp)[Q(r["ytd"])] = (dt.date.fromisoformat(r["printed"]), float(r["value"]))
NUM = re.compile(r"\d{1,3}(?:,\d{3})+")
for r in tab:
    if r["kind"] != "first" or r["ytd"] < "2015Q4": continue
    L = next((T / "txt").glob(f"shenhua_{r['paper']}_*")).read_text(encoding="utf8", errors="replace").splitlines(); hit = False
    for i, l in enumerate(L):
        if not re.search(r"operati(on|ng) results? of the power|operating results.*before elimination", l, re.I): continue
        for j in range(i, min(i + 22, len(L))):
            if re.search(r"^\s*Revenue", L[j]):
                n = NUM.findall(L[j]); want = [f"{int(r['value']):,}", f"{int(comp[Q(r['ytd']) - 4][1]):,}"]
                hit |= n[:2] == want; break
    if hit: same += 1
    else: eye.append(r["ytd"])
print(f"power revenue since late 2015: {same} papers give the same pair (year to date, year ago) under the power heading; read by eye: {eye}")

# ---------- 2. building blocks ----------
def ytd_kwh(q):
    y, m = q // 4, q % 4 * 3 + 3
    if f"{y}-{m:02d}" in vol: d, _, t = vol[f"{y}-{m:02d}"]; return t, d
    if f"{y}-{m + 1:02d}" in vol: d, a, t = vol[f"{y}-{m + 1:02d}"]; return t - a, d
    return None, None
def kwh(a, b=None):
    b = a if b is None else b; e = ytd_kwh(b)[0]; s = ytd_kwh(a - 1)[0] if a % 4 else 0
    return None if e is None or s is None else (e - s) / (b - a + 1)
side = lambda q: 0 if q <= Q("2018Q4") else 1 if q == Q("2019Q1") else 2 if q <= Q("2026Q1") else 3
def rev(q, on, plants=True):
    """average quarter of the shortest printed span holding q; first prints before year-ago columns"""
    y = q // 4 * 4; j = q % 4 + 1; best = None
    for a in range(0, j):
        for b in range(j, 5):
            if plants and y == Q("2026Q1") and j > 1 and a == 1: continue
            for rank, (A, B) in enumerate(((first, first), (comp, comp), (comp, first), (first, comp))):
                x = 0. if a == 0 else A[y + a - 1][1] if y + a - 1 in A and A[y + a - 1][0] <= on else None
                z = B[y + b - 1][1] if y + b - 1 in B and B[y + b - 1][0] <= on else None
                if x is None or z is None: continue
                k = (b - a, rank)
                if best is None or k < best[0]: best = (k, (z - x) / (b - a), y + a, y + b - 1)
    return best and best[1:]
mean = lambda v: sum(v) / len(v)
gmean = lambda v: math.exp(mean([math.log(x) for x in v]))
tariff = {Q(r["ytd"]): (dt.date.fromisoformat(r["printed"]), float(r["tariff"]), float(r["tariff_prior"])) for r in load(H / "data" / "tariffs.csv")}
goal = [(int(r["year"]), dt.date.fromisoformat(r["printed"]), float(r["target"]), float(r["last_actual"])) for r in load(H / "data" / "targets.csv")]
# group revenue target against last year's group revenue, read from the March papers (and August 2017, April 2026); kept as a growth rate only
TY = json.load(open(H / "data" / "review_typed.json", encoding="utf8"))      # read by eye from the papers; kept local
money = TY["group revenue targets"]
for y, d, a, b in money:
    t = " ".join(p.read_text(encoding="utf8", errors="replace") for p in (T / "txt").glob(f"shenhua_{d}_*")) + " ".join(p.read_text(encoding="utf8", errors="replace") for p in (T / "txt").glob(f"shenhua_{y}03*"))
    assert a in t and b in t, (y, d)
fl = lambda s: float(s.replace(",", ""))
# installed capacity at quarter end, MW, from the papers (all types)
cap = TY["installed capacity"]
cap = {Q(k): v for k, v in cap.items()}

def run(q, on, plants=True):
    S = side if plants else (lambda k: 0)
    b = rev(q - 1, on, plants)
    if b is None or kwh(q) is None: return None
    B, s, e = b; now = S(q - 1); r1 = lambda k: (lambda x: x and x[0])(rev(k, on, plants)); per = B / kwh(s, e)
    ok = lambda *k: len({S(x) for x in k}) == 1
    ours = per * kwh(q); span = range(s, e + 1)
    lag = lambda n: mean([r1(k - 4 * n) for k in span]) if all(r1(k - 4 * n) for k in span) else None
    ya = r1(q - 4); yl = ya if S(q - 4) == now else None
    g = B / lag(1) if lag(1) and ok(q - 4, e - 4) else None
    grow = ya * g if ya and g else None
    seas = [r1(q - 4 * n) / lag(n) for n in (1, 2, 3) if r1(q - 4 * n) and lag(n) and ok(q - 4 * n, *[k - 4 * n for k in span])]
    season = B * gmean(seas) if seas else None
    v4 = [r1(q - i) for i in (1, 2, 3, 4) if S(q - i) == now and r1(q - i)]; a4 = mean(v4)
    t = max(((d, x, l) for y, d, x, l in goal if y == q // 4 and d <= on), default=None); tg = t[1] / t[2] if t else None
    k = max((x for x in tariff if x < q and tariff[x][0] <= on), default=None); price = tariff[k][1] / tariff[k][2] if k else None
    z = lambda x: B if x is None else x
    F = {"half year ago, half year ago x latest growth": (z(yl) + z(grow)) / 2, "last quarter x usual season": z(season), "half last, half year ago x latest growth": (B + z(grow)) / 2,
         "half last, half year ago": (B + z(yl)) / 2, "year ago x latest growth": z(grow), "last quarter": B, "year ago": z(yl), "average of last 4": a4,
         "year ago x output target growth": z(ya * tg if ya and tg else None), "year ago x printed tariff change": z(yl * price if yl and price else None)}
    # ---- the reviewer's list (review_candidates.md) ----
    N = {}; hard = F["half year ago, half year ago x latest growth"]
    ky = kwh(q - 4) if S(q - 4) == now else None
    N["01 year-ago electricity x newest revenue per kWh"] = ky and ky * per
    N["02 the same x output target growth"] = ky and tg and ky * tg * per
    sh = lambda y0, i: kwh(y0 + i) / ytd_kwh(y0 + 3)[0] if ytd_kwh(y0 + 3)[0] and kwh(y0 + i) else None
    y0 = q // 4 * 4; yrs = [y0 - 4 * n for n in (1, 2, 3) if ytd_kwh(y0 - 4 * n + 3)[0] and all(kwh(y0 - 4 * n + i) for i in range(4)) and ok(*[y0 - 4 * n + i for i in range(4)])]
    j = q % 4
    if t and yrs:
        N["03 output target x usual share x newest revenue per kWh"] = t[1] * mean([sh(y, j) for y in yrs]) * per
        done = ytd_kwh(q - 1)[0] if j else 0
        N["04 rest of output target, usual shares, x newest revenue per kWh"] = (t[1] - done) * mean([sh(y, j) for y in yrs]) / sum(mean([sh(y, i) for y in yrs]) for i in range(j, 4)) * per
    N["05 year ago x output target growth x tariff change"] = ya and tg and price and ya * tg * price
    N["06 half year ago x output target, half last x season"] = (F["year ago x output target growth"] + z(season)) / 2
    N["07 half year ago x growth, half last x season"] = (z(grow) + z(season)) / 2
    N["08 half frozen hardest, half last x season"] = (hard + z(season)) / 2
    N["09 middle of growth, season, year ago"] = st.median([z(grow), z(season), z(yl)])
    N["10 last x usual season over two years"] = B * gmean(seas[:2]) if seas else None
    ry = [(r1(y + j) / sum(r1(y + i) for i in range(4))) for y in yrs if all(r1(y + i) for i in range(4))]
    N["11 last four quarters x usual share"] = sum(v4) * mean(ry) if len(v4) == 4 and ry else None
    N["12 year ago x root of latest growth"] = ya and g and ya * math.sqrt(g)
    g2 = r1(q - 2) / r1(q - 6) if r1(q - 2) and r1(q - 6) and ok(q - 2, q - 1) and ok(q - 4, q - 6) else None
    N["13 year ago x average growth of last two quarters"] = ya and g and g2 and ya * (g + g2) / 2
    m = max(((day(d), fl(a) / fl(c)) for y, d, a, c in money if y == q // 4 and day(d) <= on), default=None)
    N["14 year ago x growth in group revenue target"] = ya and m and ya * m[1]
    def one(k):
        if k not in tariff or tariff[k][0] > on: return None
        if k % 4 == 0: return tariff[k][1], tariff[k][2]
        if k - 1 not in tariff or tariff[k - 1][0] > on or not kwh(k): return None
        f = lambda i: (tariff[k][i] * ytd_kwh(k)[0] - tariff[k - 1][i] * ytd_kwh(k - 1)[0]) / (ytd_kwh(k)[0] - ytd_kwh(k - 1)[0])
        return f(1), f(2)
    o, o4 = one(q - 1), one(q - 5); w = o and (o[0] / (o4[0] if o4 else o[1]))
    N["15 year ago x tariff change of last quarter alone"] = yl and w and yl * w
    c1 = max((k for k in cap if k < q and (k in first and first[k][0] <= on)), default=None); c0 = c1 and max((k for k in cap if k <= c1 - 4), default=None)
    N["16 year ago x capacity change x tariff change"] = yl * cap[c1] / cap[c0] * price if yl and c1 and c0 and price and ok(c1, c0) and c1 - c0 <= 5 else None
    N["17 half frozen hardest, half year ago x output target"] = (hard + F["year ago x output target growth"]) / 2
    miss = {n for n, v in N.items() if not v}
    names = ["03 output target x usual share x newest revenue per kWh", "04 rest of output target, usual shares, x newest revenue per kWh"]
    for n in names:
        if n not in N: N[n] = None; miss.add(n)
    N = {n: v or B for n, v in N.items()}
    four = [(r1(q - i), kwh(q - i)) for i in (1, 2, 3, 4) if S(q - i) == now]; four = [x for x in four if x[0] and x[1]]
    ra = rev(q - 4, on, plants); G = {"year ago x yearly growth in electricity": ra[0] / kwh(ra[1], ra[2]) * kwh(q) if ra and kwh(ra[1], ra[2]) else ours}
    G["half ours, half that"] = (ours + G["year ago x yearly growth in electricity"]) / 2
    G["electricity x revenue per kWh of last four quarters"] = kwh(q) * sum(x[0] for x in four) / sum(x[1] for x in four) if s == e else ours
    return dict(q=q, B=B, ours=ours, F=F, N=N, G=G, miss=miss, z=z(ya and tg and ya * tg))

OUT = [Q(x) for x in ("2019Q1", "2019Q2", "2026Q2")]
def cases(drop=OUT, plants=True):
    R = []
    for q in range(Q("2016Q2"), Q("2026Q3") + 1):
        if q in drop or q not in first: continue
        d = first[q][0]; a = rev(q, d, plants) if q != Q("2026Q2") else (first[q][1] - first[q - 1][1], q, q)
        on = ytd_kwh(q)[1]
        if a is None or a[1] != a[2] or (d - on).days < 5: continue
        c = run(q, on, plants)
        if c: c |= dict(a=a[0], lead=(d - on).days); R.append(c)
    return R
off = lambda v, a: abs(v / a - 1) * 100
def word(w, n, l8, x, y, flip=True):
    if n < 12: return "too few"
    if w / n >= .7 and l8 >= 5 and x < y: return "worth building" if not flip or word(w - 1, n, l8 - 1, x, y, False) == "worth building" else "caution (one flip loses the pass)"
    return "caution" if x <= .9 * y and w / n >= .5 else "skip"
def comp_(C, f, g):
    p = [(off(f(c), c["a"]), off(g(c), c["a"])) for c in C]; w = [x < y for x, y in p]
    return sum(w), len(w), mean([x for x, _ in p]), mean([y for _, y in p]), sum(w[-8:])
def show(t, C, f, g):
    w, n, x, y, l = comp_(C, f, g); print(f"  {t:66} won {w:2}/{n:<2} last8 {l}  {x:5.2f}% v {y:5.2f}%  {word(w, n, l, x, y)}"); return w, n, x, y, l
ours = lambda c: c["ours"]; HARD = "half year ago, half year ago x latest growth"; hard = lambda c: c["F"][HARD]
counted = lambda R: [c for c in R if not 2020 <= c["q"] // 4 <= 2023]
ALL = cases(); C = counted(ALL)
print(f"\n2. MAIN SCORE, REBUILT\ncounted quarters {len(C)}; lead days {min(c['lead'] for c in C)} to {max(c['lead'] for c in C)}, middle {st.median(c['lead'] for c in C)}")
for n in sorted(C[0]["F"], key=lambda n: mean([off(c["F"][n], c["a"]) for c in C])): show(n, C, ours, lambda c: c["F"][n])
line = {}
for l in (H / "out_first.txt").read_text(encoding="utf8").splitlines():
    m = re.match(r"\s+(\d{4}Q\d) lead\s+(\d+)\s+moved\s+([+-][\d.]+)\s+ours\s+([+-][\d.]+)\s+hardest\s+([+-][\d.]+)", l)
    if m: line[m[1]] = [float(x) for x in m.groups()[1:]]
d = [name(c["q"]) for c in ALL if name(c["q"]) not in line or any(abs(x - y) > .051 for x, y in zip(line[name(c["q"])], (c["lead"], (c["a"] / c["B"] - 1) * 100, (c["ours"] / c["a"] - 1) * 100, (hard(c) / c["a"] - 1) * 100)))]
print(f"  quarter by quarter against out_first.txt: {len(ALL)} quarters rebuilt, {len(line)} printed, different: {d or 'none'}")
print("  grade B"); [show(n, C, ours, lambda c: c["G"][n]) for n in C[0]["G"]]
print("  those against the frozen hardest"); [show(n, C, lambda c: c["G"][n], hard) for n in C[0]["G"]]

print("\n3. LEFT-OUT QUARTERS PUT BACK")
P = counted(cases(drop=[])); show("25 quarters, plant rule kept for the rest, frozen hardest", P, ours, hard)
def aware(c): return c["z"] if c["q"] in OUT else hard(c)
show("25 quarters, rival told about the plants by the yearly target", P, ours, aware)
best = min(P[0]["F"] | P[0]["N"], key=lambda n: mean([off((c["F"] | c["N"])[n], c["a"]) for c in P])); show(f"25 quarters, own hardest: {best}"[:66], P, ours, lambda c: (c["F"] | c["N"])[best])
P0 = counted(cases(drop=[], plants=False)); show("25 quarters, no plant rule for anybody (the draft's line)", P0, ours, hard)
for c in P:
    if c["q"] in OUT: print(f"    {name(c['q'])}: ours {(c['ours'] / c['a'] - 1) * 100:+.1f}%, told rival {(aware(c) / c['a'] - 1) * 100:+.1f}%")
# 2016Q2: the first quarter was printed only a year later; the quarter can be worked out afterwards
q = Q("2016Q2"); on = ytd_kwh(q)[1]; b = (first[Q("2015Q4")][1] - first[Q("2015Q2")][1]) / 2; v2 = (ytd_kwh(Q("2015Q4"))[0] - ytd_kwh(Q("2015Q2"))[0]) / 2
act = first[q][1] - comp[q - 1][1]; f = b / v2 * kwh(q); r = first[Q("2015Q2")][1] / 2
r2 = r / 2 + r * b / (first[Q("2014Q4")][1] - first[Q("2014Q2")][1]) * 2 / 2
print(f"    2016Q2 (its first quarter printed a year later, half-years as base): ours {(f / act - 1) * 100:+.1f}%, frozen hardest {(r2 / act - 1) * 100:+.1f}%")
w = comp_(P, ours, aware); w1 = off(f, act) < off(r2, act)
n = w[1] + 1; print(f"    all 26: {w[0] + w1} of {n}, {(w[2] * w[1] + off(f, act)) / n:.2f}% v {(w[3] * w[1] + off(r2, act)) / n:.2f}%, last 8 {w[4]}: {word(w[0] + w1, n, w[4], (w[2] * w[1] + off(f, act)) / n, (w[3] * w[1] + off(r2, act)) / n)}")
print("    raised targets (amendment): effect on the guidance rival among the ten")
first_only = {}
for y, dd, x, l in goal: first_only.setdefault(y, (dd, x, l))
def oldgoal(c):
    y = c["q"] // 4; t = first_only.get(y); on_ = ytd_kwh(c["q"])[1]; ya = rev(c["q"] - 4, on_)
    return ya[0] * t[1] / t[2] if t and t[0] <= on_ and ya else c["B"]
show("rival with the raised target (as scored)", C, ours, lambda c: c["F"]["year ago x output target growth"]); show("rival with the first target only (before the amendment)", C, ours, oldgoal)

print("\n4. RIVALS THE LIST LACKED (review_candidates.md, committed before this)")
for n in sorted(C[0]["N"], key=lambda n: mean([off(c["N"][n], c["a"]) for c in C])): show(n + (f" [{sum(n in c['miss'] for c in C)} fell back]" if any(n in c["miss"] for c in C) else ""), C, ours, lambda c: c["N"][n])

print("\n5. OCTOBER TO DECEMBER")
def pv(k): t = tariff[k][1] * ytd_kwh(k)[0]; return t - (tariff[k - 1][1] * ytd_kwh(k - 1)[0] if k % 4 else 0)
fp = lambda k: first[k][1] - (first[k - 1][1] if k % 4 else 0)
rows = {}
for y in range(2016, 2026):
    k = y * 4 + 3
    a3, a4 = (fp(k - 1) if y > 2016 else (first[k - 1][1] - first[k - 2][1])) / kwh(k - 1), fp(k) / kwh(k)
    p3, p4 = pv(k - 1) / kwh(k - 1), pv(k) / kwh(k); x3, x4 = a3 - p3, a4 - p4
    hi = (tariff[k][1] + .5) * ytd_kwh(k)[0] - (tariff[k - 1][1] - .5) * ytd_kwh(k - 1)[0]; slack = (hi / kwh(k) / p4 - 1) * 100
    late = (comp[k][1] - comp[k - 1][1]) if k in comp and k - 1 in comp else None
    rows[y] = (a4 / a3 - 1) * 100, (p4 - p3) / a3 * 100, (x4 - x3) / a3 * 100
    print(f"  {y}: revenue per kWh against July to September {rows[y][0]:+5.1f}%, of it printed tariff {rows[y][1]:+5.1f} (rounding up to {slack:.1f}), everything else {rows[y][2]:+5.1f}; miss {-(1 - a3 / a4) * 100:+5.1f}%" + (f"; the quarter as printed a year later {(late / fp(k) - 1) * 100:+.1f}%" if late else ""))
z6 = [rows[y] for y in (2016, 2017, 2018, 2019, 2024, 2025)]; print("  six counted, average: " + ", ".join(f"{t} {mean([r[i] for r in z6]):+.1f}" for i, t in enumerate(("all", "tariff", "everything else"))) + f"; too low in {sum(r[0] > 0 for r in rows.values())} of {len(rows)} years")
print(f"  middle miss of the ten years {st.median([100 / (100 + r[0]) * 100 - 100 for r in rows.values()]):+.1f}%")
for y in (2024, 2025):
    k = y * 4 + 3; c = {2024: 5.0, 2025: 5.12}[y] * 1000 / 1.13 / 4        # capacity payments, RMB billion a year with 13% tax, printed in the papers
    print(f"  capacity payments {y}, if paid evenly over the year: raise revenue per kWh against July to September by {(c / kwh(k) - c / kwh(k - 1)) / (fp(k - 1) / kwh(k - 1)) * 100:.1f} points")
print("  'everything else' as a share of revenue, by quarter (years with clean plants):")
for s in range(4):
    ks = [k for k in range(Q("2017Q1"), Q("2026Q1") + 1) if k % 4 == s and k in tariff and k not in OUT and (s == 0 or k - 1 in tariff)]
    v = {k: (fp(k) - pv(k)) / fp(k) * 100 for k in ks}
    print(f"    quarter {s + 1}: " + ", ".join(f"{k // 4} {v[k]:.1f}" for k in ks))
    print(f"      average before 2020 {mean([v[k] for k in ks if k < Q('2020Q1')]):.1f}%, since 2024 {mean([v[k] for k in ks if k >= Q('2024Q1')]):.1f}%")
# printed revenue from sale of power (with heat), half-year and full year, read by eye: what is not power sales at all
sale = {int(y): v for y, v in TY["revenue from sale of power"].items()}
print("  revenue of the segment that is not sale of power or heat, share of the half: " + "; ".join(f"{y} {(first[y * 4 + 1][1] - a) / first[y * 4 + 1][1] * 100:.1f}% then {((first[y * 4 + 3][1] - b) - (first[y * 4 + 1][1] - a)) / (first[y * 4 + 3][1] - first[y * 4 + 1][1]) * 100:.1f}%" for y, (a, b) in sale.items()))
print("  counted quarters by season:")
for s in range(4):
    X = [c for c in C if c["q"] % 4 == s]; e = [(c["ours"] / c["a"] - 1) * 100 for c in X]; h = [off(hard(c), c["a"]) for c in X]
    print(f"    quarter {s + 1}: {len(X)}, ours {mean(e):+.1f}% (from {min(e):+.1f} to {max(e):+.1f}), rival {mean(h):.1f}%, won {sum(abs(a) < b for a, b in zip(e, h))}")
X = []
for c in C:
    if c["q"] % 4 != 3: X.append((c, c["ours"])); continue
    y = c["q"] // 4; past = [1 / (1 - (rows[t][0] / (100 + rows[t][0]))) for t in range(max(2016, y - 3), y) if t in rows]
    X.append((c, c["ours"] * mean(past) if past else c["ours"]))
w = sum(off(v, c["a"]) < off(hard(c), c["a"]) for c, v in X)
print(f"  INFORMATION ONLY, thought of after the scores: October to December raised by the usual step of up to three earlier years: {w} of {len(X)}, {mean([off(v, c['a']) for c, v in X]):.2f}% v {mean([off(hard(c), c['a']) for c in C]):.2f}%; those six: " + " ".join(f"{(v / c['a'] - 1) * 100:+.1f}" for c, v in X if c["q"] % 4 == 3))

print("\n6. HALF-YEARS: HOW MUCH IS THE SAME EVIDENCE (no new rival scored)")
hs = [(y, h) for y in range(2010, 2027) for h in (1, 2) if (y, h) not in ((2019, 1), (2019, 2), (2026, 1), (2026, 2)) and not 2020 <= y <= 2023]
new = [x for x in hs if x < (2016, 2)]; print(f"  half-years outside 2020 to 2023: {len(hs)}; ending before the first counted quarter: {len(new)}; made of quarters already counted: {len(hs) - len(new)}")
e = {name(c["q"]): (c["ours"] / c["a"] - 1) * 100 for c in C}
print("  our quarterly misses inside one half cancel: " + "; ".join(f"{y} July to September {e[f'{y}Q3']:+.1f}, October to December {e[f'{y}Q4']:+.1f}" for y in (2016, 2017, 2018, 2019, 2024, 2025)))

print("\n7. ROBUSTNESS, frozen hardest")
b4 = [c for c in C if c["q"] < Q("2020Q1")]; af = [c for c in C if c["q"] >= Q("2024Q1")]
show("before 2020", b4, ours, hard); show("since 2024", af, ours, hard)
w, n, x, y, l = comp_(C, ours, hard); print(f"  one win more: {w + 1} of {n}: {word(w + 1, n, l, x, y)} (last 8 then {l} or {l + 1}: {word(w + 1, n, l + 1, x, y, False)}); one win fewer: {w - 1} of {n}: {word(w - 1, n, l, x, y)}; two more: {word(w + 2, n, l + 1, x, y)}")
gain = sorted(C, key=lambda c: off(ours(c), c["a"]) - off(hard(c), c["a"])); show("without our two best (" + ", ".join(name(c["q"]) for c in gain[:2]) + ")", [c for c in C if c not in gain[:2]], ours, hard)
show("without our two worst (" + ", ".join(name(c["q"]) for c in gain[-2:]) + ")", [c for c in C if c not in gain[-2:]], ours, hard)
lo = {word(*(lambda t: (t[0], t[1], t[4], t[2], t[3]))(comp_([c for c in C if c is not o], ours, hard))) for o in C}; print("  each quarter left out in turn:", lo)
show("without October to December (chosen after the score)", [c for c in C if c["q"] % 4 != 3], ours, hard)
show("all, 2020 to 2023 included", ALL, ours, hard)
g = [off(hard(c), c["a"]) - off(ours(c), c["a"]) for c in C]; print(f"  mean gain {mean(g):.2f} points, standard error {st.stdev(g) / math.sqrt(len(g)):.2f}; chance of {w} or more of {n} by coin toss {sum(comb(n, i) for i in range(w, n + 1)) / 2 ** n:.0%}")
u = [off(c["B"] , c["a"]) for c in C]; print(f"  assuming no change at all misses by {mean(u):.1f}%, ours by {x:.1f}%: electricity explains the rest; what stays is revenue per kWh")
