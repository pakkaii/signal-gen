"""Independent review of c_dpm_metals (28 December 2026). Own code, written from frozen_choices.json and frozen_amendment.json; score.py is not imported.
Run: python -X utf8 review.py > out_review.txt    Reads the local tables in data/ (not published). Prints shares and counts only."""
import csv, pathlib, re, statistics as st, collections, glob
import openpyxl
H = pathlib.Path(__file__).resolve().parent; T = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf8")))
N = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
S = lambda n: f"{n // 4}Q{n % 4 + 1}"
UNIT = dict(gold=1000, silver=1000, copper=1, zinc=1, lead=1)               # value in million dollars = units x price / UNIT
COL = dict(copper=64, lead=65, zinc=68, gold=69, silver=71)

def worldbank(path):
    """quarter averages straight from the World Bank file, not from prices.csv"""
    m = collections.defaultdict(list)
    for r in openpyxl.load_workbook(path, read_only=True)["Monthly Prices"].iter_rows(values_only=True):
        if r[0] and re.fullmatch(r"20\d\dM\d\d", str(r[0])):
            for k, c in COL.items():
                if isinstance(r[c], (int, float)): m[k, int(r[0][:4]) * 4 + (int(r[0][5:]) - 1) // 3].append(r[c] / (2204.62262 if k in ("copper", "zinc", "lead") else 1))
    return {k: sum(v) / 3 for k, v in m.items() if len(v) == 3}
WB = worldbank(H.parent / "c_antofagasta/data/CMO-Historical-Data-Monthly.xlsx"); OLD = worldbank(H.parent / "3_gas_storage/data/CMO-Historical-Data-Monthly.xlsx")

SOLD, MADE, UNBOOKED, NOTICE = collections.defaultdict(dict), collections.defaultdict(dict), collections.defaultdict(dict), {}
for r in T("units.csv"):
    q, k = N(r["quarter"]), (r["mine"], r["metal"])
    (SOLD if r["booked"] == "y" else UNBOOKED)[q][k] = float(r["sold"] or 0)
    if r["produced"]: MADE[q][k] = float(r["produced"])
    if r["kind"] == "notice": NOTICE[q] = r["printed"]
REV, OUT = collections.defaultdict(dict), {}
for r in T("revenue.csv"): q = N(r["quarter"]); REV[q][r["mine"]] = float(r["revenue"]); OUT[q] = r["results_date"]
PLAN = [(int(r["year"]), r["printed"], r["mine"], r["metal"], float(r["low"]), float(r["high"])) for r in T("guidance.csv")]
mean = st.mean

def build(q, P=WB, same_day=True, base_vares=None, figure=None, literal=False):
    """forecast of quarter q on its notice day. base_vares: are Vares' past quarters in the base."""
    v_now = q >= N("2025Q4" if literal else "2026Q1"); bv = v_now if base_vares is None else base_vares
    keep = lambda d, v: {k: x for k, x in d.items() if v or (k[0] if isinstance(k, tuple) else k) != "Vares"}
    val = lambda d, at: sum(x * P[k[1], at] / UNIT[k[1]] for k, x in d.items())
    day = NOTICE[q]; past = [p for p in sorted(REV, reverse=True) if p < q and OUT[p] < day]; L = past[0]
    if len(past) < 4: return None
    if literal: sold = {p: keep(SOLD[p], p >= N("2026Q1")) for p in past}; rev = {p: sum(keep(REV[p], p != N("2025Q3")).values()) for p in past}
    else: sold = {p: keep(SOLD[p], bv) for p in past}; rev = {p: sum(keep(REV[p], bv).values()) for p in past}
    ratio = lambda m: sum(rev[p] for p in past[:m]) / sum(val(sold[p], p) for p in past[:m])
    r4, r1, r2 = ratio(4), ratio(1), ratio(2)
    now = keep(SOLD[q], q >= N("2026Q1"))                                    # the notice prints metal sold by Vares only from 2026Q1
    f = dict(q=q, a=sum(keep(REV[q], v_now).values()) if figure is None else figure, ours=val(now, q) * r4, short=val(now, q) * r1)
    moved = lambda p: rev[p] * val(sold[p], q) / val(sold[p], p) if p in rev else None
    avg = {m: mean(moved(p) for p in past[:m]) for m in (3, 4, 6, 8) if len(past) >= m}
    met = {m: mean(val(sold[p], q) for p in past[:m]) for m in (3, 4, 6, 8) if len(past) >= m}
    ya = moved(q - 4); last = moved(L)
    # yearly plan for metal sold
    y, k = divmod(q, 4); newest = {}
    for g in sorted(PLAN):
        if g[0] == y and (g[1] <= day if same_day else g[1] < day): newest[g[2], g[3]] = g[4:]
    done = lambda m, me, p: sum(x for d in (SOLD[p], UNBOOKED[p]) for (a, b), x in keep(d, v_now if base_vares is None else True).items() if b == me and m in ("ALL", a))
    pl = {}
    if newest and all(p in rev for p in range(y * 4, q)):
        for how in ("even", "half-year", "flat", "low", "high", "between"):
            tot = 0
            for (m, me), (lo, hi) in newest.items():
                t = {"low": lo, "high": hi, "between": .75 * lo + .25 * hi}.get(how, (lo + hi) / 2); d = sum(done(m, me, p) for p in range(y * 4, q))
                u = t / 4 if how == "flat" else max(t / 2 - d, 0) if how == "half-year" and k == 1 else max(t - d, 0) / (4 - k)
                tot += u * P[me, q] / UNIT[me]
            pl[how] = tot
    # metal made but not yet sold last quarter, as printed in last quarter's own notice, comes on top of the usual sales
    stock = None
    if all(MADE.get(p) for p in past[:4]):
        made = {p: val(keep(MADE[p], bv), q) for p in past[:4]}; share = sum(val(sold[p], q) for p in past[:4]) / sum(made.values()); stock = made[L] * share - val(sold[L], q)
    X = {}
    def add(n, v, fallback): X[n] = v if v is not None else fallback
    for m in avg: X[f"average of last {m} x prices"] = avg[m]
    X["year ago x prices"], X["last quarter x prices"], X["half last, half year ago x prices"] = ya, last, (ya + last) / 2
    for m in avg: X[f"half year ago, half average of last {m} x prices"] = (ya + avg[m]) / 2
    named = set(X)
    for how in ("even", "half-year", "flat", "low", "high", "between"):
        for rn, rr in (("4-quarter", r4), ("last quarter's", r1), ("2-quarter", r2)):
            g = pl[how] * rr if how in pl else None
            add(f"plan ({how}), {rn} ratio", g, avg[4])
            for m in avg:
                b = f"half plan ({how}), half average of last {m} x prices, {rn} ratio"; add(b, (g + avg[m]) / 2 if g else None, avg[m])
                b2 = f"half plan ({how}), half average METAL of last {m}, {rn} ratio"; add(b2, (g + met[m] * rr) / 2 if g else None, met[m] * rr)
                if rn == "4-quarter" and how == "even": named.add(b)
                add(f"a third each: plan ({how}), average of last {m}, year ago x prices, {rn} ratio", (g + avg[m] + ya) / 3 if g else None, (avg[m] + ya) / 2)
                add(f"two thirds plan ({how}), one third average METAL of last {m}, {rn} ratio", (2 * g + met[m] * rr) / 3 if g else None, met[m] * rr)
            add(f"half plan ({how}), half year ago x prices, {rn} ratio", (g + ya) / 2 if g else None, (ya + avg[4]) / 2)
            add(f"half plan ({how}), half last quarter x prices, {rn} ratio", (g + last) / 2 if g else None, (last + avg[4]) / 2)
            if rn == "4-quarter" and how == "even": named |= {f"plan ({how}), {rn} ratio", f"half plan ({how}), half year ago x prices, {rn} ratio", f"half plan ({how}), half last quarter x prices, {rn} ratio"}
    for rn, rr in (("last quarter's", r1), ("2-quarter", r2)):
        for m in met: X[f"average METAL of last {m} x prices, {rn} ratio"] = met[m] * rr
        X[f"year-ago METAL x prices, {rn} ratio"] = val(sold[q - 4], q) * rr
        for m in met: X[f"half year-ago METAL, half average METAL of last {m}, {rn} ratio"] = (val(sold[q - 4], q) + met[m]) / 2 * rr
    f["stock"] = {f"average METAL of last {m} plus last quarter's unsold metal, {rn} ratio": (met[m] + (stock or 0)) * rr for m in met for rn, rr in (("4-quarter", r4), ("last quarter's", r1))}
    if "even" in pl: f["stock"].update({f"half plan, half average METAL of last {m} plus unsold metal, last quarter's ratio": (pl["even"] + met[m] + (stock or 0)) / 2 * r1 for m in met})
    else: f["stock"].update({f"half plan, half average METAL of last {m} plus unsold metal, last quarter's ratio": (met[m] + (stock or 0)) * r1 for m in met})
    f["rivals"], f["named"] = X, named
    return f

def word(w, n, w8, o, r):
    base = lambda w, w8: "worth building" if w / n >= .7 and w8 >= 5 and o < r else "caution" if o <= .9 * r and w / n >= .5 else "skip"
    if n < 12: return "too few"
    g = base(w, w8); return "caution" if g == "worth building" and base(w - 1, w8 - 1) != g else g
ORDER = ["skip", "caution", "worth building"]
def duel(C, get, own="ours"):
    out = []
    for scaled in (0, 1):
        A = mean(c["a"] for c in C); d = [A if scaled else c["a"] for c in C]
        o = [abs(c[own] - c["a"]) / x for c, x in zip(C, d)]; r = [abs(get(c) - c["a"]) / x for c, x in zip(C, d)]; w = [a < b for a, b in zip(o, r)]
        out.append((sum(w), len(w), sum(w[-8:]), mean(o), mean(r), word(sum(w), len(w), sum(w[-8:]), mean(o), mean(r))))
    return out
line = lambda n, d: print(f"  {n:92s} " + " | ".join(f"{w}/{k}, last 8 {e}, {o:.2%} / {r:.2%} {g}" for w, k, e, o, r, g in d))
low = lambda d: min((x[5] for x in d), key=lambda g: ORDER.index(g) if g in ORDER else -1)

COUNTED = [q for q in sorted(NOTICE) if not 2020 <= q // 4 <= 2023 and q != N("2018Q3")]
C = [build(q) for q in COUNTED]; NAMED = sorted(C[0]["named"])
print("1. Rebuilt score:", len(C), "counted quarters", S(COUNTED[0]), "to", S(COUNTED[-1]))
fc = {r["quarter"]: r for r in T("forecasts.csv")}
print("   forecasts and figures equal to the study's (to the cent of a million):", sum(abs(c["ours"] - float(fc[S(c["q"])]["ours"])) < .006 and abs(c["a"] - float(fc[S(c["q"])]["actual"])) < .006 for c in C), "of", len(C))
def hardest(C, names, i, key="rivals"): return min(names, key=lambda n: duel(C, lambda c: c[key][n])[i][4])
for i, t in ((0, "share of the quarter itself"), (1, "share of the average quarter")): n = hardest(C, NAMED, i); print("   hardest named rival by", t + ":"); line(n, duel(C, lambda c: c["rivals"][n]))
print("   next one:"); n = "half plan (even), half average of last 3 x prices, 4-quarter ratio"; line(n, duel(C, lambda c: c["rivals"][n]))

print("\n2. All rivals, the added ones too (none uses this quarter's notice)")
ALLN = list(C[0]["rivals"]); D = {n: duel(C, lambda c: c["rivals"][n]) for n in ALLN}
print("  ", len(ALLN), "rivals,", len(NAMED), "of them named before the score; words:", dict(collections.Counter(low(d) for d in D.values())))
for i, t in ((0, "quarter itself"), (1, "average quarter")):
    print("   smallest miss,", t)
    for n in sorted(ALLN, key=lambda n: D[n][i][4])[:8]: line(n, D[n])
print("   the tester's hardest added rival, rebuilt:"); n = "half plan (even), half average METAL of last 8, last quarter's ratio"; line(n, D[n])
print("   metal made but not sold last quarter (printed in last quarter's notice) added:")
for n in sorted(C[0]["stock"], key=lambda n: duel(C, lambda c: c["stock"][n])[0][4])[:5]: line(n, duel(C, lambda c: c["stock"][n]))
print("   shorter form (last quarter's ratio) against the two hardest:")
for n in sorted(ALLN, key=lambda n: D[n][0][4])[:2]: line(n, duel(C, lambda c: c["rivals"][n], own="short"))

print("\n3. Leave one quarter out: word against the hardest (named / all rivals)")
for nm, names in (("named", NAMED), ("all", ALLN)):
    w = []
    for c in C:
        K = [x for x in C if x is not c]; w.append(min((duel(K, lambda x, n=hardest(K, names, i): x["rivals"][n])[i][5] for i in (0, 1)), key=ORDER.index))
    print("  ", nm, dict(collections.Counter(w)))

print("\n4. Changes after the freeze (Vares, plan dates)")
def words(C, t):
    a, b = (hardest(C, NAMED, i) for i in (0, 1)); da, db = duel(C, lambda c: c["rivals"][a])[0], duel(C, lambda c: c["rivals"][b])[1]
    print(f"   {t:86s} {da[0]}/{da[1]}, last 8 {da[2]}, {da[3]:.2%} / {da[4]:.2%} {da[5]} | {db[0]}/{db[1]}, last 8 {db[2]}, {db[3]:.2%} / {db[4]:.2%} {db[5]}")
words(C, "as scored")
words([build(q, same_day=False) for q in COUNTED], "plan must be printed BEFORE the notice day (frozen wording)")
words([build(q) for q in COUNTED if q not in (N("2025Q3"), N("2025Q4"))], "without the two quarters where Vares is taken out of the figure")
words([c for c in C if c["q"] < N("2025Q3")], "without every quarter the Vares change touches (2025Q3 to 2026Q3)")
words([build(q, literal=True, same_day=False) for q in COUNTED], "untouched frozen rule (Vares in from 2025Q4, though that notice prints no metal for it)")
words([build(q, figure=sum(REV[q].values())) if q in (N("2025Q3"), N("2025Q4")) else c for q, c in zip(COUNTED, C)], "whole group revenue in 2025Q3 and 2025Q4")

print("\n5. Prices")
ds = [(abs(OLD[k] / WB[k] - 1), k) for k in OLD if k in WB and k[1] >= N("2015Q1")]; print("   November 2026 file against December 2026 file, quarters 2015 on:", len(ds), "averages,", sum(d > 1e-9 for d, _ in ds), "different; largest", f"{max(ds)[0]:.3%}")
dg = []; dd = []
for r in T("revenue.csv"):
    q = N(r["quarter"])
    if q not in COUNTED or r["mine"] != "Chelopech": continue
    t = open(glob.glob(str(H / "data/reports" / (r["source"] + "_*.txt")))[0], encoding="utf8", errors="replace").read()
    m = re.search(r"LBMA gold(?: \(\$/ounce\)|\s)((?:[^\n]*\n){1,5})", t); v = re.findall(r"(?<![\d,.])([1-4],\d{3})(?![\d,])", m.group(1)) if m else []
    if v: dg.append((float(v[0].replace(",", "")) / WB["gold", q] - 1, S(q)))
    m = re.search(r"prepared\s+as\s+at\s+(\w+ \d+,\s+\d{4})", t)
    if m:
        import datetime as dt
        dd.append((S(q), dt.datetime.strptime(" ".join(m.group(1).split()), "%B %d, %Y").date().isoformat() == OUT[q]))
print("   gold price of the quarter in the company's own report against the World Bank average:", len(dg), "quarters; median gap", f"{st.median(abs(x) for x, _ in dg):.2%}", "largest", max(dg, key=lambda x: abs(x[0])))
print("   results day against 'prepared as at' in the report:", sum(b for _, b in dd), "of", len(dd), "equal; different:", [q for q, b in dd if not b])
gap = [int(NOTICE[q][8:]) for q in COUNTED]; print("   notices came on day", min(gap), "to", max(gap), "of the month after the quarter")
