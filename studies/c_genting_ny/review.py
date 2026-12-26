"""Independent review of the Genting Malaysia test. Written from frozen_choices.json, without importing score.py or make_signal.py.
Rebuilds New York's sums, the exchange rates and the reported figures from the saved files. Prints percentages, counts and US$ totals only."""
import csv, io, re, sys, zipfile, pathlib, datetime, subprocess, collections, xlrd, openpyxl
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; D = H / "data"
QS = [f"{y}Q{q}" for y in range(2011, 2027) for q in (1, 2, 3, 4)]
prev = lambda q, n: QS[QS.index(q) - n]
months = lambda q: [f"{q[:4]}-{3 * int(q[5]) - 2 + i:02d}" for i in range(3)]
# ---- 1. New York. Payments = net win less education less gaming floor & admin (a different route from the tester's, who added up the paid columns)
def sheets(f):
    p = D / "ny" / f
    if f.endswith("xls"):
        for s in (w := xlrd.open_workbook(p)).sheets():
            yield [[xlrd.xldate_as_datetime(c.value, w.datemode) if c.ctype == 3 else c.value for c in s.row(i)] for i in range(s.nrows)]
    else:
        for s in openpyxl.load_workbook(p, data_only=True).worksheets: yield [list(r) for r in s.iter_rows(values_only=True)]
def table(f):
    out = {}
    for g in sheets(f):
        h = next(i for i, r in enumerate(g) if str(r[0]).strip() == "Month")
        names = [" ".join(f"{g[h-1][j] or ''} {g[h][j] or ''}".split()) for j in range(len(g[h]))]
        for r in g[h + 1:]:
            if str(r[0]).strip() == "Total": break
            if isinstance(r[0], datetime.datetime): out[r[0].strftime("%Y-%m")] = {n: v for n, v in zip(names, r) if isinstance(v, (int, float))}
    return out
T = {k: table(f) for k, f in dict(rw="rw_m.xls", nas="nas_m.xls", hv="hv_m.xls", cat="cat_m.xlsx", rwc="rwc_m.xlsx").items()}
def col(d, word): return next((v for k, v in d.items() if k.lower().endswith(word.lower())), 0) or 0
def paid(k, m): d = T[k].get(m, {}); return (col(d, "Net Win") - col(d, "Education Contribution") - col(d, "Gaming Floor & Admin")) / 1e6
ggr = lambda k, m: col(T[k].get(m, {}), "Total GGR") / 1e6
hv = lambda m: col(T["hv"].get(m, {}), "Agent Commission") / 1e6
def state(q, may=.5, only=None):   # may = part of May 2025 counted for Catskills and Hudson Valley
    t = 0
    for m in months(q):
        w = 0 if m < "2025-05" else may if m == "2025-05" else 1
        e = w * (ggr("cat", m) + hv(m)); t += e if only == "empire" else ggr("rwc", m) if only == "casino" else paid("rw", m) + paid("nas", m) + ggr("rwc", m) + e
    return t
sig = {r["month"]: r for r in csv.DictReader(open(D / "signal.csv"))}; big = []
for m, r in sig.items():
    a = sum(float(r[k]) for k in r if k[:2] == "rw" and k != "rwc_ggr") / 1e6; b = sum(float(r[k]) for k in r if k[:3] == "nas") / 1e6
    big += [abs(a - paid("rw", m)), abs(b - paid("nas", m)), abs(float(r["rwc_ggr"]) / 1e6 - ggr("rwc", m)), abs(float(r["cat_ggr"]) / 1e6 - ggr("cat", m)), abs(float(r["hv_commission"]) / 1e6 - hv(m))]
print(f"1. NEW YORK: {len(sig)} months, 5 files each; largest difference from the tester's table US$ {max(big) * 1e6:,.0f} in a month; months more than US$1,000 apart: {sum(x > .001 for x in big)}")
# ---- 2. exchange rates
z = zipfile.ZipFile(H.parent / "c_cmport/data/eurofxref-hist-2026-12-23.zip"); x = collections.defaultdict(list)
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))):
    if r["Date"] >= "2011" and "N/A" not in (r["USD"], r["MYR"]): x[f"{r['Date'][:4]}Q{(int(r['Date'][5:7]) + 2) // 3}"].append(float(r["MYR"]) / float(r["USD"]))
FX = {q: sum(v) / len(v) for q, v in x.items()}; tf = {r["quarter"]: float(r["myr_per_usd"]) for r in csv.DictReader(open(D / "fx.csv"))}
print(f"2. RATES: {len(tf)} quarters, largest difference {max(abs(FX[q] / tf[q] - 1) for q in tf) * 100:.4f}%")
# ---- 3. reported figures: every report opened again, read with -layout from the press-release or segment text, next to its printed date
R = {r["quarter"]: float(r["segment_rm_mil"]) for r in csv.DictReader(open(D / "revenue.csv"))}; day = {r["quarter"]: r["results_day"] for r in csv.DictReader(open(D / "revenue.csv"))}
def text(q, how="-layout"): return subprocess.run(["pdftotext", how, "-enc", "UTF-8", str(D / "reports" / f"r{q}.pdf"), "-"], capture_output=True).stdout.decode("utf8", "replace")
said, dated = [], []
for q in R:
    t = " ".join(text(q).split())
    if len(t) < 5000: continue
    # sentence in the press release about the US and the Bahamas
    n = re.findall(r"(?:United States|\bUS\b).{0,400}?RM ?([\d,]+\.\d) ?million", t); n = {float(v.replace(",", "")) for v in n}
    if R[q] in n: said.append(q)
    d = datetime.date.fromisoformat(day[q]) if day[q] else None
    if d and re.search(rf"{d.day} {d.strftime('%B')} {d.year}", t, re.I): dated.append(q)
print(f"3. FIGURES: the press-release sentence on the US and Bahamas gives the same figure in {len(said)} of {len(R)} reports: {' '.join(said)}\n   results day found in {len(dated)} reports; not in: {[q for q in R if q not in dated]}")
TX = {q: " ".join(text(q, "-table").split()) for q in R}
has = lambda q, v: re.search(rf"(?<![\d,.]){re.escape(f'{v:,.1f}')}(?!\d)", TX[q]) is not None
rest = [q for q in R if q not in said and len(TX[q]) > 5000]; print("   the others, figure present in the report's own tables:", {q: has(q, R[q]) for q in rest})
later = {q: has(f"{int(q[:4]) + 1}{q[4:]}", R[q]) for q in R if f"{int(q[:4]) + 1}{q[4:]}" in TX and len(TX[f"{int(q[:4]) + 1}{q[4:]}"]) > 5000}
print(f"   the same figure is printed again a year later in {sum(later.values())} of {len(later)}; not found: {[q for q in later if not later[q]]}")
# ---- 4. frozen forecasts
U = {q: R[q] / FX[q] for q in R}
def ours(q, may=.5, guard=True):
    b, a, n = U[prev(q, 4)], state(prev(q, 4), may), state(q, may)
    return (b - a + n if a < b or not guard else b * n / a) * FX[q]
EMP = {q: float(re.search(r"\(.Empire.\).{0,60}?(?:contributed|added) RM([\d.]+) million", " ".join(text(q).split()))[1]) for q in ("2025Q2", "2025Q3", "2025Q4")}   # Empire's own revenue, read from the reports (kept local)
CH = ("2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3")
def mean(q, n): return sum(U[prev(q, i)] for i in range(1, n + 1)) / n * FX[q] if all(prev(q, i) in U for i in range(1, n + 1)) else U[prev(q, 4)] * FX[q]
def parts(q):
    f = FX[q]; return {"ya": U[prev(q, 4)] * f, "lq": U[prev(q, 1)] * f, "gr": U[prev(q, 4)] * U[prev(q, 1)] / U[prev(q, 5)] * f if prev(q, 5) in U else U[prev(q, 4)] * f}
def known(q, how="frozen"):   # what a reader of the announcements would say after a change
    d1, d2, f = U[prev(q, 1)], U[prev(q, 2)], FX[q]
    if q == "2026Q3": return (d1 + (d1 - d2) * 27 / 64) * f
    if q == "2025Q3":
        if how == "frozen": return (d1 + (d1 - d2) * 45 / 46) * f
        if how == "june": return (d1 + (d1 - d2) * 2) * f          # one month in, two missing
        if how == "printed": return (d1 + 2 * EMP["2025Q2"] / FX["2025Q2"]) * f   # Q2 2025 report, 28 August 2025: Empire "from June 2025 ... contributed RM... million"
    return d1 * f
def comb(q, ks, how): p = parts(q); return known(q, how) if q in CH else sum(p[k] for k in ks) / len(ks)
def smooth(q, n, how=None): return known(q, how) if how and q in CH else mean(q, n)
RV = {"A24 frozen hardest (mean of 3, knowing the changes)": lambda q: comb(q, ("ya", "lq", "gr"), "frozen"),
      "A23 half year ago, half last quarter, knowing": lambda q: comb(q, ("ya", "lq"), "frozen"),
      "R1 A24 with the right month (June, not mid-May)": lambda q: comb(q, ("ya", "lq", "gr"), "june"),
      "R2 A24 with Empire's printed June revenue x 3": lambda q: comb(q, ("ya", "lq", "gr"), "printed"),
      "R3 half last quarter, half growth, printed": lambda q: comb(q, ("lq", "gr"), "printed")}
for n in (2, 3, 4, 6): RV[f"M{n} average of last {n}"] = lambda q, n=n: smooth(q, n)
for n in (2, 3, 4, 6): RV[f"M{n}k average of last {n}, knowing (frozen)"] = lambda q, n=n: smooth(q, n, "frozen")
for n in (2, 3, 4, 6): RV[f"M{n}p average of last {n}, knowing (printed)"] = lambda q, n=n: smooth(q, n, "printed")
ALL = [q for q in QS if "2013Q1" <= q <= "2019Q4" or "2024Q1" <= q <= "2026Q3"]; B23 = [q for q in ALL if "2015" <= q[:4] <= "2017" or q >= "2024"]; C = [q for q in B23 if q not in ("2025Q2", "2026Q2")]
e = lambda f, q: (f(q) / R[q] - 1) * 100
av = lambda f, Q: sum(abs(e(f, q)) for q in Q) / len(Q)
won = lambda f, g, Q: sum(abs(e(f, q)) < abs(e(g, q)) for q in Q)
def word(w, n, l8, a, b): return "too few" if n < 12 else "worth building" if w / n >= .7 and l8 >= 5 and a < b else "build with caution" if a <= .9 * b and w / n >= .5 else "skip"
def verdict(f, g, Q, flip=0): return word(won(f, g, Q) - flip, len(Q), won(f, g, Q[-8:]) - flip, av(f, Q), av(g, Q))
def line(name, f, g):
    fl = [q for q in C if verdict(f, g, [x for x in C if x != q]) != verdict(f, g, C)]
    print(f"   {name:52s}", " | ".join(f"{t} {av(f, Q):.2f} v {av(g, Q):.2f}, {won(f, g, Q)}/{len(Q)} {verdict(f, g, Q) if len(Q) > 8 else ''}" for t, Q in (("21:", C), ("last 8:", C[-8:]), ("23:", B23), ("39:", ALL))), "| one win flipped:", verdict(f, g, C, 1), "| removal changes it:", fl or "none")
print(f"4. FORMULA: back-up rule used in {sum(state(prev(q, 4)) >= U[prev(q, 4)] for q in ALL)} of {len(ALL)}; New York as a part of the year-ago segment, lowest {min(state(prev(q, 4)) / U[prev(q, 4)] for q in ALL):.3f}, highest {max(state(prev(q, 4)) / U[prev(q, 4)] for q in ALL):.3f}")
print("   ours against each rival (same frozen formula):")
for k, g in RV.items(): line(k, ours, g)
print("   ours with Catskills and Hudson Valley from June 2025 (the right month):"); O6 = lambda q: ours(q, 0)
for k in list(RV)[:1] + list(RV)[2:4]: line(k, O6, RV[k])
K = list(RV); swap = lambda q: ours(q, guard=False); swap6 = lambda q: ours(q, 0, False)
print("   the planned swap run anyway, back-up rule off (never named before the scores, so it cannot set a verdict):")
for k in (K[0], K[2], K[3]): line(k, swap, RV[k])
print("   the same with June:"); line(K[2], swap6, RV[K[2]])
calm = [q for q in C if q < "2025Q2"]; o = sorted(((av(g, calm), k) for k, g in RV.items() if k[0] in "AM" and "knowing (" not in k)); print("   17 quarters before the changes, ours %.2f; rivals:" % av(ours, calm), "; ".join(f"{k[:32]} {v:.2f}" for v, k in o[:6]))
for q in ("2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3"): print(f"   {q}: ours {e(ours, q):+.1f}  ours, June {e(O6, q):+.1f}  A24 {e(RV[list(RV)[0]], q):+.1f}  R1 {e(RV[list(RV)[2]], q):+.1f}  R2 {e(RV[list(RV)[3]], q):+.1f}")
print("   other choices of the two left-out quarters, against A24:")
for t, Q in (("only Q2 2025 back", [q for q in B23 if q != "2026Q2"]), ("only Q2 2026 back", [q for q in B23 if q != "2025Q2"])): g = RV[list(RV)[0]]; print(f"   {t}: {av(ours, Q):.2f} v {av(g, Q):.2f}, {won(ours, g, Q)}/{len(Q)}, {verdict(ours, g, Q)}"); g = RV[K[2]]; print(f"      against R1: {av(ours, Q):.2f} v {av(g, Q):.2f}, {won(ours, g, Q)}/{len(Q)}, {verdict(ours, g, Q)}")
# ---- 5. what is booked: Empire's printed revenue against the state's takings
for q in ("2025Q3", "2025Q4"): print(f"5. BOOKING {q}: Catskills takings + Hudson Valley commission in the state's files are {state(q, only='empire') / (EMP[q] / FX[q]):.0%} of Empire's printed revenue")
m = "2025-06"; print(f"   June 2025: {(ggr('cat', m) + hv(m)) / (EMP['2025Q2'] / FX['2025Q2']):.0%}")
print(f"   Q3 2026, first full casino quarter: the state's sum is {state('2026Q3') / U['2026Q3']:.0%} of the segment; the Queens casino alone {state('2026Q3', only='casino') / U['2026Q3']:.0%}")
