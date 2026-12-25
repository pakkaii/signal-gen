"""Independent rebuild for the review of c_insteel. Written from frozen_choices.json and frozen_amendment.json; shares no code with
score.py or make_signal.py. Reads the raw Census zips and the SEC company facts in data/. Run: python -I -X utf8 review.py"""
import calendar, collections, csv, datetime as dt, glob, io, json, math, os, re, statistics as st, zipfile
import xlrd
D = dt.date
say = print

# ---------- reported figures from the SEC facts, first filed ----------
facts = json.load(open("data/sec/facts.json", encoding="utf8"))["facts"]["us-gaap"]


def flows(tags):
    best = {}
    for t in tags:
        for x in facts.get(t, {}).get("units", {}).get("USD", []):
            if "start" in x and x["form"][:4] in ("10-Q", "10-K"):
                key = (x["start"], x["end"])
                if key not in best or x["filed"] < best[key][0]: best[key] = (x["filed"], x["val"])
    return best


def quarterly(tags):
    f = flows(tags); out = {}
    for (a, b), (filed, v) in f.items():
        if 80 <= (D.fromisoformat(b) - D.fromisoformat(a)).days <= 100: out[b] = v
    for (a, b), (filed, v) in f.items():
        if 355 <= (D.fromisoformat(b) - D.fromisoformat(a)).days <= 375 and b not in out:
            nine = [x[1] for (c, d), x in f.items() if c == a and 260 <= (D.fromisoformat(d) - D.fromisoformat(c)).days <= 285]
            if nine: out[b] = v - nine[0]
    return out


def qidx(end):
    d = D.fromisoformat(end) - dt.timedelta(days=12); return d.year * 4 + (d.month - 1) // 3


GP = quarterly(["GrossProfit"])
SALES = quarterly(["SalesRevenueGoodsNet", "SalesRevenueNet", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "Revenues"])
INV = {}
for x in sorted(facts["InventoryNet"]["units"]["USD"], key=lambda x: x["filed"]): INV.setdefault(x["end"], x["val"])
Q = {qidx(e): dict(m=GP[e] / SALES[e], cost=SALES[e] - GP[e], inv=INV[e]) for e in GP if e in SALES and e in INV}
name = lambda k: f"{k // 4}Q{k % 4 + 1}"

# ---------- Census tables, read from the zips ----------
LINE = re.compile(r"^(\d{4}) (.{30}) (WIRE RODS|WIRE DRAWN)\S*\s*(?:\d+)?\s*([ACS]) (\d+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) (\d\d) (\d{4})")
tab, nat = {}, {}
for p in sorted(glob.glob("data/zip/*.zip")):
    b = os.path.basename(p); ym = re.search(r"_(\d\d)(\d\d)\.zip", b); mi = (2000 + int(ym[1])) * 12 + int(ym[2]) - 1; vin = "P" if b.startswith("steelp") else "F"
    try: z = zipfile.ZipFile(p)
    except zipfile.BadZipFile: continue
    for n in z.namelist():
        low = os.path.basename(n).lower()
        if low in ("fstldata.txt", "pstldata.txt"):
            for ln in z.read(n).decode("latin1").splitlines():
                g = LINE.match(ln)
                if g and g[4] == "C" and int(g[11]) * 12 + int(g[10]) - 1 == mi:
                    a = tab.setdefault((g[3], vin, mi), collections.defaultdict(lambda: [0., 0.]))[g[2].strip()]; a[0] += float(g[5]); a[1] += float(g[8])
        if low in ("steel1cf.xls", "steel1cp.xls"):
            s = xlrd.open_workbook(file_contents=z.read(n)).sheet_by_index(0)
            top = " ".join(str(c) for i in range(10) for c in s.row_values(i))
            if calendar.month_name[int(ym[2])] in top and f"20{ym[1]}" in top:
                for i in range(s.nrows):
                    r = [c for c in s.row_values(i) if c not in ("", None)]
                    if r and str(r[0]).strip().upper() in ("WIRE RODS", "WIRE DRAWN"): nat[(str(r[0]).strip().upper(), vin, mi)] = (1000 * r[2], r[1])

# ---------- steel duty, from the proclamations: list of (first day, rate) per country ----------
EU = set("Austria Belgium Bulgaria Croatia Cyprus Czechia Denmark Estonia Finland France Germany Greece Hungary Ireland Italy Latvia Lithuania Luxembourg Malta Netherlands Poland Portugal Romania Slovakia Slovenia Spain Sweden".split()) | {"Czech Republic", "Federal Republic of Germany"}
A, J, E22 = D(2018, 3, 23), D(2018, 6, 1), D(2022, 1, 1)
END = [(D(2025, 3, 12), .25), (D(2025, 6, 4), .50)]


def steps(c):
    if c in ("Argentina", "Australia", "Brazil") or "Korea" in c: s = []
    elif c in ("Canada", "Mexico"): s = [(J, .25), (D(2019, 5, 20), 0)]
    elif c in EU: s = [(J, .25), (E22, 0)]
    elif c == "United Kingdom": return [(J, .25), (D(2022, 6, 1), 0), (D(2025, 3, 12), .25)]
    elif c == "Japan": s = [(A, .25), (D(2022, 4, 1), 0)]
    elif c == "Ukraine": s = [(A, .25), (D(2022, 6, 1), 0)]
    elif c == "Turkey": s = [(A, .25), (D(2018, 8, 13), .5), (D(2019, 5, 21), .25)]
    else: s = [(A, .25)]
    return s + END


OPT = {}      # switches for the side looks


def duty(c, mi):
    if OPT.get("notariff"): return 0.
    y, m = divmod(mi, 12); n = calendar.monthrange(y, m + 1)[1]; tot = 0
    for d in range(1, n + 1):
        r = 0.
        for a, x in steps(c):
            if D(y, m + 1, d) >= a: r = x
        if OPT.get("apr26") is not None and D(y, m + 1, d) >= D(2026, 4, 6): r = OPT["apr26"]
        if OPT.get("cap25"): r = min(r, .25)
        tot += r
    return tot / n * OPT.get("pass", 1)


PRINT = {}
for r in csv.DictReader(open("print_dates.csv")):
    if r["prelim_release"][:2] == "20": PRINT[int(r["month"][:4]) * 12 + int(r["month"][5:]) - 1] = r["prelim_release"]


def month(prod, mi, vin):
    """{country: (landed value, tonnes)}; '*' = national total only (amendment)"""
    t = tab.get((prod, vin, mi))
    if not t and vin == "F":
        if OPT.get("gap") == "prior": return month(prod, mi - 1, "F")
        t = tab.get((prod, "P", mi))
    if not t: v = nat.get((prod, vin, mi)) or nat[(prod, "P", mi)]; return {"*": v}
    return {c: (v * (1 + duty(c, mi)), w) for c, (v, w) in t.items()}


def pool(prod, months, last, lastvin):
    out = collections.defaultdict(lambda: [0., 0.])
    for mi, w in months:
        if mi >= last: mi, vin = last, lastvin
        else: vin = "F"
        for c, (v, t) in month(prod, mi, vin).items(): out[c][0] += w * v; out[c][1] += w * t
    return out


def ratio(prod, new, old, last, lastvin):
    a, b = pool(prod, new, last, lastvin), pool(prod, old, last, lastvin)
    if "*" in a or "*" in b or OPT.get("national"):
        s = lambda g: sum(x[0] for x in g.values()) / sum(x[1] for x in g.values()); return s(a) / s(b)
    cs = [c for c in a if c in b and min(a[c][1], b[c][1]) >= OPT.get("floor", 500)]
    A_, B_ = sum(a[c][0] for c in cs), sum(b[c][0] for c in cs)
    return math.exp(sum(.5 * (a[c][0] / A_ + b[c][0] / B_) * math.log(a[c][0] / a[c][1] / (b[c][0] / b[c][1])) for c in cs))


def buy(first, S):
    out = []
    for j in range(3):
        lo = math.floor(first + j - S); f = first + j - S - lo; out += [(lo, 1 - f)] + ([(lo + 1, f)] if f > 1e-12 else [])
    return out


SHARE = sorted((r["filed"], 10 * float(r["effect_of_10pct_musd"]) / float(r["cost_of_sales_musd"])) for r in csv.DictReader(open("rod_share.csv", encoding="utf8")))


def model(k, extra=0., flat=None, delay=True, back=1):
    first = k // 4 * 12 + k % 4 * 3; y, m = divmod(first + 2, 12); eoq = D(y, m + 1, calendar.monthrange(y, m + 1)[1]).isoformat()
    last, vin = (first + 1, "P") if PRINT.get(first + 1, "9") <= eoq else (first, "F")
    if name(k) == "2025Q4": last, vin = first - 1, "F"           # October 2025 file came on 8 January 2026
    sh = [s for d, s in SHARE if d <= eoq]; h = sh[-1] if sh else SHARE[0][1]
    b = k - back; bf = first - 3 * back
    stock = lambda e: (flat if flat is not None else max(0, 3 * Q[e]["inv"] / Q[e]["cost"] + extra)) if delay else 0
    now = [(first, 1), (first + 1, 1)] if last >= first + 1 else [(first, 1)]; old = [(bf + i, 1) for i in range(3)]
    g = ratio("WIRE RODS", now, old, last, vin); c = ratio("WIRE RODS", buy(first, stock(k - 1)), buy(bf, stock(b - 1)), last, vin)
    cost = 1 - Q[b]["m"]; rod = h * cost
    return 1 - (rod * c + cost - rod) / (1 + rod * (g - 1)), g, c, rod, 3 * Q[k - 1]["inv"] / Q[k - 1]["cost"]


ALL = [k for k in sorted(Q) if name(k) >= "2015Q4"]; C = [k for k in ALL if not 2020 <= k // 4 <= 2023]
act = {k: Q[k]["m"] for k in Q}
mean = lambda f, ks: st.mean(abs(f[k] - act[k]) * 100 for k in ks)
won = lambda f, h, ks: sum(abs(f[k] - act[k]) < abs(h[k] - act[k]) for k in ks)
last = {k: act[k - 1] for k in ALL}


def show(lab, f, ks=C, h=last): say(f"  {lab:58s} miss {mean(f, ks):.2f}  won {won(f, h, ks)}/{len(ks)}  (rival {mean(h, ks):.2f}; {100 * (1 - mean(f, ks) / mean(h, ks)):+.0f}%)")


say("1. REBUILD, counted quarters", len(C))
X = {k: model(k) for k in ALL}; main = {k: v[0] for k, v in X.items()}
txt = open("out_first.txt", encoding="utf8").read(); theirs = {m[1]: float(m[2]) for m in re.finditer(r"^(\d{4}Q\d)\s+[\d.]+ \|\s+([\d.]+)", txt, re.M)}
acts = {m[1]: float(m[2]) for m in re.finditer(r"^(\d{4}Q\d)\s+([\d.]+) \|", txt, re.M)}
bad = [(name(k), round(100 * main[k], 1), theirs[name(k)]) for k in ALL if abs(round(100 * main[k], 1) - theirs[name(k)]) > .051 or abs(100 * act[k] - acts[name(k)]) > .051]
say("  quarters where my forecast or actual differs from out_first.txt:", bad or "none")
show("main", main); show("last 8", main, C[-8:]); show("to 2019", main, [k for k in C if k < 2020 * 4]); show("2024 on", main, [k for k in C if k >= 2024 * 4]); show("2020-2023, not counted", main, [k for k in ALL if k not in C])
seen = "2024Q4 2025Q1 2025Q2 2025Q3 2025Q4 2026Q1 2026Q2".split(); show("without seven seen", main, [k for k in C if name(k) not in seen])
show("no delay", {k: model(k, delay=False)[0] for k in C}); show("from a year ago", {k: model(k, back=4)[0] for k in C})
show("price held", {k: 1 - (X[k][3] * X[k][2] + 1 - act[k - 1] - X[k][3]) for k in C})

say("\n2. OTHER SIMPLE FORECASTS")
R = {"last quarter": last, "year ago": {k: act[k - 4] for k in ALL}, "average of last two": {k: st.mean(act[k - i] for i in (1, 2)) for k in ALL}, "average of last four": {k: st.mean(act[k - i] for i in range(1, 5)) for k in ALL},
     "average of last eight": {k: st.mean(act[k - i] for i in range(1, 9)) for k in ALL}, "half last quarter, half average of last four": {k: .5 * act[k - 1] + .5 * st.mean(act[k - i] for i in range(1, 5)) for k in ALL}}
for n, f in R.items(): show(n, f); 
say("  main against each:", {n: f"{won(main, f, C)}/28" for n, f in R.items()})


def fit(xs, ys): return sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)


# plain rod price change with lag and slope chosen on earlier quarters only (named in the margins brief)
def plain(k, L):
    first = k // 4 * 12 + k % 4 * 3; lst, vin = (first + 1, "P") if PRINT.get(first + 1) and name(k) != "2025Q4" else (first - (name(k) == "2025Q4"), "F")
    return math.log(ratio("WIRE RODS", [(first + i - L, 1) for i in range(3)], [(first - 3 + i - L, 1) for i in range(3)], lst, vin))


EARLY = [k for k in sorted(Q) if name(k) >= "2014Q3"]
PL = {}
for k in EARLY:
    for L in range(7):
        try: PL[k, L] = plain(k, L)
        except KeyError: pass
f = {}
for k in C:
    past = [j for j in EARLY if j < k and all((j, L) in PL for L in range(7))]
    if len(past) < 8: continue
    best = min(range(7), key=lambda L: sum(abs(fit([PL[j, L] for j in past], [act[j] - act[j - 1] for j in past]) * PL[j, L] - act[j] + act[j - 1]) for j in past))
    f[k] = act[k - 1] + fit([PL[j, best] for j in past], [act[j] - act[j - 1] for j in past]) * PL[k, best]
show(f"plain rod change, lag and slope from earlier quarters", f, sorted(f)); show("   main on the same quarters", main, sorted(f))

say("\n3. CENSUS FILES WITHOUT A COUNTRY TABLE (amendment)")
OPT = {"gap": "prior"}; g = {k: model(k)[0] for k in C}; show("month before instead of any stand-in table", g)
say("    quarters that move by 0.1 point or more:", {name(k): (round(100 * main[k], 1), round(100 * g[k], 1), round(100 * act[k], 1)) for k in C if abs(main[k] - g[k]) >= .001})
OPT = {"national": True}; show("national average for every quarter (duty in)", {k: model(k)[0] for k in C})
OPT = {}
touch = [k for k in C if any(((k // 4 * 12 + k % 4 * 3) + d) in [2015 * 12 + 8, 2015 * 12 + 9, 2016 * 12 + 1, 2016 * 12 + 10, 2017 * 12 + 2, 2017 * 12 + 7, 2017 * 12 + 11] for d in range(-7, 1))]
show(f"leaving out the {len(touch)} quarters the stand-ins can touch", main, [k for k in C if k not in touch])
for mi in (2016 * 12 + 9, 2017 * 12 + 1, 2017 * 12 + 10):       # months where both tables exist: does the preliminary table differ from the final?
    p, q = tab.get(("WIRE RODS", "P", mi)), tab.get(("WIRE RODS", "F", mi))
    if p and q: say(f"    {mi // 12}-{mi % 12 + 1:02d}: preliminary {sum(v[0] for v in p.values()) / sum(v[1] for v in p.values()):.1f} against final {sum(v[0] for v in q.values()) / sum(v[1] for v in q.values()):.1f} dollars a tonne")
dif = [abs(sum(v[0] for v in tab["WIRE RODS", "P", m].values()) / sum(v[1] for v in tab["WIRE RODS", "P", m].values()) / (sum(v[0] for v in tab["WIRE RODS", "F", m].values()) / sum(v[1] for v in tab["WIRE RODS", "F", m].values())) - 1) for (p, v, m) in tab if p == "WIRE RODS" and v == "P" and tab.get(("WIRE RODS", "F", m))]
say(f"    preliminary against final national average, {len(dif)} months with both: average gap {100 * st.mean(dif):.2f}%, largest {100 * max(dif):.2f}%")

say("\n4. TARIFF")
for lab, o in (("no tariff at all", {"notariff": 1}), ("half of the duty reaches the price", {"pass": .5}), ("rate never above 25%", {"cap25": 1}), ("25% from 6 April 2026 instead of 50%", {"apr26": .25}), ("no duty from 6 April 2026", {"apr26": 0.}), ("country minimum 100 t", {"floor": 100}), ("country minimum 2,000 t", {"floor": 2000})):
    OPT = o; show(lab, {k: model(k)[0] for k in C})
OPT = {}

say("\n5. DELAY")
grid = [x / 2 for x in range(-4, 5)]; FULL = [k for k in EARLY if name(k) >= "2014Q4"]; G = {}
for e in grid:
    for k in FULL:
        try: G[e, k] = model(k, extra=e)[0]
        except KeyError: pass
for e in grid: show(f"{e:+.1f} months added", {k: G[e, k] for k in C})
for lab, pool_ in (("all earlier quarters", FULL), ("earlier counted quarters only", [k for k in FULL if k in C or k < C[0]])):
    for need in (4, 8):
        f, ch = {}, {}
        for k in C:
            past = [j for j in pool_ if j < k and all((e, j) in G for e in grid)]
            ch[k] = min(grid, key=lambda e: (st.mean(abs(G[e, j] - act[j]) for j in past), abs(e))) if len(past) >= need else 0
            f[k] = G[ch[k], k]
        show(f"addition chosen from {lab}, from {need} on", f); say("      chosen:", " ".join(f"{ch[k]:+.1f}" for k in C))
for s in (1, 2, 3, 4, 5): show(f"flat {s} months every quarter", {k: model(k, flat=s)[0] for k in C})

say("\n6. ONE QUARTER OUT AT A TIME: does the word change?")


def word(f, ks, h=last):
    a, b, w = mean(f, ks), mean(h, ks), won(f, h, ks); w8 = won(f, h, ks[-8:])
    return "worth building" if w >= .7 * len(ks) and w8 >= 5 and a < b else "caution" if a <= .9 * b and w >= len(ks) / 2 else "skip"


say("  all:", word(main, C), "|", dict(collections.Counter(word(main, [j for j in C if j != k]) for k in C)), "|", {name(k): word(main, [j for j in C if j != k]) for k in C if word(main, [j for j in C if j != k]) != "skip"})
say("\n  quarter: actual, last, main (points)"); [say("   ", name(k), *(f"{100 * x:5.1f}" for x in (act[k], last[k], main[k]))) for k in C]

# ---------- a year of 53 weeks: the quarter after it has 14 weeks of cost, so the months of stock are understated ----------
say("\n7. LONG QUARTERS (July-September 2015, 2020, 2026 had 14 weeks)")
for k in (2015 * 4 + 3,):
    e = Q[k - 1]["cost"]; Q[k - 1]["cost"] = e * 13 / 14; v = model(k)[0]; Q[k - 1]["cost"] = e
    say(f"  {name(k)}: main {100 * main[k]:.1f}, with a 13-week cost {100 * v:.1f}, actual {100 * act[k]:.1f}; average miss becomes {mean({**main, k: v}, C):.2f}")
