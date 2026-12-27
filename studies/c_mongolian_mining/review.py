"""Independent review, 27 December 2026. Own readers and own arithmetic; score.py is not imported.
Run from this folder: python -X utf8 review.py > out_review.txt      Reads the saved pages and documents in data/ (kept local)."""
import csv, glob, html, io, math, pathlib, re, statistics as st, zipfile
H = pathlib.Path(__file__).resolve().parent
D = H / "data/docs"
rd = lambda p: list(csv.DictReader(open(H / p, encoding="utf-8-sig")))
f = lambda s: float(re.sub(r"[−–－]", "-", s).replace(",", "").replace(" ", ""))

print("1. PRICE PAGES, read row by row from the page tables")
page, unread = {}, []
for p in sorted(glob.glob(str(H / "data/prices/p_*.html"))):
    key = re.search(r"p_(\d{6})_(\d)", p).groups()
    raw = open(p, encoding="utf-8", errors="replace").read()
    for tr in re.findall(r"<tr.*?</tr>", raw, flags=re.S | re.I):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip() for x in re.findall(r"<td.*?</td>", tr, flags=re.S | re.I)]
        c = [x for x in c if x]
        if c and re.match(r"焦煤|coking coal", c[0], re.I):
            n = [f(x) for x in c[1:] if re.fullmatch(r"[-−–－]?\s?[\d,]+(\.\d+)?", x)]
            if len(n) >= 3:
                page[(key[0], int(key[1]))] = ("one-third" if re.search(r"1\s*[/／]\s*3", c[0]) else "main", n[0], n[1])
                break
    else:
        unread.append(key)
print(f"   bureau pages read by my reader: {len(page)}; not read: {unread}")
mine = dict(page)
for r in rd("data/pictures.csv"):
    page.setdefault((r["month"], int(r["ten_days"])), (r["grade"], float(r["price"]), float(r["change"])))
val = {q: (g, v) for q, (g, v, c) in page.items()}
for q in sorted(page):
    m, d = q
    b = (m, d - 1) if d > 1 else ((f"{int(m[:4]) - 1}12" if m[4:] == "01" else f"{int(m) - 1}"), 3)
    val.setdefault(b, (page[q][0], round(page[q][1] - page[q][2], 1)))
a, b = page[("202001", 1)], page[("201912", 3)]
J = (a[1] - a[2]) / b[1]
theirs = {(r["month"], int(r["ten_days"])): (r["grade"], float(r["price"])) for r in rd("data/prices.csv")}
print("   ten-day prices: mine", len(val), "tester", len(theirs), "| different:", [(q, val.get(q), theirs.get(q)) for q in sorted(set(val) | set(theirs)) if val.get(q) != theirs.get(q)])
print(f"   join of the two grades at 1 January 2020: {J:.4f}")
heads = 0
for (m, d) in mine:
    t = re.sub(r"<[^>]+>", "", open(H / f"data/prices/p_{m}_{d}.html", encoding="utf-8", errors="replace").read())
    heads += bool(re.search(rf"{m[:4]}年{int(m[4:])}月{'上中下'[d - 1]}旬", t))
print(f"   pages naming their own ten days in Chinese: {heads} of {len(mine)} (the rest are mostly English pages)")

print("\n2. TONNES, read from the notices (thousand), and revenue from the results")
q3, tab = {}, {(r["company"], r["period"]): r for r in rd("tonnes.csv")}
for y in range(2017, 2027):
    for k in range(1, 5):
        p = D / f"MMC_n_{y}Q{k}.txt"
        if p.exists():
            l = next(l for l in p.read_text(encoding="utf-8").split("\n") if re.search(r"(?i)sold kt [\d,]+\.\d", l))
            n = [f(x) for x in re.findall(r"(?<![+\-–\d])[\d,]+\.\d(?!\d*%)", l.split("kt", 1)[1] if "kt" in l else l.split("Kt", 1)[1])]
            q3[(y, k)] = n[1] if y == 2017 and k < 4 else n[0]
            if (y, k) == (2017, 3): q316 = n[0]
            if (y, k) == (2017, 4): q416 = n[1]
ten = lambda p: q3[(int(p[:4]), 1 if p[5] == "1" else 3)] + q3[(int(p[:4]), 2 if p[5] == "1" else 4)]
bad = [(p, ten(p), r["tonnes"]) for (c, p), r in tab.items() if c == "MMC" and abs(ten(p) - float(r["tonnes"])) > .051]
print("   half-year tonnes rebuilt from", len(q3), "notices; different from tonnes.csv:", bad)
REV, cum = {}, {}
for y in range(2014, 2027):
    for h in (1, 2):
        p = D / f"MMC_r_{y}H{h}.txt"
        if p.exists():
            m = re.search(r"\nRevenue (?:\d+(?:\(a\))? )?([\d,]{6,}) [\d,]{6,}\n", p.read_text(encoding="utf-8"))
            cum[(y, h)] = f(m[1]) / 1000
for (y, h), v in cum.items():
    REV[f"{y}H{h}"] = v if h == 1 else v - cum[(y, 1)]
R0 = {r["period"]: r for r in rd("revenue.csv") if r["company"] == "MMC"}
print("   revenue rebuilt for", len(REV), "halves; different from revenue.csv:", [(p, v, R0[p]["revenue"]) for p, v in REV.items() if abs(v - float(R0[p]["revenue"])) > .0011])
GOLD = {"2025H2": 31.124, "2026H1": 94.187}
GSUM = {"2025H2": 7434 * 4153.25 / 1e6, "2026H1": (8527 * 4872 + 11709 * 4493) / 1e6}

print("\n3. SCORE")
fx = {}
with zipfile.ZipFile(H / "data/eurofxref-hist.zip") as z:
    for r in csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())):
        if r["Date"] >= "2015-06" and "N/A" not in (r["USD"], r["CNY"]):
            fx.setdefault(r["Date"][:7].replace("-", ""), []).append(float(r["USD"]) / float(r["CNY"]))
fx = {m: st.mean(v) for m, v in fx.items()}
vat = lambda m: 1.17 if m < "201805" else 1.16 if m < "201904" else 1.13
mon = {}
for (m, d), (g, v) in val.items():
    mon.setdefault(m, []).append(v * (J if g == "one-third" else 1))
mon = {m: st.mean(v) for m, v in mon.items()}
def step(m, n):
    k = int(m[:4]) * 12 + int(m[4:]) - 1 + n
    return f"{k // 12}{k % 12 + 1:02d}"
allm = [step("201601", i) for i in range(132)]
gaps = [m for m in allm if m not in mon]
for m in gaps:                                  # straight line, gaps of at most two months
    a = next((i for i in range(1, 3) if step(m, -i) in mon and step(m, -i) not in gaps), None)
    b = next((i for i in range(1, 3) if step(m, i) in mon and step(m, i) not in gaps), None)
    if a and b and a + b <= 3:
        mon[m] = mon[step(m, -a)] + (mon[step(m, b)] - mon[step(m, -a)]) * a / (a + b)
def price(p, lag=0, usd=1, src=None):
    s = src or mon
    ms = [step(p[:4] + ("01" if p[5] == "1" else "07"), i - lag) for i in range(6)]
    return st.mean(s[m] / vat(m) * (fx[m] if usd else 1) for m in ms) if all(m in s for m in ms) else None
def bk(p, n):
    k = int(p[:4]) * 2 + int(p[5]) - 1 - n
    return f"{k // 2}H{k % 2 + 1}"
def g(p, n, **k):                               # price growth from n halves ago to p; 1 if a price is missing
    x, y = price(p, **k), price(bk(p, n), **k)
    return x / y if x and y else 1
coal = lambda p: REV[p] - GOLD.get(p, 0)
T16 = 119.313 / 77.2 * 1000 - 31.066 / 52.2 * 1000
last_t = lambda p: T16 if p == "2017H1" else ten(bk(p, 1))
def lines(p, t16=None, **k):
    G = GSUM.get(p, 0)
    q = ten(p) / (t16 if t16 and p == "2017H1" else last_t(p))
    c1, c2, c3 = (coal(bk(p, n)) for n in (1, 2, 3))
    g1, g2 = g(p, 1, **k), g(p, 2, **k)
    o = {"main": c1 * q * g1, "with tonnes: half the price move": c1 * q * g1 ** .5, "with tonnes: no price step": c1 * q,
         "with tonnes: price one month earlier": c1 * q * g(p, 1, lag=1),
         "T last half x price": c1 * g1, "T mean(last half, year ago) x price": (c1 * g1 + c2 * g2) / 2, "T last half": c1, "T year ago x price": c2 * g2, "T mean(last half, year ago)": (c1 + c2) / 2,
         "R1 last half x half the price move": c1 * g1 ** .5, "R2 mean(last half, year ago), half the price move": (c1 * g1 ** .5 + c2 * g2 ** .5) / 2,
         "R3 last half x price one month earlier": c1 * g(p, 1, lag=1), "R4 mean(last half, year ago) x price one month earlier": (c1 * g(p, 1, lag=1) + c2 * g(p, 2, lag=1)) / 2,
         "R6a last half x price in yuan": c1 * g(p, 1, usd=0), "R6b mean(last half, year ago) x price in yuan": (c1 * g(p, 1, usd=0) + c2 * g(p, 2, usd=0)) / 2,
         "R7 middle of three": st.median([c1 * g1, c2 * g2, c1])}
    s = [coal(bk(p, n)) / coal(bk(p, n + 1)) / g(bk(p, n), 1) for n in (2, 4)]
    o["R5 last half x price x usual season"] = c1 * g1 * math.sqrt(s[0] * s[1])
    return {k: v + G for k, v in o.items()}
C = [f"{y}H{h}" for y in (2017, 2018, 2019, 2024, 2025) for h in (1, 2)] + ["2026H1"]
F = {p: lines(p) for p in C}
def tell(P, F, title):
    e = {k: st.mean(abs(F[p][k] / REV[p] - 1) for p in P) for k in F[P[0]]}
    win = lambda k, Q=P: sum(abs(F[p]["main"] / REV[p] - 1) < abs(F[p][k] / REV[p] - 1) for p in Q)
    print(f"\n   {title} ({len(P)} half-years)")
    for k in sorted(e, key=e.get):
        print(f"     {e[k]:6.1%}  main wins {win(k):2d}, last 8: {win(k, P[-8:])}  {k}")
    return e
e = tell(C, F, "Counted half-years; T = the tester's rivals, R = mine")
print("\n   half     reported   main   miss   mean x price  | against out_first.txt")
old = {m[1]: (float(m[2]), float(m[3])) for m in re.finditer(r"\n   (20\d\dH\d)\s+([\d.]+)\s+([\d.]+)\s+[+-]", (H / "out_first.txt").read_text(encoding="utf-8").split("== Hidili")[0])}
for p in C:
    k = "T mean(last half, year ago) x price"
    print(f"   {p} {REV[p]:9.1f} {F[p]['main']:7.1f} {F[p]['main'] / REV[p] - 1:+6.1%} {F[p][k]:8.1f} {F[p][k] / REV[p] - 1:+6.1%} | tester {old[p][1]}, {'same' if abs(old[p][1] - F[p]['main']) < .051 else 'DIFFERENT'}")
for t, P in (("2017 to 2019", C[:6]), ("Since 2024", C[6:]), ("Without the first half of 2017", C[1:])):
    tell(P, F, t)

print("\n4. SECOND HALF OF 2016 AND FEBRUARY 2016")
a17 = REV["2017H1"]
later = q316 + q416
for lab, t in (("tester: year and half from revenue / printed average price", T16), ("second half alone: 88.247 / 92.8", (119.313 - 31.066) / 92.8 * 1000),
               ("printed later in the 2017 notices", later), ("rounded tonnes, 1.5 less 0.6 million", 900), ("rounding low, 1.45 less 0.65", 800), ("rounding high, 1.55 less 0.55", 1000)):
    v = lines("2017H1", t)
    print(f"   {lab}: {t:.0f} thousand, forecast {v['main']:.1f}, miss {v['main'] / a17 - 1:+.1%}; win against each rival without tonnes: {all(abs(v['main'] / a17 - 1) < abs(x / a17 - 1) for k, x in v.items() if k[0] in 'TR')}")
for f16 in (450, 510, 600):
    alt = dict(mon); alt["201602"] = f16 * J
    v = {p: lines(p, src=alt) for p in C}
    ee = lambda k: st.mean(abs(v[p][k] / REV[p] - 1) for p in C)
    k = "T mean(last half, year ago) x price"
    print(f"   February 2016 set to {f16} yuan: main {ee('main'):.2%}, hardest {ee(k):.2%}, wins {sum(abs(v[p]['main'] / REV[p] - 1) < abs(v[p][k] / REV[p] - 1) for p in C)}")

print("\n5. LIVE QUESTION: wins and misses with one half-year left out, best forecast without tonnes chosen anew each time (T and R)")
for d in C:
    P = [p for p in C if p != d]
    E = {k: st.mean(abs(F[p][k] / REV[p] - 1) for p in P) for k in F[d]}
    k = min((k for k in E if k[0] in "TR"), key=E.get)
    print(f"   without {d}: main {E['main']:.1%}, half the price move {E['with tonnes: half the price move']:.1%}, best without tonnes {E[k]:.1%} ({k})")
diff = [abs(F[p]["T mean(last half, year ago) x price"] / REV[p] - 1) - abs(F[p]["main"] / REV[p] - 1) for p in C]
print(f"   gain a half-year in points: mean {st.mean(diff) * 100:.1f}, standard error {st.stdev(diff) / math.sqrt(len(diff)) * 100:.1f}, middle {st.median(diff) * 100:.1f}")

print("\n6. GRADES OF COAL IN THE NOTICES (thousand tonnes: hard, semi-soft, mid-ash)")
Y24, Y25 = (4728.3, 448.9, 2704.9), (4920.5, 452.5, 2848.4)
mix = {"2024H1": (2513.2, 223.1, 1228.3), "2025H1": (1079.4 + 959.0, 72.2 + 223.5, 448.7 + 557.2)}
mix["2024H2"] = tuple(a - b for a, b in zip(Y24, mix["2024H1"])); mix["2025H2"] = tuple(a - b for a, b in zip(Y25, mix["2025H1"]))
money = {"2024H1": (437.887, 30.097, 69.468), "2025H1": (236.511, 26.685, 50.348)}
money["2024H2"] = tuple(a - b for a, b in zip((796.476, 57.860, 158.594), money["2024H1"])); money["2025H2"] = tuple(a - b for a, b in zip((558.121, 42.578, 137.323), money["2025H1"]))
for p in sorted(mix):
    o = coal(p) - sum(money[p])
    print(f"   {p}: tonnes {[round(x) for x in mix[p]]}, share mid-ash {mix[p][2] / sum(mix[p]):.0%}, USD per tonne {[round(a / b * 1000, 1) for a, b in zip(money[p], mix[p])]}, thermal and other coal {o:.1f} million; sum of grades {sum(mix[p]):.1f} against {ten(p):.1f}")
for p in ("2024H2", "2025H1", "2025H2"):
    b = bk(p, 1); other = coal(b) - sum(money[b])
    base = sum(m / t * n for m, t, n in zip(money[b], mix[b], mix[p])) + other * ten(p) / ten(b)
    alone = sum(m / t * n for m, t, n in zip(money[b], mix[b], mix[p])) + other
    print(f"   {p}, by grade (line 9): {base * g(p, 1) + GSUM.get(p, 0):.1f}, miss {(base * g(p, 1) + GSUM.get(p, 0)) / REV[p] - 1:+.1%}; main {F[p]['main'] / REV[p] - 1:+.1%}; by grade without price step {(base + GSUM.get(p, 0)) / REV[p] - 1:+.1%}")
b, p = "2025H1", "2025H2"
t = lambda x: x / 1000
r1 = coal(b) * ten(p) / ten(b); m1 = sum(m / t_ * n for m, t_, n in zip(money[b], mix[b], mix[p])); o1 = coal(b) - sum(money[b]); o2 = coal(p) - sum(money[p])
print(f"   second half 2025, coal revenue per tonne {coal(b) / ten(b) * 1000:.1f} to {coal(p) / ten(p) * 1000:.1f} ({coal(p) / ten(p) / (coal(b) / ten(b)) - 1:+.1%}): mix of washed grades {(m1 / sum(mix[p]) - sum(money[b]) / sum(mix[b])) / (coal(b) / ten(b)):+.1%}, prices within grades {(sum(money[p]) - m1) / sum(mix[p]) / (coal(b) / ten(b)):+.1%}, thermal and other coal {(o2 / ten(p) - o1 / ten(b)) / (coal(b) / ten(b)):+.1%}; official price {g(p, 1) - 1:+.0%}")
a1, a2 = 1277, (364.8 * 1179 + 499.0 * 1076) / (364.8 + 499.0)
v = coal("2024H1") * a2 / a1
print(f"   second half 2024, last half x the company's own auction price ({a1} to {a2:.0f} yuan, currency left out): {v:.1f}, miss {v / REV['2024H2'] - 1:+.1%} (line 8); same x tonnes: {v * ten('2024H2') / ten('2024H1') / REV['2024H2'] - 1:+.1%}; main {F['2024H2']['main'] / REV['2024H2'] - 1:+.1%}")
print(f"\n7. LIVE, second half of 2026 so far: official price in dollars {g('2026H2', 1) - 1:+.1%}")
