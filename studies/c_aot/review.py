"""review.py: the reviewer's own rebuild. Uses the saved documents in data/, none of the tester's code.
The tester's csv files are read only for comparison, results dates and file names. Output: out_review.txt"""
import csv, datetime as dt, itertools, pathlib, random, re, statistics as st, subprocess, sys, warnings
from collections import Counter
import openpyxl, pdfplumber
warnings.filterwarnings("ignore"); sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; DATA = H / "data"; D = dt.date.fromisoformat
rd = lambda n: {D(r["period_end"]): r for r in csv.DictReader(open(H / n, encoding="utf-8"))}
psc, pax = rd("psc.csv"), rd("pax.csv")
END = [dt.date(y, m, d) for y in range(2011, 2028) for m, d in ((3, 31), (6, 30), (9, 30), (12, 31))]
def back(p, k): return END[END.index(p) - k]
num = lambda s: float(s.replace(",", ""))

# ---------- 1a. charge revenue: the row labelled PSC, the last two amounts and the printed growth
def deck(f, page):
    with pdfplumber.open(f) as pdf: w = pdf.pages[page - 1].dedupe_chars(tolerance=2).extract_words(x_tolerance=1.5)
    lab = [z for z in w if z["text"] == "PSC"]
    for l in lab:
        mid = (l["top"] + l["bottom"]) / 2
        row = sorted((z for z in w if abs((z["top"] + z["bottom"]) / 2 - mid) < 7 and z["x0"] > l["x0"]), key=lambda z: z["x0"])
        a = [num(z["text"]) for z in row if re.fullmatch(r"\d[\d,]*\.\d\d", z["text"])]; g = [z["text"] for z in row if z["text"].endswith(("%", "%)"))]
        if len(a) >= 4 and g:
            y = num(re.sub(r"[()%]", "", g[-1])) * (-1 if "(" in g[-1] else 1)
            return a[-1], a[-2], y
YTD, bad = {}, []
for p, r in psc.items():
    f = DATA / "pres" / r["source"].split("/")[-1]; x = deck(f, int(r["page"]))
    if x is None: bad.append((p, "row not read")); continue
    YTD[p] = x[0]
    if abs((x[0] / x[1] - 1) * 100 - x[2]) > 0.011: bad.append((p, "printed growth does not fit", x))
    if abs(x[0] - float(r["psc_ytd_m"])) > 0.005: bad.append((p, "differs from psc.csv", x[0], r["psc_ytd_m"]))
    q = back(p, 4)
    if q in YTD and abs(x[1] - YTD[q]) > 0.05: bad.append((p, "year-ago column differs from first print", x[1], YTD[q]))
R = {p: YTD[p] - (YTD[back(p, 1)] if p.month != 12 else 0) for p in YTD if p.month == 12 or back(p, 1) in YTD}
bad += [(p, "quarter differs", R[p], psc[p]["psc_m"]) for p in R if abs(R[p] - float(psc[p]["psc_m"])) > 0.011]
print("CHARGE REVENUE: papers read", len(YTD), "of", len(psc), "| quarters", len(R), "| problems:", bad or "none")

# ---------- 1b. passengers: any three numbers under "Passenger Movements" with first + second = third; the largest is the total row
def pdf_heads(f):
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace")
    m = re.search(r"Passenger Movements(.*?)(Cargo|Mail|\f|$)", t, re.S); v = sorted({int(num(x)) for x in re.findall(r"\d{1,3}(?:,\d{3})+", m[1])}, reverse=True)
    for tot in v:
        c = [(a, b) for a, b in itertools.combinations(v, 2) if a + b == tot]
        if not c: continue
        # international and domestic: which column? the one standing first on any line that holds both, else by position in the line
        pos = {}
        for line in m[1].splitlines():
            for z in re.finditer(r"\d{1,3}(?:,\d{3})+", line): pos.setdefault(int(num(z[0])), z.start())
        a, b = max(c, key=lambda z: min(z)); return (a, b) if pos[a] < pos[b] else (b, a)
F, src = {}, {}
for p, r in pax.items():
    if (DATA / "traffic" / r["source"]).exists(): F[p] = pdf_heads(DATA / "traffic" / r["source"])
I, O, prob = {}, {}, []
for p, v in F.items():
    u = (0, 0) if p.month == 12 else F.get(back(p, 1))
    if u is None: continue
    I[p], O[p] = v[0] - u[0], v[1] - u[1]
# monthly counts from the yearly workbooks (all heads and departing heads)
MON = "OCT NOV DEC JAN FEB MAR APR MAY JUN JUL AUG SEP".split(); B = {}
def book(f):
    wb = openpyxl.load_workbook(f, data_only=True, read_only=True); ws = wb[next(s for s in wb.sheetnames if s.strip().upper() == "TOTAL")]
    d = [list(r) for r in ws.iter_rows(values_only=True)]; g = lambda i, j: d[i][j] if i < len(d) and j < len(d[i]) else None; out = {}
    for i in range(len(d)):
        for j in range(len(d[i])):
            t = str(d[i][j] or "").strip().upper(); k = "I" if t.startswith("INTERNATIONAL PASS") else "O" if t.startswith("DOMESTIC PASS") else None
            if not k: continue
            yr = [(c, int(re.search(r"FY\s*(\d{4})", str(g(i + 2, c)))[1])) for c in range(j, len(d[i + 2])) if re.search(r"FY\s*\d{4}", str(g(i + 2, c)))][:2]
            for n, (c, y) in enumerate(yr):
                stop = yr[n + 1][0] if n + 1 < len(yr) else c + 9
                h = {str(g(i + 4, cc) or "").strip().upper().replace(" ", ""): cc for cc in range(c, stop)}
                for r in range(i + 5, i + 22):
                    lab = " ".join(str(g(r, x) or "") for x in range(max(0, j - 1), j + 2)).upper(); m = next((q for q, s in enumerate(MON) if s in lab), None)
                    if m is None or "-" in lab or g(r, h["TOTAL"]) is None: continue
                    for col, key in (("TOTAL", "all"), ("EMB.", "dep")): out[(k, key, y, m)] = float(g(r, h[col]) or 0)
    return out
for f in sorted((DATA / "books").glob("*.xlsx")):
    y = int(re.search(r"(?:FY|fiscal-)(20\d\d)", f.name)[1]); B[y] = book(f)
fy = lambda p: p.year + (p.month > 9); mi = lambda p: {12: (0, 1, 2), 3: (3, 4, 5), 6: (6, 7, 8), 9: (9, 10, 11)}[p.month]
def wb(p, k, key, months=(0, 1, 2)):
    y = fy(p); b = B.get(y) if (k, key, y, mi(p)[0]) in B.get(y, {}) else B.get(y + 1, {}); return sum(b[(k, key, y, mi(p)[m])] for m in months)
for p in pax:
    if p not in I and p.year < 2024:
        try: I[p], O[p] = wb(p, "I", "all"), wb(p, "O", "all")
        except KeyError: pass
# year to September 2026: monthly counts in the analyst decks, read as pairs in order from the chart
def chart(f):
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace").split("\f")
    pg = [x for x in t if "Passenger Movements FY2026" in x][-1]; v = [int(num(z)) for z in re.findall(r"(?<![\d,.])\d,\d{3},\d{3}(?![\d,])", pg) if int(num(z)) % 1000000]
    return [(a, b) for a, b in zip(v[::2], v[1::2])]
c26 = {n: chart(DATA / "am" / f) for n, f in ((6, "20260520-aot-analystmeetingpresentation6m2026.pdf"), (9, "20260817-aot-analystmeetingpresentation9m2026.pdf"), (12, "20261124-aot-analystmeetingpresentation-fy2026-en.pdf"))}
print("2026 chart: months read", {k: len(v) for k, v in c26.items()}, "| changed between decks:", [(MON[m], c26[a][m], c26[b][m]) for a, b in ((6, 9), (9, 12)) for m in range(min(len(c26[a]), len(c26[b]))) if c26[a][m] != c26[b][m]])
M26 = {}
for q, p in enumerate((D("2025-12-31"), D("2026-03-31"), D("2026-06-30"), D("2026-09-30"))):
    n = 6 if q < 2 else 9 if q == 2 else 12; M26[p] = c26[n][3 * q:3 * q + 3]; I[p] = sum(a for a, _ in M26[p]); O[p] = sum(b for _, b in M26[p])
diff = [(str(p), I.get(p), O.get(p), r["intl"], r["dom"]) for p, r in pax.items() if p >= D("2012-12-31") and (I.get(p) != int(r["intl"]) or O.get(p) != int(r["dom"]))]
print("PASSENGERS: quarters rebuilt", len(I), "| different from pax.csv:", diff or "none")
gap = [(str(p), round((I[p] / wb(p, "I", "all") - 1) * 100, 2), round((O[p] / wb(p, "O", "all") - 1) * 100, 2)) for p in F if p in I and fy(p) in B]
print("PDF counts against the later yearly workbooks: largest gap", max(gap, key=lambda g: max(abs(g[1]), abs(g[2]))), "| share of departures, international, by quarter end:",
      {m: round(st.mean(wb(p, "I", "dep") / wb(p, "I", "all") for p in F if p.month == m and fy(p) in B and not 2020 <= p.year <= 2022), 4) for m in (12, 3, 6, 9)})

# ---------- 2. forecasts
STEP = {"I": [(D("2007-02-01"), 700), (D("2024-04-01"), 730), (D("2026-06-20"), 1120)], "O": [(D("2007-02-01"), 100), (D("2024-04-01"), 130)]}
def fee(k, p):
    d, tot, n = back(p, 1) + dt.timedelta(1), 0, 0
    while d <= p: tot += [v for s, v in STEP[k] if s <= d][-1]; n += 1; d += dt.timedelta(1)
    return tot / n
def allf(p, I=I, O=O, Ip=None, Op=None):
    a, b, e, z = back(p, 1), back(p, 4), back(p, 5), back(p, 8); i, o = Ip or I[p], Op or O[p]; t = i + o; T = lambda x: I[x] + O[x]
    fi, fo = {x: fee("I", x) for x in (p, a, b, e)}, {x: fee("O", x) for x in (p, a, b, e)}
    C = lambda x, ii, oo, y=None: (ii * fi[y or x] + oo * fo[y or x]) / 2
    mc = lambda new, base: C(base, I[base], O[base], new) / C(base, I[base], O[base])       # change in charge at the base quarter's own mix
    f = {}
    f["MAIN"] = R[a] * C(p, i, o) / C(a, I[a], O[a]); f["S2 year ago, split, charge"] = R[b] * C(p, i, o) / C(b, I[b], O[b])
    f["R1 last quarter"] = R[a]; f["R2 year ago"] = R[b]; f["R3 year ago x latest growth"] = R[b] * R[a] / R[e]; f["R4 half and half"] = (R[a] + R[b]) / 2
    f["R5 year ago x heads"] = R[b] * t / T(b); f["R6 year ago x heads x charge"] = f["R5 year ago x heads"] * mc(p, b); f["R6b same, intl charge only"] = f["R5 year ago x heads"] * fi[p] / fi[b]
    f["R7 last quarter x heads"] = R[a] * t / T(a); f["R7b last quarter x heads x charge"] = f["R7 last quarter x heads"] * mc(p, a); f["R8 last quarter x last year's step"] = R[a] * R[b] / R[e]
    f["R9 same quarter, two years"] = (R[b] + R[z]) / 2 if z in R else None; f["R10 halfway R5 and R7"] = (f["R5 year ago x heads"] + f["R7 last quarter x heads"]) / 2
    # one step taken out (named L1, L2 in the frozen file, but not as rivals)
    f["L1 last quarter x intl heads"] = R[a] * i / I[a]; f["L2 split, no charge step"] = R[a] * C(a, i, o) / C(a, I[a], O[a])
    f["N1 no ratio: heads / 2 x charge"] = C(p, i, o) / 1e6
    # left out of the frozen file
    f["X1 halfway R6 and R7b (R10 with charge)"] = (f["R6 year ago x heads x charge"] + f["R7b last quarter x heads x charge"]) / 2
    f["X2 last quarter x intl heads x intl charge"] = f["L1 last quarter x intl heads"] * fi[p] / fi[a]
    f["X3 year ago x intl heads x intl charge"] = R[b] * i / I[b] * fi[p] / fi[b]
    f["X4 year ago, split, no charge step"] = R[b] * C(b, i, o) / C(b, I[b], O[b])
    f["X5 year ago x heads x latest growth per head"] = R[b] * t / T(b) * (R[a] / T(a)) / (R[e] / T(e))
    f["X6 halfway MAIN and S2"] = (f["MAIN"] + f["S2 year ago, split, charge"]) / 2
    # no traffic of the quarter used
    f["T1 last quarter x charge"] = R[a] * mc(p, a); f["T2 year ago x charge"] = R[b] * mc(p, b); f["T3 half and half x charge"] = (f["T1 last quarter x charge"] + f["T2 year ago x charge"]) / 2
    f["T4 year ago x latest growth, both cleaned of charge"] = R[b] * mc(p, b) * (R[a] / R[e]) / mc(a, e); f["T5 last quarter x last year's step, cleaned"] = R[a] * mc(p, a) * (R[b] / R[e]) / mc(b, e)
    return f
ALL = [p for p in sorted(R) if p >= D("2013-12-31") and not 2020 <= p.year <= 2023]; PS = [p for p in ALL if p != D("2019-03-31")]
FC = {p: allf(p) for p in ALL}; miss = lambda k, p, G=None: abs((G or FC)[p][k] / R[p] - 1) * 100
K = list(FC[PS[0]]); NAMED = [k for k in K if re.match(r"R\d", k)]; NOTR = ["R1 last quarter", "R2 year ago", "R3 year ago x latest growth", "R4 half and half", "R8 last quarter x last year's step", "R9 same quarter, two years"]
NOTRX = NOTR + [k for k in K if k[0] == "T"]; avg = lambda k, S, G=None: st.mean(miss(k, p, G) for p in S)
def duel(a, b, S=PS, G=None):
    x, y = avg(a, S, G), avg(b, S, G); w = sum(miss(a, p, G) < miss(b, p, G) - 1e-9 for p in S); w8 = sum(miss(a, p, G) < miss(b, p, G) - 1e-9 for p in S[-8:]); n = len(S)
    v = "too few" if n < 12 else "worth building" if w >= .7 * n and w8 >= 5 and x < y else "caution" if x <= .9 * y and w >= n / 2 else "skip"
    return x, y, w, n, w8, v
def show(a, b, S=PS, G=None): x, y, w, n, w8, v = duel(a, b, S, G); return f"{a[:34]:34} {x:5.2f}% v {b[:46]:46} {y:5.2f}%  {w}/{n}, last eight {w8}  -> {v}"
def hard(L, S=PS, G=None): return min(L, key=lambda k: avg(k, S, G))
print("\nCOUNTED", len(PS), "quarters. Average miss: all, to 2019, from 2024, last 8 | MAIN closer | bar if this were the hardest")
old, new = [p for p in PS if p.year < 2020], [p for p in PS if p.year > 2023]
for k in K:
    d = duel("MAIN", k); print(f"{k:52}" + "".join(f"{avg(k, S):8.2f}" for S in (PS, old, new, PS[-8:])) + (f"   {d[2]}/{d[3]}  {d[4]}/8  {d[5]}" if k != "MAIN" else ""))
sc = {D(r["period_end"]): r for r in csv.DictReader(open(DATA / "scores.csv", encoding="utf-8"))}
T_ = {"MAIN": "M", "S2 year ago, split, charge": "S2", "L1 last quarter x intl heads": "L1", "L2 split, no charge step": "L2", **{k: k.split()[0] for k in NAMED}}
print("largest gap between my forecasts and the tester's, million baht:", round(max(abs(FC[p][k] - float(sc[p]["f_" + t])) for p in PS for k, t in T_.items()), 4))

print("\nPOINT 4. Hardest no-traffic rival as named:", hard(NOTR), "| with the charge step also allowed:", hard(NOTRX), "| hardest named of all:", hard(NAMED))
for a in ("MAIN", "S2 year ago, split, charge", "R6 year ago x heads x charge"):
    for b in dict.fromkeys((hard(NOTR), hard(NOTRX), hard([k for k in NAMED if k != a]), "X1 halfway R6 and R7b (R10 with charge)")): print(show(a, b))
print("\nTIES: quarters where MAIN and L2 are the same number:", sum(abs(FC[p]["MAIN"] - FC[p]["L2 split, no charge step"]) < 1e-6 for p in PS))
print("\nLEAVE OUT, main against: named list | named + X1 | named + X1, X2, L1, L2")
SETS = {"named": NAMED, "+X1": NAMED + ["X1 halfway R6 and R7b (R10 with charge)"], "+shorter forms": NAMED + ["X1 halfway R6 and R7b (R10 with charge)", "X2 last quarter x intl heads x intl charge", "L1 last quarter x intl heads", "L2 split, no charge step"]}
for n, L in SETS.items():
    print(f"{n:15} hardest {hard(L)}: {duel('MAIN', hard(L))[5]} | one quarter out", dict(Counter(duel("MAIN", hard(L, S), S)[5] for S in ([q for q in PS if q != p] for p in PS))), "| one year out", {y: duel("MAIN", hard(L, S), S)[5] for y in sorted({p.year for p in PS}) for S in [[q for q in PS if q.year != y]]})
L = [k for k in SETS["+X1"]]; a = "S2 year ago, split, charge"
print("S2, same: one quarter out", dict(Counter(duel(a, hard(L, S), S)[5] for S in ([q for q in PS if q != p] for p in PS))), "| one year out", {y: duel(a, hard(L, S), S)[5] for y in sorted({p.year for p in PS}) for S in [[q for q in PS if q.year != y]]})
print("With January to March 2019:"); [print(" ", show("MAIN", b, ALL)) for b in (hard(NAMED, ALL), "X1 halfway R6 and R7b (R10 with charge)")]
S = [p for p in PS if p < D("2025-12-31")]; print("Without the four quarters on an assumed date:"); [print(" ", show(x, b, S)) for x in ("MAIN", a) for b in (hard(NAMED, S), "X1 halfway R6 and R7b (R10 with charge)")]

# ---------- 5. last month dropped: heads = first two months' yearly growth x the year-ago quarter's heads
def two(p, k):
    q = back(p, 4)
    def m2(x): return sum(M26[x][m][0 if k == "I" else 1] for m in (0, 1)) if x in M26 else wb(x, k, "all", (0, 1))
    return m2(p) / m2(q) * (I if k == "I" else O)[q]
G, no = {}, []
for p in PS:
    try: G[p] = allf(p, Ip=two(p, "I"), Op=two(p, "O"))
    except KeyError as e: no.append((str(p), str(e)))
S = [p for p in PS if p in G]; print("\nLAST MONTH DROPPED:", len(S), "quarters, not possible:", no or "none")
for x in ("MAIN", a):
    for b in (hard(NOTRX, S, G), hard(NAMED, S, G), "X1 halfway R6 and R7b (R10 with charge)"): print(" ", show(x, b, S, G))

print("\nLEADS, days: with proven dates", sorted((D(psc[p]["results_date"]) - D(pax[p]["forecast_date"])).days for p in PS if pax[p]["date_from"] != "assumed"), "| assumed", [(D(psc[p]["results_date"]) - D(pax[p]["forecast_date"])).days for p in PS if pax[p]["date_from"] == "assumed"])
print("Average signed miss by quarter end:", {k[:4]: {m: round(st.mean((FC[p][k] / R[p] - 1) * 100 for p in PS if p.month == m), 2) for m in (12, 3, 6, 9)} for k in ("MAIN", a, "X1 halfway R6 and R7b (R10 with charge)")})
random.seed(7); X = "X1 halfway R6 and R7b (R10 with charge)"
bs = lambda x, y: sorted(st.mean(miss(y, p) - miss(x, p) for p in random.choices(PS, k=len(PS))) for _ in range(4000))
for x, y in (("MAIN", X), ("MAIN", hard(NAMED)), (a, X), (a, hard(NAMED))): v = bs(x, y); print(f"drawn again 4,000 times, {y[:3]} less {x[:4]}: nine in ten between {v[200]:+.2f} and {v[3799]:+.2f} points; above zero {sum(z > 0 for z in v) / 40:.0f}%")

# ---------- company forecasts (yearly heads: deck of May 2026, labelled February 2026; newspaper of 2 February 2026 quoting the president: 130 to 135 million, 3% to 6%)
import math
print("\nCOMPANY FORECASTS, miss in percent for quarters to", "March, June, September 2026")
Q = [D("2026-03-31"), D("2026-06-30"), D("2026-09-30")]; T = {p: I[p] + O[p] for p in I}; prevfy = sum(T[p] for p in (D("2024-12-31"), D("2025-03-31"), D("2025-06-30"), D("2025-09-30")))
def ph(k, p):                                # tickets issued before a step keep the old charge; 30 days' booking ahead, as in the tester's S1
    d, tot, n = back(p, 1) + dt.timedelta(1), 0, 0
    while d <= p:
        r = [x for x in STEP[k] if x[0] <= d]; w = math.exp(-(d - r[-1][0]).days / 30) if len(r) > 1 else 0
        tot += r[-1][1] * (1 - w) + (r[-2][1] * w if len(r) > 1 else 0); n += 1; d += dt.timedelta(1)
    return tot / n
C2 = lambda p, i, o, fn: (i * fn("I", p) + o * fn("O", p)) / 2
def restof(tot, X, p):                       # yearly total less what is done, spread by last year's shares
    y = [D("2025-12-31")] + Q; done = sum(X[q] for q in y if q < p); left = [q for q in y if q >= p]; return (tot - done) * X[back(p, 4)] / sum(X[back(q, 4)] for q in left)
G5 = {}
for p in Q:
    a, b = back(p, 1), back(p, 4); mc = FC[p]["R6 year ago x heads x charge"] / FC[p]["R5 year ago x heads"]; m = lambda v: f"{(v / R[p] - 1) * 100:+6.2f}"
    days = sum(1 for i in range((p - a).days) if a + dt.timedelta(1 + i) >= D("2026-06-20")); G5[p] = FC[p]["R5 year ago x heads"] + 10000 * days / 365
    g = lambda i, o: R[a] * C2(p, i, o, fee) / C2(a, I[a], O[a], fee)
    print(p, "MAIN", m(FC[p]["MAIN"]), "| G1", m(R[b] * 125.95e6 / prevfy), "G2", m(R[b] * 125.95e6 / prevfy * mc), "G3", m(g(restof(75.08e6, I, p), restof(50.87e6, O, p))), "G5", m(G5[p]),
          "| left out, newspaper: +3% to +6% at its middle x charge", m(R[b] * 1.045 * mc), "| 132.5m less done, by last year's shares, x charge", m(R[b] * restof(132.5e6, T, p) / T[b] * mc))
y = [abs((G5.get(p, FC[p]["R7b last quarter x heads x charge"]) / R[p] - 1) * 100) for p in PS]; w = sum(miss("MAIN", p) < v for p, v in zip(PS, y)); print(f"G5 in place of R7b on its quarters: MAIN closer in {w} of {len(PS)}, {avg('MAIN', PS):.2f}% v {st.mean(y):.2f}%")

# ---------- side versions S1 and S3, and S1's idea on the year-ago quarter
s1 = {p: R[back(p, 1)] * C2(p, I[p], O[p], ph) / C2(back(p, 1), I[back(p, 1)], O[back(p, 1)], ph) for p in PS}; print(f"S1 {st.mean(abs(s1[p] / R[p] - 1) * 100 for p in PS):.2f}%")
s3 = {}
for p in PS:
    a = back(p, 1); bk = B.get(fy(p), {})
    if fy(p) not in B or fy(p) > 2025: continue
    h = lambda x, k: sum(bk[(k, "dep", fy(x), mi(x)[m])] for m in (0, 1, 2)); s3[p] = R[a] * C2(p, h(p, "I"), h(p, "O"), fee) / C2(a, h(a, "I"), h(a, "O"), fee)
print(f"S3 {st.mean(abs(s3[p] / R[p] - 1) * 100 for p in s3):.2f}% over {len(s3)}")
print("Do old tickets matter? Year-ago form, signed miss: charge by day of travel | charge by ticket date, 30 days ahead")
for p in (D("2024-06-30"), D("2024-09-30"), D("2026-06-30"), D("2026-09-30")):
    b = back(p, 4); print("  ", p, f"{(FC[p]['S2 year ago, split, charge'] / R[p] - 1) * 100:+.2f} | {(R[b] * C2(p, I[p], O[p], ph) / C2(b, I[b], O[b], ph) / R[p] - 1) * 100:+.2f}")
print("\nS2 AGAINST ITS OWN SHORTER FORMS"); [print(" ", show("S2 year ago, split, charge", k)) for k in K if k[:2] in ("X1", "X2", "X3", "X4", "R6", "MA")]
