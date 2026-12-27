"""Independent rebuild of the Eternit export revenue test. Does not import score.py.
Reads: the saved releases (../c_eternit/data/rel), the raw customs answers (../c_eternit/data/2524_YYYY.json), the central bank's monthly rate, tonnes.csv.
revenue.csv and customs_reais.csv are opened only to compare them with what is read here. Run: python -X utf8 review.py > out_review.txt"""
import collections, csv, datetime as dt, glob, json, math, random, re, statistics as st, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
REL = "../c_eternit/data/rel/"; row = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
Q = [f"{y}Q{k}" for y in range(2011, 2027) for k in (1, 2, 3, 4)]; ix = {q: i for i, q in enumerate(Q)}; B = lambda q, n: Q[ix[q] - n]

print("## 1. Export revenue read again")
# 2015 to 2018: the export bars of the chart 'Receita Liquida Consolidada', as they stand in each quarter's own release, with the running total printed beside them
BARS = {"2014Q4": "28.2 41.1 39.7 38.0 41.8 38.2 41.7 53.1", "2015Q1": "50.6", "2015Q2": "52.2", "2015Q3": "48.7", "2015Q4": "43.6", "2016Q1": "39.6", "2016Q2": "35.2", "2016Q3": "31.4", "2016Q4": "28.0",
        "2017Q1": "27.8", "2017Q2": "39.6", "2017Q3": "33.3", "2017Q4": "38.7", "2018Q1": "36.4", "2018Q2": "30.1", "2018Q3": "35.4", "2018Q4": "43.7"}
def text(q): return subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", REL + q + ".pdf", "-"], capture_output=True).stdout.decode("utf8", "replace")
TX = {q: text(q) for q in Q if glob.glob(REL + q + ".pdf")}
R = dict(zip([f"{y}Q{k}" for y in (2013, 2014) for k in (1, 2, 3, 4)], map(float, BARS["2014Q4"].split())))
hit = lambda v, t: bool(re.search(r"(?<![\d.,])" + re.escape(v) + r"(?![\d]|[.,]\d)", t)); miss1 = []
for q, v in BARS.items():
    if q == "2014Q4": continue
    R[q] = float(v)
    if not hit(v.replace(".", ","), TX[q]): miss1.append(q)
print("  2015 to 2018: 16 figures; not found as text in their own release:", miss1 or "none")
# since April 2021: the line 'Receita liquida' of the chrysotile table. First number = this quarter; the year-ago and last-quarter numbers on the same line must be the ones read in those releases
SEG = {}; how = {}
OWN = "2021Q2 76.780 2021Q3 57.656 2021Q4 71.316 2022Q1 66.973 2022Q2 102.574 2022Q3 104.882 2022Q4 98.731 2023Q1 91.153 2023Q2 82.253 2023Q3 96.985 2023Q4 93.855 2024Q1 78.025 2024Q2 90.370 2024Q3 119.458 2024Q4 96.907 2025Q1 69.774 2025Q2 108.968 2025Q3 111.276 2025Q4 82.954 2026Q1 49.416 2026Q2 76.036 2026Q3 95.548".split()
for q, v in zip(OWN[::2], OWN[1::2]):
    SEG[q] = v; L = TX[q].splitlines(); w = [i for i, l in enumerate(L) if hit(v, l)]
    near = " ".join(" ".join(L[max(0, i - 3):i + 4]) for i in w); beside = [z for z in (B(q, 4), B(q, 1)) if z in SEG and any(hit(s, near) for s in {SEG[z], "111.275" if z == "2025Q3" else SEG[z], "69.775" if z == "2025Q1" else SEG[z]})]
    how[q] = (len(w), beside); R[q] = float(v)
print("  April 2021 to September 2026: 22 figures; lines holding the figure in its own release, and which earlier quarters stand beside it:")
for q in how: print("   ", q, SEG[q], how[q][0], how[q][1])
R.update({"2019Q1": 21.6, "2019Q4": 4.7, "2020Q1": 11.0, "2020Q2": 29.7, "2020Q3": 40.2, "2020Q4": 52.8, "2021Q1": 63.0})   # not counted; the last three read from page pictures by the tester
mine = {r["quarter"]: float(r["rm"]) for r in row("revenue.csv") if r["rm"]}
print("  revenue.csv: rows", len(mine), "| different from mine:", [q for q in mine if abs(mine[q] - R.get(q, -1)) > 1e-9])
print("  Audited accounts, segment note: exports of the group and of the chrysotile segment are the same line in every year read.")
for y, a in ((2014, 174.750), (2015, 195.079), (2017, 139.431), (2018, 145.600), (2020, 133.698), (2024, 384.760), (2025, 372.971)):
    s = sum(R[f"{y}Q{k}"] for k in (1, 2, 3, 4)); print(f"    {y}: accounts {a:.3f}, four quarters {s:.3f}, gap {s - a:+.3f}")
print("  nine months of 2026: accounts 220.999, three quarters", round(R["2026Q1"] + R["2026Q2"] + R["2026Q3"], 3))

print("\n## 2. Customs dollars by month from the raw answers, and the rate")
K, U, other = {}, {}, []
for f in sorted(glob.glob("../c_eternit/data/2524_*.json")):
    for x in json.load(open(f, encoding="utf-8"))["data"]["list"]:
        m = f"{x['year']}-{int(x['monthNumber']):02d}"; assert x["headingCode"] == "2524"
        if x["noMunMinsgUf"].startswith("Mina"): assert m not in U; U[m] = int(x["metricFOB"]); K[m] = int(x["metricKG"])
        else: other.append((m, x["noMunMinsgUf"], x["metricKG"], x["metricFOB"]))
FXM = {r["data"][6:] + "-" + r["data"][3:5]: float(r["valor"]) for r in json.load(open("../f_brazil_exporters/data/bcb_usd_monthly_3698.json", encoding="utf-8"))}
C = row("customs_reais.csv"); d = [r["month"] for r in C if r["month"] >= "2014" and (int(r["fob_usd"] or 0) != U.get(r["month"], 0) or int(r["kg"] or 0) != K.get(r["month"], 0))]; e = [r["month"] for r in C if abs(float(r["rate"]) - FXM[r["month"]]) > 1e-9]
print("  months in the raw file:", len(U), "| customs_reais.csv different in dollars or kilos:", d or "none", "| rate different:", e or "none", "| other towns:", other)
print("  months without a row:", [r["month"] for r in C if r["month"] >= "2014" and r["month"] not in U])
P = {m: U[m] / K[m] * 1000 for m in U}; print("  dollars per tonne, lowest and highest month:", min((round(v), m) for m, v in P.items()), max((round(v), m) for m, v in P.items()))

mon = lambda q: [f"{q[:4]}-{3 * int(q[5]) - 2 + i:02d}" for i in (0, 1, 2)]
rate = lambda q: st.mean(FXM[m] for m in mon(q)); T = {r["quarter"]: float(r["tonnes_k"]) for r in row("tonnes.csv") if r["tonnes_k"]}
def brl(q, u=None): u = U if u is None else u; assert q >= "2014"; return sum(u.get(m, 0) * FXM[m] for m in mon(q)) / 1e6
usd = lambda q: brl(q) and sum(U.get(m, 0) for m in mon(q)) / 1e6
kt = lambda q: sum(K.get(m, 0) for m in mon(q)) / 1e6 if q >= "2014" else 1 / 0
def ours(q, u=None): b = [B(q, i) for i in (1, 2, 3, 4)]; return brl(q, u) * sum(R[z] for z in b) / sum(brl(z, u) for z in b)
CNT = [q for q in Q if ("2015" <= q < "2019" or q > "2024") and q in R]
# forecasts from past revenue: g(i) = figure i quarters back
SIMPLE = {"R01 last quarter": lambda g: g(1), "R02 year ago": lambda g: g(4), "R03 half and half": lambda g: (g(1) + g(4)) / 2, "R04 year ago x growth": lambda g: g(4) * g(1) / g(5),
 "R05 average 3": lambda g: st.mean(map(g, range(1, 4))), "R06 average 4": lambda g: st.mean(map(g, range(1, 5))), "R07 average 6": None, "R08 same quarter, 2 years": lambda g: (g(4) + g(8)) / 2,
 "R09 last x season of 2 years": lambda g: g(1) * (g(4) + g(8)) / (g(5) + g(9)), "R10 mean of R01 and R04": lambda g: (g(1) + g(4) * g(1) / g(5)) / 2}
def avail6(q, g): v = [g(i) for i in range(1, 7) if B(q, i) in R]; assert len(v) >= 4; return st.mean(v)
NEW = {"N1 year ago x growth of last 2": lambda g: g(4) * (g(1) + g(2)) / (g(5) + g(6)), "N2 year ago x growth of last 4": lambda g: g(4) * sum(map(g, range(1, 5))) / sum(map(g, range(5, 9))), "N3 average of last 2": lambda g: (g(1) + g(2)) / 2,
 "N4 halfway year ago and R04": lambda g: (g(4) + g(4) * g(1) / g(5)) / 2, "N5 middle of three": lambda g: st.median((g(1), g(4), g(4) * g(1) / g(5))), "N6 average of three": lambda g: st.mean((g(1), g(4), g(4) * g(1) / g(5))),
 "N7 average 4 x share of quarter": lambda g: st.mean(map(g, range(1, 5))) * (g(8) + g(12)) / 2 / st.mean(map(g, range(5, 13))), "N8 year ago x half growth": lambda g: g(4) * math.sqrt(g(1) / g(5)), "N9 weights 4 3 2 1": lambda g: (4 * g(1) + 3 * g(2) + 2 * g(3) + g(4)) / 10}
def tryit(f):
    try: return f()
    except (KeyError, ZeroDivisionError, AssertionError): return None
def forecasts(q):
    p = lambda i: R[B(q, i)]; dol = lambda i: R[B(q, i)] / rate(B(q, i)) * rate(q); t = lambda i: T[B(q, i)]; pr = lambda i: dol(i) / t(i); F = {}
    for tag, g in (("", p), (" $", dol)):
        for n, f in SIMPLE.items(): F[n + tag] = tryit((lambda: avail6(q, g)) if f is None else (lambda: f(g)))
        for n, f in NEW.items(): F[n + tag] = tryit(lambda: f(g))
    ton = {"year ago": lambda: t(4), "average 4": lambda: st.mean(map(t, range(1, 5))), "half and half": lambda: (t(1) + t(4)) / 2, "year ago x growth": lambda: t(4) * t(1) / t(5)}
    for (n, f), c in zip(ton.items(), ("R11", "R12", "R13", "N11")): F[f"{c} tonnes {n} x last price $"] = tryit(lambda: f() * pr(1))
    for n, f in ton.items(): F[f"N12 tonnes {n} x 4q price $"] = tryit(lambda: f() * sum(map(dol, range(1, 5))) / sum(map(t, range(1, 5))))
    for n in SIMPLE: a, b = F[n], F[n + " $"]; F["N10 half rate, " + n] = None if a is None else (a + b) / 2
    pl, do = [F[n] for n in SIMPLE], [F[n + " $"] for n in SIMPLE]; to = [F[n] for n in F if n[:3] in ("R11", "R12", "R13")]
    for n, l in (("N16 average of ten plain", pl), ("N16 average of ten $", do), ("N16 average of all 23", pl + do + to)): v = [x for x in l if x is not None]; F[n] = st.mean(v) if len(v) >= len(l) - 2 else None
    if q[:4] == "2025":
        k = int(q[5]); done = sum(T[f"2025Q{i}"] for i in range(1, k)); left = sum(T[f"2024Q{i}"] for i in range(k, 5))
        F["R14 180 less done, even x price $"] = (180 - done) / (5 - k) * pr(1); F["N13 year ago +7.9% x price $"] = t(4) * 180 / 166.89 * pr(1); F["N14 180 less done like 2024 x price $"] = (180 - done) * t(4) / left * pr(1)
    if q >= "2025": F["R14 45 a quarter x price $"] = 45 * pr(1); F["N15 45 a quarter x 4q price $"] = 45 * sum(map(dol, range(1, 5))) / sum(map(t, range(1, 5)))
    F["S1 year ago x customs reais"] = tryit(lambda: p(4) * brl(q) / brl(B(q, 4))); F["S2 last quarter x customs reais"] = tryit(lambda: p(1) * brl(q) / brl(B(q, 1)))
    F["B1 customs reais alone"] = brl(q); F["B2 without the rate"] = usd(q) * sum(map(p, range(1, 5))) / sum(usd(B(q, i)) for i in range(1, 5))
    F["B4 kilos with the rate"] = kt(q) * sum(R[B(q, i)] / rate(B(q, i)) for i in range(1, 5)) / sum(kt(B(q, i)) for i in range(1, 5)) * rate(q)
    F["B5 old rule: last quarter x kilos"] = tryit(lambda: p(1) * kt(q) / kt(B(q, 1))); F["B6 old rule: year ago x kilos"] = tryit(lambda: p(4) * kt(q) / kt(B(q, 4))); F["B8 year ago x kilos x rate"] = tryit(lambda: dol(4) * kt(q) / kt(B(q, 4)))
    return F
A = {q: forecasts(q) for q in CNT}; O = {q: ours(q) for q in CNT}; er = lambda f, q: abs(f / R[q] - 1) * 100
def bar(S, k, o=None, ff=None):
    o = o or O; S = [q for q in S if A[q].get(k) is not None]; x = [er(o[q], q) for q in S]; y = [er(A[q][k], q) for q in S]; w = [a < b for a, b in zip(x, y)]; return len(S), sum(w), sum(w[-8:]), st.mean(x), st.mean(y)
def word(n, w, l, a, b): return "too few" if n < 12 else "worth building" if w * 10 >= 7 * n and l >= 5 and a < b else "caution" if a <= .9 * b and 2 * w >= n else "skip"
def show(n, r): print(f"  {n:46s} {r[1]:2d} of {r[0]:2d} | last 8: {r[2]} | {r[3]:5.2f}% against {r[4]:5.2f}% | {word(*r)}")
FROZEN = [k for k in A[CNT[0]] if k[0] == "R"]; full = lambda k, S=CNT: all(A[q].get(k) is not None for q in S)
hard = lambda S, L: min((k for k in L if full(k, S)), key=lambda k: bar(S, k)[4])
print("\n## 3. The main score, rebuilt"); H = hard(CNT, FROZEN); print("  hardest frozen forecast without the customs file:", H); show("ours against it", bar(CNT, H))
for k in sorted((k for k in FROZEN if full(k)), key=lambda k: bar(CNT, k)[4])[:6]: show(k, bar(CNT, k))
show("R09 last x season of 2 years", bar(CNT, "R09 last x season of 2 years"))
print("  quarter: reported, ours, miss, hardest, its miss, won"); [print(f"   {q} {R[q]:7.1f} {O[q]:7.1f} {(O[q] / R[q] - 1) * 100:+6.1f}% {A[q][H]:7.1f} {(A[q][H] / R[q] - 1) * 100:+6.1f}% {'won' if er(O[q], q) < er(A[q][H], q) else 'lost'}") for q in CNT]
W = [q for q in CNT if er(O[q], q) < er(A[q][H], q)]; print("  narrowest wins (points):", sorted((round(er(A[q][H], q) - er(O[q], q), 1), q) for q in W)[:5]); print("  one win flipped inside the last eight:", word(27, len(W) - 1, bar(CNT, H)[2] - 1, *bar(CNT, H)[3:]), "| one flipped before them:", word(27, len(W) - 1, bar(CNT, H)[2], *bar(CNT, H)[3:]))

print("\n## 4. Forecasts added by the review (listed in review_candidates.md first)")
ADD = [k for k in dict.fromkeys(k for q in CNT for k in A[q]) if k[0] == "N"]
for k in ADD: show(k, bar(CNT, k))
g = [k for k in ADD if full(k)]; h2 = hard(CNT, g); print("  hardest added one:", h2); show("ours against it", bar(CNT, h2)); allr = [k for k in FROZEN + ADD if full(k)]
print("  words over all", len(allr), "forecasts that have every quarter:", dict(collections.Counter(word(*bar(CNT, k)) for k in allr)), "| fewest wins:", min((bar(CNT, k)[1], k) for k in allr))
print("  those harder than the frozen hardest:"); [show(k, bar(CNT, k)) for k in sorted(g, key=lambda k: bar(CNT, k)[4]) if bar(CNT, k)[4] < bar(CNT, H)[4]]
print("  company plan, short:", [(k, tuple(round(v, 1) for v in bar(CNT, k))) for k in ("R14 180 less done, even x price $", "R14 45 a quarter x price $")])

print("\n## 5. Grade B: ours against forms that use the customs file")
for k in (k for k in A[CNT[0]] if k[0] in "SB"): show(k, bar(CNT, k))
print("  the kilos forms against the hardest forecast without customs, and ours beside them")
for k in ("B4 kilos with the rate", "B5 old rule: last quarter x kilos", "B6 old rule: year ago x kilos", "B8 year ago x kilos x rate", "S1 year ago x customs reais"): show(k, bar(CNT, H, {q: A[q][k] for q in CNT}))
for n, S in (("2015 to 2018", CNT[:16]), ("since 2024", CNT[16:])):
    print("  " + n + ":", "ours", round(st.mean(er(O[q], q) for q in S), 1), "| dollars alone by the old rules", round(st.mean(er(A[q]["S2 last quarter x customs reais"], q) for q in S), 1), round(st.mean(er(A[q]["S1 year ago x customs reais"], q) for q in S), 1), "| kilos", *[round(st.mean(er(A[q][k], q) for q in S), 1) for k in ("B5 old rule: last quarter x kilos", "B6 old rule: year ago x kilos", "B4 kilos with the rate")])

print("\n## 6. Cutting the record")
def cut(n, S): k = hard(S, FROZEN); show(f"{n} [{k}]", bar(S, k)); (show(f"{n} [{H}]", bar(S, H)) if k != H else None)
TOUCH = ("2025Q3", "2026Q3"); gain = sorted(CNT, key=lambda q: er(O[q], q) - er(A[q][H], q)); best = sorted(CNT, key=lambda q: er(O[q], q))
cut("2015 to 2018", CNT[:16]); cut("since 2024", CNT[16:]); cut("last eight", CNT[-8:]); cut("without the two seen quarters", [q for q in CNT if q not in TOUCH]); cut("without those and all that use them", [q for q in CNT if q < "2025Q3"])
cut(f"without the two biggest gains {gain[:2]}", [q for q in CNT if q not in gain[:2]]); cut(f"without our two smallest misses {best[:2]}", [q for q in CNT if q not in best[:2]]); cut("without the worst quarter 2018Q3", [q for q in CNT if q != "2018Q3"])
L = {q: [x for x in CNT if x != q] for q in CNT}; print("  one quarter left out:", dict(collections.Counter(word(*bar(S, hard(S, FROZEN))) for S in L.values())), "| always against the same rival:", dict(collections.Counter(word(*bar(S, H)) for S in L.values())), "| the hardest is then:", dict(collections.Counter(hard(S, FROZEN) for S in L.values())))
z = [er(A[q][H], q) - er(O[q], q) for q in CNT]; print(f"  mean gain {st.mean(z):.1f} points, standard error {st.stdev(z) / 27 ** .5:.1f}; since 2024 {st.mean(z[16:]):.1f}, standard error {st.stdev(z[16:]) / 11 ** .5:.1f}")

print("\n## 7. Timing"); D = {r["quarter"]: r["release_date"] for r in row("revenue.csv")}; M = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split(); bad = []
for q in CNT:
    y, m, dd = D[q].split("-"); s = re.sub(r"\s+", " ", TX[q]).lower()
    if not re.search(rf"\b0?{int(dd)}[ºo°]? de {M[int(m) - 1]}( de {y})?|\b{dd}/{m}/(20)?{y[2:]}", s): bad.append(q)
print("  release date not found in the text of the release:", bad or "none")
gap = lambda q, day: (dt.date.fromisoformat(D[q]) - dt.date(int(q[:4]) + (q[5] == "4"), 1 if q[5] == "4" else 3 * int(q[5]) + 1, day)).days
for day in (8, 15, 22): v = {q: gap(q, day) for q in CNT}; print(f"  file out on the {day}th or so: shortest gap to the results {min(v.values())} days ({min(v, key=v.get)}), usual {st.median(v.values())}, under 5 days: {sum(x < 5 for x in v.values())}")
late = [q for q in CNT if D[B(q, 1)] > str(dt.date(int(q[:4]) + (q[5] == "4"), 1 if q[5] == "4" else 3 * int(q[5]) + 1, 8))]; print("  last quarter's revenue not yet out on the 8th:", [(q, D[B(q, 1)], D[q]) for q in late])
two = {q: ours(q, {**U, mon(q)[2]: (U.get(mon(q)[0], 0) * FXM[mon(q)[0]] + U.get(mon(q)[1], 0) * FXM[mon(q)[1]]) / 2 / FXM[mon(q)[2]]}) for q in CNT}
show("last month not out: first two months x 1.5", bar(CNT, H, two))

print("\n## 8. Revised customs figures: what if first prints were different?")
def first(q, f): u = dict(U); u.update({m: U.get(m, 0) * x for m, x in zip(mon(q), f)}); return ours(q, u)
for n, f in (("last month 5% too low", (1, 1, .95)), ("last month 10% too low", (1, 1, .9)), ("last month 20% too low", (1, 1, .8)), ("all three 5% too low", (.95,) * 3), ("all three 10% too low", (.9,) * 3), ("all three 5% too high", (1.05,) * 3)): show(n, bar(CNT, H, {q: first(q, f) for q in CNT}))
random.seed(11)
for s in (.02, .05, .1):
    c = collections.Counter(word(*bar(CNT, H, {q: first(q, [1 + random.gauss(0, s) for _ in range(3)]) for q in CNT})) for _ in range(1000)); print(f"  random error of {s:.0%} in each month of the new quarter, 1,000 tries:", dict(c))

print("\n## 9. The live forecast"); b = [B("2026Q4", i) for i in (1, 2, 3, 4)] if "2026Q4" in ix else 0; r4 = sum(R[z] for z in b) / sum(brl(z) for z in b)
print("  ratio of the last four quarters", round(r4, 4), "| last quarters' own ratios", {z: round(R[z] / brl(z), 3) for z in b[::-1]}, "| customs dollars October, November:", U.get("2026-10"), U.get("2026-11"))
print("  signed miss since 2024: average", round(st.mean((O[q] / R[q] - 1) * 100 for q in CNT[16:]), 1), "| largest", max((round(er(O[q], q), 1), q) for q in CNT[16:]))

print("\n## 10. Added after the first run of sections 1 to 9 (for information; no verdict rests on it)")
R9 = "R09 last x season of 2 years"; r9 = bar(CNT, R9); print("  R09 lacks one quarter; the frozen rules also apply the bar against it on its 26. One flipped win there:", r9[1] - 1, "of", r9[0], word(r9[0], r9[1] - 1, r9[2], *r9[3:]))
G = {q: kt(q) * R[B(q, 1)] / rate(B(q, 1)) / T[B(q, 1)] * rate(q) for q in CNT}; show("old study's tonnes (customs kilos) x last quarter's dollar price x rate", bar(CNT, H, G)); A2 = {q: G[q] for q in CNT}
print("    ours closer than that:", sum(er(O[q], q) < er(A2[q], q) for q in CNT), "of 27; since 2024 it misses by", round(st.mean(er(A2[q], q) for q in CNT[16:]), 1), "and ours by", round(st.mean(er(O[q], q) for q in CNT[16:]), 1))
for s in (.02, .05, .1):
    c = collections.Counter()
    for _ in range(1000):
        o = {q: first(q, [1 + random.gauss(0, s) for _ in range(3)]) for q in CNT}; w = {word(*bar(CNT, k, o)) for k in (H, R9)}; c["caution" if "caution" in w else "skip" if "skip" in w else "worth building"] += 1
    print(f"  random error of {s:.0%} in the new quarter, bar against both R04 and R09:", dict(c))
print("  direction against last quarter right in", sum((O[q] > R[B(q, 1)]) == (R[q] > R[B(q, 1)]) for q in CNT), "of 27")
print("  middle of three, by part: 2015 to 2018", tuple(round(v, 1) for v in bar(CNT[:16], "N5 middle of three")), "| since 2024", tuple(round(v, 1) for v in bar(CNT[16:], "N5 middle of three")))
print("  middle of three with one of our wins more:", word(27, 18, 6, *bar(CNT, "N5 middle of three")[3:]), "| two more:", word(27, 19, 6, *bar(CNT, "N5 middle of three")[3:]))
print("  With January to March 2019, when the mine was stopped (left out beforehand):", end=" ")
A["2019Q1"] = forecasts("2019Q1"); O["2019Q1"] = ours("2019Q1"); S = sorted(CNT + ["2019Q1"]); show("28 quarters", bar(S, H))
