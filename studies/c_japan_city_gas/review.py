"""Independent review of the Osaka Gas lag study. Own code, written from frozen_choices.json and frozen_amendment.json;
nothing is imported from score.py. Unit: 100 million yen unless said. Run: python -B -X utf8 review.py > out_review.txt
Needs the local data folder (company PDFs, customs file and notices). Everything after section 1 is a post-score look."""
import csv, glob, io, json, random, re, statistics as st, sys, unicodedata, zipfile, datetime as dt, logging
import openpyxl, pdfplumber
logging.disable(logging.CRITICAL)
sys.stdout.reconfigure(encoding="utf-8")

# ------------------------------------------------------------------ inputs
rows = {}
for r in csv.DictReader(open("lag.csv", encoding="utf-8")):
    g = lambda c: float(r[c]) if r[c] != "" else None
    rows[int(r["fy"]) * 4 + int(r["q"]) - 1] = dict(day=r["release"], **{c: g(c) for c in
        "lag lag_prior vol vol_prior fcst fcst_h1 s_oil s_fx a_oil a_fx".split()})
# time index t = fiscal year * 4 + (quarter - 1); April-June is quarter 1
mon = lambda t: [(t // 4) * 12 + 3 + 3 * (t % 4) + i for i in range(3)]          # month number = year * 12 + (month - 1)
lab = lambda t: f"{mon(t)[0] // 12}-{mon(t)[0] % 12 + 1:02d}..{mon(t)[2] % 12 + 1:02d}"
cal = lambda t: mon(t)[2] // 12

def customs():
    T = list(csv.reader(io.StringIO(open("data/cus/d61ma.csv", "rb").read().decode("cp932"))))
    code = [c.strip().strip("'") for c in T[4]]                                    # found by commodity code, not by name
    g, c = code.index("3050103"), code.index("30301"); L, C, V = {}, {}, {}
    for r in T[7:]:
        m = re.fullmatch(r"(\d{4})/(\d\d)", r[0].strip()) if r else None
        if not m or not r[g].strip().isdigit() or int(r[g]) == 0: continue
        k = int(m[1]) * 12 + int(m[2]) - 1
        L[k] = float(r[g + 1]) * 1e3 / float(r[g]); V[k] = float(r[g + 1]); C[k] = float(r[c + 1]) * 1e3 / (float(r[c]) * 6.2898)
    return L, C, V
LNG, CRUDE, VALUE = customs()
def ecb():
    z = zipfile.ZipFile("../c_revenue_bridge/data/eurofxref-hist-2026-12-23.zip"); D = {}
    for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))):
        if r["USD"] in ("", "N/A") or r["JPY"] in ("", "N/A"): continue
        D.setdefault(int(r["Date"][:4]) * 12 + int(r["Date"][5:7]) - 1, []).append(float(r["JPY"]) / float(r["USD"]))
    return {k: st.mean(v) for k, v in D.items()}
YEN = ecb()
def bank():
    ws = openpyxl.load_workbook("../c_evergreen_marine/data/CMO-Historical-Data-Monthly.xlsx", read_only=True, data_only=True)["Monthly Prices"]
    return {int(r[0][:4]) * 12 + int(r[0][5:7]) - 1: float(r[3]) for r in ws.iter_rows(values_only=True, max_col=4)
            if isinstance(r[0], str) and re.fullmatch(r"\d{4}M\d\d", r[0]) and isinstance(r[3], (int, float))}
DUBAI = bank()

# print dates, read again from the notices themselves; also the growth of LNG import VALUE as first printed
NOTICE, FIRST = {}, {}
for f in sorted(glob.glob("data/cus/gaiyo*.pdf")):
    y, m = map(int, re.search(r"gaiyo(\d{4})_(\d\d)", f).groups())
    with pdfplumber.open(f) as p: t = unicodedata.normalize("NFKC", p.pages[0].extract_text() or "")
    e, a, b, c = re.search(r"(平成|令和)\s*(\d+|元)年\s*(\d+)月\s*(\d+)日", t).groups()
    k = y * 12 + m - 1
    NOTICE[k] = dt.date((1988 if e == "平成" else 2018) + (1 if a == "元" else int(a)), int(b), int(c))
    w = re.search(r"液化天然ガス\s*:\s*([+▲])\s*([\d.]+)%", t.split("地域別貿易動向")[0])
    if w: FIRST[k] = float(w[2]) * (1 if w[1] == "+" else -1)
wrong = [r for r in csv.DictReader(open("notices.csv", encoding="utf-8")) if str(NOTICE[int(r["year"]) * 12 + int(r["month"]) - 1]) != r["printed"]]

# ------------------------------------------------------------------ the reported quarters
Y, VOL, SEEN = {}, {}, {}
for t, r in sorted(rows.items()):
    first = t % 4 == 0; p = rows.get(t - 1)
    if first or p:
        Y[t] = r["lag"] - (0 if first else p["lag"]); VOL[t] = r["vol"] - (0 if first else p["vol"]); SEEN[t] = r["day"]
        if t - 4 not in rows:                                                      # April 2009 to March 2010: only as year-ago figures
            Y[t - 4] = r["lag_prior"] - (0 if first else p["lag_prior"]); SEEN[t - 4] = r["day"]
            VOL[t - 4] = r["vol_prior"] - (0 if first else p["vol_prior"])
past = lambda t: [j for j in Y if j < t and SEEN[j] <= str(NOTICE[mon(t)[2]])]

# ------------------------------------------------------------------ the frozen formula and the rivals
TON = 45 / 54.6
def rule(t, P, lags=(3, 4, 5)):
    bill = sum(P[m - d] for m in mon(t) for d in lags) / 3 / len(lags); now = sum(P[m] for m in mon(t)) / 3
    return (bill - now) * (VOL[t - 4] if t - 4 in VOL else VOL[t]) * TON * 1e3 / 1e8                  # yen a tonne x thousand tonnes
def wmedian(xy):
    xy = sorted((y / x, abs(x)) for x, y in xy if x); half = sum(w for _, w in xy) / 2; s = 0
    for q, w in xy:
        s += w
        if s >= half: return q
def ours(t, P=None, lags=(3, 4, 5), last=None, past_price=None):
    P = P or LNG; h = sorted(past(t))[-last if last else 0:]
    return wmedian([(rule(j, past_price or P, lags), Y[j]) for j in h]) * rule(t, P, lags)
def pricefit(t, P=None, delays=range(1, 7), past_price=None):
    P = P or LNG; Q0 = past_price or P; best = None
    g = lambda j, d, S: sum(S[m - d] - S[m] for m in mon(j)) / 3
    for d in delays:
        T = [(g(j, d, Q0), Y[j]) for j in past(t)]; b = sum(x * y for x, y in T) / sum(x * x for x, _ in T)
        e = st.mean(abs(y - b * x) for x, y in T)
        if best is None or e < best[0]: best = (e, b * g(t, d, P))
    return best[1]
left = lambda t: 4 - t % 4
def remain(t): r = rows[t - 1]; return r["fcst"] - (0 if t % 4 == 0 else r["lag"])
def update(t, oil=None, share=None):
    r = rows[t - 1]
    if r["s_oil"] is None: return None
    o = st.mean(CRUDE[m] / YEN[m] for m in mon(t)) if oil is None else oil(t)
    return (r["s_oil"] * (o - r["a_oil"]) + r["s_fx"] * (st.mean(YEN[m] for m in mon(t)) - r["a_fx"])) * (1 / left(t) if share is None else share)
plus = lambda a, b: None if a is None or b is None else a + b
def half(t):
    r = rows[t - 1]
    if t % 4 > 1 or r["fcst_h1"] is None: return None
    return r["fcst_h1"] / 2 if t % 4 == 0 else r["fcst_h1"] - r["lag"]
R = {"last quarter": lambda t: Y[t - 1], "year ago": lambda t: Y[t - 4], "zero": lambda t: 0.0,
     "average of last 4": lambda t: st.mean(Y[t - i] for i in (1, 2, 3, 4)), "last + last change": lambda t: 2 * Y[t - 1] - Y[t - 2],
     "company, spread evenly": lambda t: remain(t) / left(t), "company, all in next quarter": remain,
     "company evenly, updated": lambda t: plus(remain(t) / left(t), update(t)), "company next, updated": lambda t: plus(remain(t), update(t)),
     "PRICE CHANGE, delay and slope learned": pricefit, "company April-September": half, "company April-September, updated": lambda t: plus(half(t), update(t))}
FREE = [n for n in R if not n.startswith("PRICE")]                                 # rivals that do not use the customs LNG price

def compare(f, g, K):
    K = [t for t in K if g(t) is not None]
    if not K: return None
    a = [abs(f(t) - Y[t]) for t in K]; b = [abs(g(t) - Y[t]) for t in K]
    return dict(n=len(K), a=st.mean(a), b=st.mean(b), won=sum(x < y for x, y in zip(a, b)))
def verdict(K, f=ours, names=None, rivals=R):
    """the whole rule: pick the hardest named rival with at least 12 quarters, then the bars"""
    C = {n: compare(f, rivals[n], K) for n in (names or rivals)}
    C = {n: c for n, c in C.items() if c and c["n"] >= 12}
    if len(K) < 12: return "too few", None, None
    n = min(C, key=lambda n: C[n]["b"] / C[n]["a"]); c = C[n]; w = c["won"] / c["n"]; last = compare(f, rivals[n], K[-8:])
    if w >= .7 and last["won"] >= 5 and c["a"] < c["b"]: v = "worth building"
    elif c["a"] <= .9 * c["b"] and w >= .5: v = "caution"
    else: v = "skip"
    return v, n, c
show = lambda x: f"{x[0]:8s} hardest: {x[1]}; ours {x[2]['a']:.1f} against {x[2]['b']:.1f} ({100 * (1 - x[2]['a'] / x[2]['b']):.1f}% smaller), won {x[2]['won']} of {x[2]['n']}"

# memo, the functions are called many thousand times
def memo(f):
    D = {}
    def g(t):
        if t not in D: D[t] = f(t)
        return D[t]
    return g
R = {n: memo(f) for n, f in R.items()}; OURS = memo(lambda t: ours(t))

ALL = [t for t in sorted(rows) if t in Y and mon(t)[2] in NOTICE and len(past(t)) >= 8]
OUT = [t for t in ALL if not 2020 <= cal(t) <= 2023]
print("1. THE FROZEN SCORE, REBUILT"); print("   notice dates that differ from notices.csv:", len(wrong), "of", len(NOTICE))
for name, K in (("outside 2020-23", OUT), ("last 8", OUT[-8:]), ("2020-23", [t for t in ALL if t not in OUT]), ("all", ALL)):
    print(f"   {name}: {len(K)} quarters, ours {st.mean(abs(OURS(t) - Y[t]) for t in K):.1f}")
    for n in R:
        c = compare(OURS, R[n], K)
        if c and name != "all": print(f"      {n:40s} {c['b']:6.1f}   ours {c['a']:5.1f}   won {c['won']} of {c['n']}")
old = {}
for l in open("out_first.txt", encoding="utf-8"):
    m = re.match(r"(\d{4}-\d\d\.\.\d\d) (\S+) +(\d+) +(\S+) +(\S+) \|(.*)", l)
    if m: old[m[1]] = (float(m[4]), float(m[5]), [None if x == "-" else float(x) for x in m[6].split("(")[0].split()])
d1 = max(abs(OURS(t) - old[lab(t)][1]) for t in ALL); d0 = max(abs(Y[t] - old[lab(t)][0]) for t in ALL)
d2 = max(abs((R[n](t) or 0) - (x or 0)) for t in ALL for n, x in zip(R, old[lab(t)][2]))
print(f"   against out_first.txt, {len(old)} quarters: largest gap in reported {d0:.2f}, in our forecast {d1:.2f}, in any rival {d2:.2f} (rivals were printed whole)")
print("   VERDICT", show(verdict(OUT, OURS)))
print("   without the customs LNG price among the rivals:", show(verdict(OUT, OURS, FREE)))

print("\n2. THE FROZEN DATE RULE: forecast on the day AFTER the notice; results on or before that day are not counted")
late = [t for t in ALL if dt.date.fromisoformat(rows[t]["day"]) <= NOTICE[mon(t)[2]] + dt.timedelta(1)]
print("   quarters that break it and were still counted:", [(lab(t), str(NOTICE[mon(t)[2]]), rows[t]["day"]) for t in late])
K0 = [t for t in OUT if t not in late]
print("   without them,", len(K0), "quarters:", show(verdict(K0, OURS))); print("      and without the customs LNG price:", show(verdict(K0, OURS, FREE)))
gap = sorted((dt.date.fromisoformat(rows[t]["day"]) - NOTICE[mon(t)[2]]).days - 1 for t in K0); print("   real lead, forecast day to results:", gap[0], "to", gap[-1], "days, middle", st.median(gap))
print("   last 8 against the price change and the updated company forecast:", {n: compare(OURS, R[n], K0[-8:]) and (compare(OURS, R[n], K0[-8:])['won'], 8) for n in ("PRICE CHANGE, delay and slope learned", "company next, updated")})

print("\n3. FRAGILITY: whole verdict rule each time, hardest rival chosen again")
for title, names in (("all named rivals", None), ("rivals without the customs LNG price", FREE)):
    for base, tag in ((OUT, "46 quarters"), (K0, "45 quarters")):
        V = [(verdict([j for j in base if j != t], OURS, names), lab(t)) for t in base]; A = [(100 * (1 - v[2]["a"] / v[2]["b"]), n) for v, n in V]
        print(f"   {title}, {tag}, one quarter out: words", {w: sum(v[0] == w for v, _ in V) for w in ("worth building", "caution", "skip")}, "| hardest", sorted({v[1] for v, _ in V}), f"| advantage {min(A)[0]:.1f}% (without {min(A)[1]}) to {max(A)[0]:.1f}% (without {max(A)[1]})",
              "| turns:", [n for v, n in V if v[0] != verdict(base, OURS, names)[0]])
    for y in sorted({t // 4 for t in OUT}):
        print(f"      without fiscal year {y}:", show(verdict([t for t in OUT if t // 4 != y], OURS, names)))
pairs = [(verdict([j for j in OUT if j not in (a, b)], OURS)[0], lab(a), lab(b)) for i, a in enumerate(OUT) for b in OUT[i + 1:]]
print("   any two quarters out, all named rivals:", {w: sum(p[0] == w for p in pairs) for w in ("worth building", "caution", "skip")}, "of", len(pairs))

print("\n4. HARDER RIVALS NOBODY NAMED (post-score; can only make the test harder)")
dubai = lambda s: (lambda t: st.mean(DUBAI[m - s] for m in mon(t)))
def share_learned(t):                                  # how much of the company's remainder fell in the next quarter, learned per quarters left
    H = [(remain(j), Y[j]) for j in past(t) if j - 1 in rows and left(j) == left(t)]
    return wmedian(H) * remain(t) if len(H) >= 3 and left(t) > 1 else remain(t)
def scaled(t):                                         # price change x last year's volume, slope = middle ratio, delay learned
    best = None
    for d in range(1, 7):
        H = [(rule(j, LNG, (d,)), Y[j]) for j in past(t)]; b = wmedian(H); e = st.mean(abs(y - b * x) for x, y in H)
        if best is None or e < best[0]: best = (e, b * rule(t, LNG, (d,)))
    return best[1]
X = {"average of last 8": lambda t: st.mean(Y[t - i] for i in range(1, 9)), "average of same quarter, last 2 years": lambda t: (Y[t - 4] + Y[t - 8]) / 2 if t - 8 in Y else None,
     "company: learned share of the remainder": share_learned, "the same, updated": lambda t: plus(share_learned(t), update(t)),
     "company next, whole oil and yen effect": lambda t: plus(remain(t), update(t, share=1)),
     "company next, half the oil and yen effect": lambda t: plus(remain(t), update(t, share=1 if left(t) == 1 else .5)),
     "company next, updated with World Bank Dubai oil": lambda t: plus(remain(t), update(t, dubai(0))), "the same, Dubai a month earlier": lambda t: plus(remain(t), update(t, dubai(1))),
     "company next in Jan-Mar, price change else": lambda t: remain(t) + update(t) if left(t) == 1 else R["PRICE CHANGE, delay and slope learned"](t),
     "price change x volume, delay and middle slope learned": scaled, "average of price change and company updated": lambda t: (R["PRICE CHANGE, delay and slope learned"](t) + R["company next, updated"](t)) / 2}
for n, f in X.items():
    f = X[n] = memo(f); c = compare(OURS, f, OUT); e = compare(OURS, f, K0); print(f"   {n:55s} {c['b']:6.1f}   ours {c['a']:5.1f}   won {c['won']} of {c['n']}   ({100 * (1 - c['a'] / c['b']):5.1f}%)   | 45 quarters: {e['b']:.1f}, won {e['won']}")
NOLNG = {**{n: R[n] for n in FREE}, **{n: X[n] for n in X if "price change" not in n}}
print("   verdict with these added:", show(verdict(OUT, OURS, None, {**R, **X}))); print("   the same without any use of the customs LNG price:", show(verdict(OUT, OURS, None, NOLNG)))

print("\n5. CUSTOMS REVISIONS")
REV = {k: ((VALUE[k] / VALUE[k - 12]) / (1 + g / 100) - 1) * 100 for k, g in FIRST.items()}
A = sorted(abs(v) for v in REV.values()); nm = lambda k: f"{k // 12}-{k % 12 + 1:02d}"
print(f"   growth of LNG import value on the year, first print against today's file: {len(A)} of {len(NOTICE)} quarter-end months give it; middle change {st.median(A):.2f}%, nine in ten under {A[int(.9 * len(A))]:.2f}%, largest", [(nm(k), round(v, 2)) for k, v in sorted(REV.items(), key=lambda x: -abs(x[1]))[:6]])
print("   (value, not price: tonnes are not in the notice. The print rounds to 0.1 point.)")
ONE = {2026 * 12 + 8: (4779, 590561), 2025 * 12 + 2: (5151, 468500), 2026 * 12 + 9: (4273, 531308)}      # thousand tonnes, million yen: files 2026094.xml, 2025034.xml (first prints), 2026105.xml (second print, 27 Nov)
for k, (q, v) in ONE.items(): print(f"   {nm(k)} as printed then: {v / q:.3f} thousand yen a tonne; today {LNG[k] / 1e3:.3f}; change {100 * (LNG[k] / 1e3 / (v / q) - 1):+.2f}%")
THEN = {k: 1 / (1 + v / 100) for k, v in REV.items()}
def early(t): m = mon(t)[2]; return {**LNG, m: LNG[m] * THEN.get(m, 1)}
fo = memo(lambda t: ours(t, early(t), past_price=LNG)); pf = memo(lambda t: pricefit(t, early(t), past_price=LNG))
print("   score with the last month set back to its first-printed value (tonnes unchanged):", show(verdict(OUT, fo, None, {**R, "PRICE CHANGE, delay and slope learned": pf})))
random.seed(26); pool = [1 / (1 + v / 100) for v in REV.values()]
SL = {t: OURS(t) / rule(t, LNG) for t in OUT}
def fitted(t):                                         # delay and slope are learned from past quarters, so they stay; only this quarter's prices move
    best = None
    for d in range(1, 7):
        T = [(sum(LNG[m - d] - LNG[m] for m in mon(j)) / 3, Y[j]) for j in past(t)]; b = sum(x * y for x, y in T) / sum(x * x for x, _ in T); e = st.mean(abs(y - b * x) for x, y in T)
        if best is None or e < best[0]: best = (e, d, b)
    return best[1:]
FT = {t: fitted(t) for t in OUT}
def trial(draw):
    a = b = 0; w = 0
    for t in OUT:
        P = dict(LNG)
        for m in mon(t): P[m] *= draw()
        x = abs(SL[t] * rule(t, P) - Y[t]); d, s = FT[t]; y = abs(s * sum(P[m - d] - P[m] for m in mon(t)) / 3 - Y[t]); a += x; b += y; w += x < y
    return 1 - a / b, w, a / len(OUT)
for title, draw in (("each of the quarter's three months off by a revision drawn from those seen", lambda: random.choice(pool)), ("the same, revisions three times as large", lambda: random.choice(pool) ** 3), ("1 percent at random", lambda: random.gauss(1, .01))):
    S = [trial(draw) for _ in range(2000)]
    print(f"   {title}: ours {min(s[2] for s in S):.1f} to {max(s[2] for s in S):.1f}; advantage {100 * min(s[0] for s in S):.1f}% to {100 * max(s[0] for s in S):.1f}%; 10% and half won in {sum(s[0] >= .1 and s[1] >= 23 for s in S)} of 2000")

print("\n6. NEIGHBOURS OF THE CHOICES (post-score; cannot improve the verdict)")
for n, f in (("ratios from the last 8 quarters only", lambda t: ours(t, last=8)), ("last 12", lambda t: ours(t, last=12)), ("last 20", lambda t: ours(t, last=20)), ("bills 2 to 4 months back", lambda t: ours(t, lags=(2, 3, 4))),
             ("bills 4 to 6 months back", lambda t: ours(t, lags=(4, 5, 6))), ("bills 3 and 4 months back", lambda t: ours(t, lags=(3, 4))), ("bills 4 months back", lambda t: ours(t, lags=(4,)))):
    print(f"   {n:40s}", show(verdict(OUT, memo(f))))

print("\n7. WHOLE ORDINARY PROFIT, side claim of results.md (year to date and the company's yearly forecast, from the figure tables)")
# typed by the reviewer from the company's figure tables; kept local (data/). FC: forecast in force after that quarter's results, the fourth is for the next year
OP, FC = ({int(y): v for y, v in json.load(open("data/review_profit.json"))[k].items()} for k in ("OP", "FC"))
op = {y * 4 + i: v - (V[i - 1] if i else 0) for y, V in OP.items() for i, v in enumerate(V)}
def togo(t): y, i = divmod(t, 4); return FC[y - 1][3] if i == 0 else FC[y][i - 1] - OP[y][i - 1]
def season(t):                                         # the remainder split as last year's profit was split
    y, i = divmod(t, 4); return togo(t) * op[t - 4] / sum(op[(y - 1) * 4 + j] for j in range(i, 4))
Z = {"same as a year ago": lambda t: op[t - 4], "year ago + our change in the lag": lambda t: op[t - 4] + OURS(t) - Y[t - 4],
     "company's yearly forecast less booked, spread evenly": lambda t: togo(t) / left(t), "the same, split like last year": season,
     "split like last year, oil and yen updated": lambda t: season(t) + update(t)}
W = [t for t in OUT if t in op and t - 4 in op and OP.get(t // 4 - 1)]
W33 = [t for t in W if t // 4 not in (2013, 2023)]
for tag, K in (("the 33 quarters of checks.py", W33), ("all quarters with figures", W)):
    base = Z["year ago + our change in the lag"]
    print(f"   {tag}: {len(K)}"); [print(f"      {n:52s} {st.mean(abs(f(t) - op[t]) for t in K):7.2f}", "" if f is base else f"ours better in {sum(abs(base(t) - op[t]) < abs(f(t) - op[t]) for t in K)}") for n, f in Z.items()]
print("   January to March 2014 was typed as 993 for the year in checks.py; the company's table says ordinary profit 106,044 million (993 is operating profit)")

print("\n8. NEXT FORECAST, October to December 2026 (December taken as equal to November), and small checks")
t = 2026 * 4 + 2; P = dict(LNG); P[mon(t)[2]] = P[mon(t)[1]]; H = sorted(j for j in Y if j < t)
b = wmedian([(rule(j, LNG), Y[j]) for j in H]); print(f"   slope {b:.3f}, year-ago volume {VOL[t - 4]:.0f}: {b * rule(t, P):.0f}")
o = st.mean(CRUDE[m] / YEN[m] for m in mon(t)[:2]); y = st.mean(YEN[m] for m in mon(t)[:2]); r = rows[t - 1]
print(f"   company outlook left for the half-year {remain(t):.0f}; next quarter with oil and yen updated {remain(t) + (r['s_oil'] * (o - r['a_oil']) + r['s_fx'] * (y - r['a_fx'])) / 2:.0f}")
D = [(lab(k), rows[k - 4]["lag"], rows[k]["lag_prior"]) for k in rows if k - 4 in rows]
print("   year-ago lag figures compared:", len(D), "; more than 1 (0.1 billion yen) apart:", [d for d in D if abs(d[1] - d[2]) > 1])
q = [(NOTICE[mon(k)[2]] - dt.date(mon(k)[2] // 12 + (mon(k)[2] % 12 == 11), (mon(k)[2] + 1) % 12 + 1, 1)).days + 1 for k in OUT]
print("   notice, days after quarter end:", min(q), "to", max(q))
