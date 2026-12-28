"""Independent review of the Ironwood test (28 December 2026). Written from frozen_choices.json and the saved pages, not from score.py.
Tables are read again from the pages by a separate reader; only percent misses and counts are printed (the money stays local)."""
import csv, itertools, pathlib, re, statistics as st, sys, datetime as dt
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "c_enanta")); from text import body
D = H / "data"; rd = lambda n: list(csv.DictReader(open(D / n, encoding="utf-8")))
Q = [f"{y}Q{k}" for y in range(2014, 2027) for k in (1, 2, 3, 4)]; b = lambda q, k=1: Q[Q.index(q) - k]
CNT = "2016Q4 2017Q4 2018Q2 2018Q3 2018Q4 2024Q1 2024Q2 2024Q3 2024Q4 2025Q1 2025Q2 2025Q3 2025Q4 2026Q1 2026Q2 2026Q3".split()
# ---- 1. own reading of Ironwood's tables: first money value after each label
def first(T, lab, least, col=0):
    s = re.split(lab, T, maxsplit=1)[-1][:160]; v = [(-1 if m[1] else 1) * float(m[2].replace(",", "")) for m in re.finditer(r"(\()?\s*(\d[\d,]*\d|\d)(?![\d%])", s)]
    return [x for x in v if abs(x) >= least][col] / 1e3
def table(q):
    L = body(D / f"iw_{q}.html"); i = next(k for k, l in enumerate(L) if "Revenue/Expense Calculation" in l and "Full" not in L[k - 1]); T = " ".join(L[i:i + 200]).replace("|", " ")
    s = first(T, r"LINZESS U\.S\. net sales(?: as reported by AbbVie)?", 10000); inc = first(T, r"Ironwood.s (?:U\.S\. )?collaborative arrangements? revenue", 5000)
    cost = first(T, r"[Cc]ommercial costs(?:,| and) expenses(?: and other discounts)?", 10000); r = first(T, r"(?:Ironwood.s selling, general and administrative expenses|Reimbursement for Ironwood.s (?:commercial|selling, general and administrative) expenses)", 50)
    return s, cost, r, inc, inc - (s - cost) / 2 - r
IW = {r["quarter"]: r for r in rd("ironwood.csv")}; n = lambda r, c: float(r[c]) if r[c] else 0.0
S0, X, T0, C0 = ({q: n(r, c) for q, r in IW.items()} for c in ("linzess_us_sales_musd", "collab_musd", "total_revenue_musd", "earlier_period_correction_musd"))
R0, K0, bad = {}, {}, []
for q in [q for q in Q if "2015Q4" <= q <= "2026Q3"]:
    s, cost, r, inc, cor = table(q); R0[q], K0[q] = r, cost
    if abs(s - S0[q]) > .001 or abs(inc - X[q]) > .001 or abs(cor - C0[q]) > .003: bad.append((q, round(cor - C0[q], 2)))
print("1. tables read again by a second reader, 44 quarters; differ from ironwood.csv:", bad or "none")
PA = {r["quarter"]: r for r in rd("partner.csv")}; P = {q: float(r["linzess_us_sales_musd"]) for q, r in PA.items()}; CUT = {q: r["release_date"] for q, r in PA.items()}
for q, r in PA.items():                                 # partner's pages opened again
    if q < "2020Q3" or q > "2026Q3": continue
    L = body(H.parent / f"c_enanta/data/abbv_{q}.html"); row = next(" ".join(L[i:i + 9]) for i, l in enumerate(L) if re.match(r"\|? ?Linzess", l) and re.search(r"\d{3}", " ".join(L[i:i + 9])))
    v = float(re.search(r"\b(\d{3})\b", row)[1]); assert v == P[q], (q, v)
print("   AbbVie's sales read again in all 25 releases: same")
# ---- 2. main formula and the two hardest rivals, own code
c = lambda q: X[q] - C0[q]; w = lambda q: c(q) - S0[q] / 2
def main(q, s=None, keep=False): return (P[q] if s is None else s) / 2 + (X[b(q)] - S0[b(q)] / 2 if keep else w(b(q)))
G = rd("guidance.csv")
def guide(q, kind, e, low_jan=False):
    g = [r for r in G if r["year"] == q[:4] and r["given_on"] < CUT[q] and r[kind + "_low"]]
    if not g: return None
    r = g[-1]; lo, hi = float(r[kind + "_low"]), float(r[kind + "_high"])
    if low_jan and q == "2025Q4": hi = lo               # notice of 2 January 2026: "on track to achieve the low-end" of both ranges
    return {"lo": lo, "mid": (lo + hi) / 2, "hi": hi}[e]
def left(q, tab): return sum(tab[f"{q[:4]}Q{j}"] for j in range(1, int(q[-1])))
def even(q, e, fb, lj=False):
    g = guide(q, "revenue", e, lj); return fb(q) if g is None else (g - left(q, T0)) / (5 - int(q[-1])) - (T0[b(q)] - X[b(q)])
def seven(q, e, fb, lj=False):
    g = guide(q, "sales", e, lj); return fb(q) if g is None else (g - left(q, S0)) / (5 - int(q[-1])) / 2 + w(b(q))
av = lambda k: lambda q: st.mean(c(b(q, j)) for j in range(1, k + 1)); ya = lambda q: c(b(q, 4)); last = lambda q: c(b(q))
season = lambda q: S0[b(q, 4)] * S0[b(q)] / S0[b(q, 5)] / 2 + w(b(q)); half_season = lambda q: (season(q) + last(q)) / 2
pct = lambda f, hs=CNT: 100 * st.mean(abs(f(q) / X[q] - 1) for q in hs); avg = lambda f, hs=CNT: 100 * sum(abs(f(q) - X[q]) for q in hs) / sum(X[q] for q in hs)
win = lambda f, hs=CNT, m=main: sum(abs(m(q) - X[q]) < abs(f(q) - X[q]) for q in hs)
def verdict(mm, mr, a, l8, k): return "too few" if k < 12 else "worth building" if a >= .7 * k and l8 >= 5 and mm < mr else "caution" if mm <= .9 * mr and a >= k / 2 else "skip"
A1, A2 = (lambda q: even(q, "lo", last)), (lambda q: seven(q, "mid", last))
print("\n2. rebuild: ours %.2f%% own, %.2f%% average quarter; last 8 %.2f%%; the study's two hardest rivals below" % (pct(main), avg(main), pct(main, CNT[-8:])))
for t, f in (("low revenue guidance", A1), ("middle sales guidance", A2)): print(f"   {t}: own {pct(f):.2f}, average {avg(f):.2f}, last 8 {pct(f, CNT[-8:]):.2f}; wins {win(f)}/16, last 8 {win(f, CNT[-8:])}")
print("   grades:", verdict(pct(main), pct(A1), win(A1), win(A1, CNT[-8:]), 16), "|", verdict(avg(main), avg(A2), win(A2), win(A2, CNT[-8:]), 16))
print("\n   every quarter: our miss, both rivals' misses in percent; W = ours closer; gap between the two misses in percent of the quarter")
for q in CNT:
    e = [abs(f(q) - X[q]) for f in (main, A1, A2)]; print(f"   {q} {100*(main(q)/X[q]-1):+6.1f} | {100*(A1(q)/X[q]-1):+6.1f} {'W' if e[0] < e[1] else 'L'} {100*(e[1]-e[0])/X[q]:+6.2f} | {100*(A2(q)/X[q]-1):+6.1f} {'W' if e[0] < e[2] else 'L'} {100*(e[2]-e[0])/X[q]:+6.2f}")
o6 = [q for q in CNT[-8:] if q not in ("2025Q1", "2025Q3")]; print(f"   last 8 without January-March and July-September 2025: ours {pct(main, o6):.1f}, low revenue guidance {pct(A1, o6):.1f}, wins {win(A1, o6)}/6")
for t, s in (("partner's sales half a million lower", lambda q: P[q] - (.5 if q > "2020" else .05)), ("half a million higher", lambda q: P[q] + (.5 if q > "2020" else .05)), ("Ironwood's unrounded copy", lambda q: S0[q])):
    m = lambda q: main(q, s(q)); print(f"   rounding, {t}: wins {win(A1, m=m)} and {win(A2, m=m)}; miss {pct(m):.2f} / {avg(m):.2f}")
m = lambda q: main(q, keep=True); print(f"   corrections left in our base: miss {pct(m):.2f} / {avg(m):.2f}, wins {win(A1, m=m)} and {win(A2, m=m)}; and left in the rivals' fallbacks too: {win(lambda q: even(q, 'lo', lambda z: X[b(z)]), m=m)} and", win(lambda q: seven(q, 'mid', lambda z: X[b(z)]), m=m))
m = lambda q: P[q] / 2 + w(b(q)) + (C0[b(q)] if b(q) in ("2016Q3", "2017Q3") else 0); print(f"   only rebate corrections taken out, not the 'profit share adjustments' of 2016 and 2017: miss {pct(m):.2f} / {avg(m):.2f}, wins {win(A1, m=m)} and {win(A2, m=m)}")
# ---- 3. rivals nobody named
FY = {"2016": 252.5, "2017": 265, "2018": 245}; COGS = {"2016": 247.236 - 230.9, "2017": 265.238 - 250.2, "2018": 271.197 - 254.2}   # printed range of brand selling costs, and last year's other costs, both public
def costguide(sales): return lambda q: (sales(q) - (FY[q[:4]] + COGS[q[:4]] - left(q, K0)) / (5 - int(q[-1]))) / 2 + R0[b(q)]
sl = lambda q: S0[b(q)]; ss = lambda q: S0[b(q, 4)] * S0[b(q)] / S0[b(q, 5)]; sh = lambda q: (sl(q) + S0[b(q, 4)]) / 2
OLD = {"last": last, "avg3": av(3), "avg4": av(4), "avg6": av(6), "avg8": av(8), "year ago": ya, "season": season, "half season, last": half_season, "half year ago, last": lambda q: (ya(q) + last(q)) / 2, "cost range, last sales": costguide(sl), "cost range, season": costguide(ss), "cost range, half": costguide(sh)}
z = lambda q: 0.0; NEW = {}
for lj in (False, True):
    for e in ("lo", "mid", "hi"): NEW[f"revenue {e}{' (Jan low end)' if lj else ''}"] = lambda q, e=e, lj=lj: even(q, e, z, lj); NEW[f"sales {e}{' (Jan low end)' if lj else ''}"] = lambda q, e=e, lj=lj: seven(q, e, z, lj)
base = dict(NEW); same = lambda i, j: ("Jan" in i) == ("Jan" in j)     # one reading of the January 2026 notice at a time
for (i, f), (j, g) in itertools.combinations(base.items(), 2):
    if same(i, j): NEW[f"half {i}, half {j}"] = lambda q, f=f, g=g: (f(q) + g(q)) / 2
for (i, f), (j, g) in itertools.product(base.items(), {"last": last, "avg3": av(3), "avg4": av(4), "avg6": av(6), "avg8": av(8), "year ago": ya}.items()): NEW[f"half {i}, half {j}"] = lambda q, f=f, g=g: (f(q) + g(q)) / 2
NOTICE = {"2016Q4": 625.0}                              # printed by Ironwood on 8 January 2017, a month before Allergan's release; not in the study
def noticed(f, tab=NOTICE): return lambda q: (tab[q] - left(q, S0)) / 2 + w(b(q)) if q in tab else f(q)
def search(title, fix):
    al = [(f"{a} | before 2019: {o}", fix(lambda q, f=f, g=g: g(q) if q < "2020" else f(q))) for (a, f), (o, g) in itertools.product(NEW.items(), OLD.items())]
    print(f"\n   {title}: {len(al)} rivals (guidance readings and mixes, each with 12 fallbacks for 2016 to 2018)")
    for t, ms, A in (("own quarter", pct, A1), ("average quarter", avg, A2)):
        R = sorted(al, key=lambda r: ms(r[1])); print(f"   {t}; ours {ms(main):.2f}, the study's hardest {ms(A):.2f}")
        for k, f in R[:4]: print(f"     {ms(f):6.2f}  wins {win(f)}/16, last 8 {win(f, CNT[-8:])}  {verdict(ms(main), ms(f), win(f), win(f, CNT[-8:]), 16)}  {k}")
        hard = [f for _, f in al if ms(f) < ms(A)]; print(f"     smaller miss than the study's hardest: {len(hard)}; fewest wins against any of them {min(map(win, hard))}; under 8 (skip): {sum(win(f) < 8 for f in hard)}")
print("\n3. rivals nobody named"); search("a. guidance only", lambda f: f); search("b. with the notice of 8 January 2017", noticed)
m, f = main("2016Q4"), noticed(last)("2016Q4"); x = X["2016Q4"]; print(f"\n   Oct-Dec 2016: ours {100*(m/x-1):+.2f}%, the notice through the same sum {100*(f/x-1):+.2f}%, last quarter {100*(last('2016Q4')/x-1):+.2f}%")
for t, A, ms in (("low revenue guidance", A1, pct), ("middle sales guidance", A2, avg)): f = noticed(A); print(f"   {t} with that notice: {ms(f):.2f} against {ms(main):.2f}, wins {win(f)}/16, last 8 {win(f, CNT[-8:])}: {verdict(ms(main), ms(f), win(f), win(f, CNT[-8:]), 16)}")
def two(v): return noticed(A2, {**NOTICE, "2017Q4": v})
print("   notice of 8 January 2018 (could not be read). If it gave 2017 sales of, wins on the average-quarter measure:", {v: win(two(v)) for v in (690, 695, 700, 701, 702, 703, 704, 705, 710)})
for k in ("last", "cost range, last sales", "cost range, season", "cost range, half"): o = [q for q in CNT if q < "2020"]; print(f"   2016 to 2018 only, {k}: {pct(OLD[k], o):.1f}% (ours {pct(main, o):.1f}%), wins {win(OLD[k], o)}/5")
for lj in (False, True): print("   January 2026 notice read as 'low end':" if lj else "   as frozen:", [(e, round(100 * (even("2025Q4", e, z, lj) / X["2025Q4"] - 1), 1), round(100 * (seven("2025Q4", e, z, lj) / X["2025Q4"] - 1), 1)) for e in ("lo", "mid")], "ours", round(100 * (main("2025Q4") / X["2025Q4"] - 1), 1))
# ---- 4. leave one out on both measures, against the hardest of the two named and the further ones
print("\n4. each quarter left out, average-quarter measure, hardest of the study's top two:")
o = []
for x in CNT:
    hs = [q for q in CNT if q != x]; f = min((A1, A2), key=lambda f: avg(f, hs)); o.append((x, verdict(avg(main, hs), avg(f, hs), win(f, hs), win(f, hs[-8:]), 15), win(f, hs)))
print("  ", {k: [x for x, v, _ in o if v == k] for k in ("worth building", "caution", "skip")})
# ---- 5. live
q = "2026Q3"; print("\n5. live, October to December 2026: half of sales less %.1f; costs averaged over four: less %.1f; at a commercial margin of 80%%: 0.40 x sales + %.1f" % (-w(q), -st.mean(w(b(q, k)) for k in range(4)), R0[q]))
g = G[-1]; lo, hi = (float(g[k]) - left("2026Q4", S0) if (Q.append("2026Q4") or 1) else 0 for k in ("sales_low", "sales_high")); print("   sales left in guidance %.0f to %.0f; 'strongest quarter of the year' (call of 5 November) means above %.0f" % (lo, hi, S0[q]), "-> income by our sum %.0f to %.0f" % (S0[q] / 2 + w(q), hi / 2 + w(q)))
ends = [dt.date.fromisoformat(CUT[k]) for k in ("2024Q4", "2025Q4")]; print("   last two October-December cut-offs:", *ends)
