"""Reviewer's own rebuild (26 December 2026), written from frozen_choices.json, not from score.py. Reads the saved releases and SEC facts in data/ (local only).
Run: python -X utf8 review.py > out_review.txt"""
import csv, datetime as dt, html, itertools, json, pathlib, re
H = pathlib.Path(__file__).resolve().parent; D = dt.date.fromisoformat
MON = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
Qs = [f"{y}Q{k}" for y in range(2015, 2027) for k in (1, 2, 3, 4)]; prev = lambda q, n=1: Qs[Qs.index(q) - n]; avg = lambda v: sum(v) / len(v)
# 1. AbbVie: date line and Mavyret row (US, international, total) of each saved release, read from the table cells
def release(q):
    t = (H / f"data/abbv_{q}.html").read_text(encoding="utf-8", errors="replace")
    plain = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " "))
    m = re.search(r"NORTH CHICAGO, Ill\.? ?, ([A-Z][a-z]+)\.? (\d+), (\d{4})", plain); day = dt.date(int(m[3]), MON[m[1][:3].lower()], int(m[2]))
    out = []
    for tr in re.findall(r"(?is)<tr\b.*?</tr>", t):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x)).replace("\xa0", " ")).strip() for x in re.findall(r"(?is)<t[dh]\b.*?</t[dh]>", tr)]
        c = [x for x in c if x not in ("", "$", "%", ")")]
        if c and re.match(r"mavyret", c[0], re.I): out.append([float(x.replace(",", "").strip("$ ")) for x in c[1:4]])
    return day, out
AB = {}
for q in [x for x in Qs if "2018Q3" <= x <= "2026Q3"]:
    day, rows = release(q); w = rows[0]; y = rows[0] if q[-1] == "1" else rows[1]
    assert abs(w[0] + w[1] - w[2]) <= 1.01 and abs(y[0] + y[1] - y[2]) <= 1.01, (q, rows)          # US + international = total
    AB[q] = (day, w[2], y[2])
# 2. Enanta: royalty from the facts file, first filing of each period
g = json.load(open(H / "data/facts.json"))["facts"]["us-gaap"]; first = {}
for tag in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"):
    for x in g[tag]["units"]["USD"]:
        if "start" in x:
            k = (x["start"], x["end"])
            if k not in first or x["filed"] < first[k][1]: first[k] = (x["val"] / 1e6, x["filed"])
FEE = {"2015Q4": 30.576, "2017Q4": 15.0, "2017Q3": 65.0, "2022Q4": 1.0}; R = {}                       # one-off payments, from revenue.csv notes
for q in [x for x in Qs if "2015Q4" <= x <= "2026Q3"]:
    y, k = int(q[:4]), int(q[-1]); a, b = {1: (f"{y}-01-01", f"{y}-03-31"), 2: (f"{y}-04-01", f"{y}-06-30"), 3: (f"{y}-07-01", f"{y}-09-30"), 4: (f"{y}-10-01", f"{y}-12-31")}[k]
    v = first[(f"{y-1}-10-01", b)][0] - first[(f"{y-1}-10-01", f"{y}-06-30")][0] if k == 3 else first[(a, b)][0]; R[q] = v - FEE.get(q, 0)
s = json.load(open(H / "data/subs.json"))["filings"]["recent"]
k8 = sorted((d, t) for f, d, i, t in zip(s["form"], s["filingDate"], s["items"], s["acceptanceDateTime"]) if f == "8-K" and "2.02" in i)
def ent(q): e = {"1": "-03-31", "2": "-06-30", "3": "-09-30", "4": "-12-31"}[q[-1]]; return next(x for x in k8 if x[0] > q[:4] + e)
rv = {r["quarter"]: r for r in csv.DictReader(open(H / "revenue.csv", encoding="utf-8"))}; av = {r["quarter"]: r for r in csv.DictReader(open(H / "abbvie.csv", encoding="utf-8"))}
bad = [q for q in R if abs(R[q] - float(rv[q]["royalty_musd"])) > .0006 or ent(q)[0] != rv[q]["release_date"]] + [q for q in AB if (AB[q][0].isoformat(), AB[q][1], AB[q][2]) != (av[q]["release_date"], float(av[q]["mavyret_q"]), float(av[q]["mavyret_ytd"]))]
print("differences from the tester's revenue.csv and abbvie.csv (values and dates):", bad or "none", f"; {len(R)} royalties, {len(AB)} releases")
# 3. contract
B = ((0, 500, .10), (500, 750, .12), (750, 1000, .14), (1000, 2500, .17), (2500, 1e9, .20))
def T(half): return sum(r * max(0, min(half, hi) - lo) for lo, hi, r in B)
def roy(q_sales, earlier): return T((earlier + q_sales) / 2) - T(earlier / 2)
def solve(target, earlier):                                                                         # sales that give this royalty
    lo, hi = 0., 6000.
    for _ in range(80):
        m = (lo + hi) / 2
        if roy(m, earlier) < target: lo = m
        else: hi = m
    return lo
I = {}
for q in R: I[q] = solve(R[q], sum(I.get(f"{q[:4]}Q{j}", 0) for j in range(1, int(q[-1]))) if q[:4] != "2015" else 0)
early = lambda q: sum(I[f"{q[:4]}Q{j}"] for j in range(1, int(q[-1])))
OUT = [r for r in csv.DictReader(open(H / "outlook.csv", encoding="utf-8")) if "Q" not in r["year"]]
def outlook(q):
    c = [r for r in OUT if r["year"] == q[:4] and D(r["given_on"]) < AB[q][0]]; return float(max(c, key=lambda r: r["given_on"])["musd"]) if c else None
def fc(q):
    f = {}; day, S, Y = AB[q]; l, y4 = I[prev(q)], I[prev(q, 4)]; e = early(q); go = lambda x: roy(x, e)
    f["MAIN"] = roy(S, Y - S)
    rat = [R[p] / roy(AB[p][1], AB[p][2] - AB[p][1]) for p in (prev(q, n) for n in (1, 2, 3, 4)) if p in AB]
    f["B3 sales x year-ago rate"] = S * R[prev(q, 4)] / AB[prev(q, 4)][1] if prev(q, 4) in AB else None
    f["A9 last quarter's implied sales"] = go(l)
    m4 = avg([I[prev(q, n)] for n in (1, 2, 3, 4)]); gr = l / I[prev(q, 5)]
    f["A16 mean of last four"] = go(m4)
    # usual season of implied sales: share of this and last quarter in a four-quarter window, averaged over the years at hand from 2018 (launch years before that are not a season)
    def seas(q, years):
        v = []
        for n in range(4, 4 * years + 1, 4):
            p = prev(q, n)
            if Qs.index(p) - 1 < Qs.index("2018Q1"): break
            v.append(I[p] / I[prev(p)])
        return avg(v) if v else 1.
    f["R1 last x season 1 year"] = go(l * seas(q, 1)); f["R2 last x season 3 years"] = go(l * seas(q, 3)); f["R3 last x season, all years since 2018"] = go(l * seas(q, 9))
    f["R4 last x half of the 3-year season"] = go(l * (1 + seas(q, 3)) / 2); f["R5 last x half of the all-years season"] = go(l * (1 + seas(q, 9)) / 2)
    m2 = (l + I[prev(q, 2)]) / 2; f["R6 mean of last two"] = go(m2); f["R7 half last, half mean of four"] = go((l + m4) / 2)
    tg = sum(I[prev(q, n)] for n in (1, 2, 3, 4)) / sum(I[prev(q, n)] for n in (5, 6, 7, 8)); tg = tg if q >= "2020" else 1.
    f["R8 year ago x growth of last four"] = go(y4 * tg); f["R9 half last, half (year ago x growth of last four)"] = go((l + y4 * tg) / 2)
    f["R10 mean of four x growth trend"] = go(m4 * tg ** .5)
    f["R11 third each: last, mean of four, year ago x growth"] = go((l + m4 + y4 * tg) / 3)
    f["R12 mean of four x growth trend x all-years season"] = go(m4 * tg ** .625 * (1 + (seas(q, 9) - 1) / 2))
    Yr = outlook(q)
    if Yr:                                                                                          # outlook less what is implied so far, less the discount, joined with last quarter
        o = (Yr * .98 - e) / (5 - int(q[-1])); f["R13 R9, half outlook where one was given"] = go((o + (l + y4 * tg) / 2) / 2); f["R14 half last, half outlook where given"] = go((o + l) / 2); f["R15 outlook where given, else R9"] = go(o); f["R16 outlook where given, else R7"] = go(o)
    else: f["R13 R9, half outlook where one was given"] = f["R15 outlook where given, else R9"] = f["R9 half last, half (year ago x growth of last four)"]; f["R14 half last, half outlook where given"] = f["A9 last quarter's implied sales"]; f["R16 outlook where given, else R7"] = f["R7 half last, half mean of four"]
    R2, R4 = f["R2 last x season 3 years"], f["R4 last x half of the 3-year season"]
    f["R17 outlook where given, else R2"] = go(o) if Yr else R2; f["R18 outlook where given, else R4"] = go(o) if Yr else R4
    f["R19 half outlook half R2 where given, else R2"] = (go(o) + R2) / 2 if Yr else R2
    f["R20 half last x season 3 years, half mean of four"] = go((l * seas(q, 3) + m4) / 2); f["R21 outlook where given, else R20"] = go(o) if Yr else f["R20 half last x season 3 years, half mean of four"]
    f["R22 half last x season 3 years, half (year ago x growth of last four)"] = go((l * seas(q, 3) + y4 * tg) / 2); f["R23 outlook where given, else R22"] = go(o) if Yr else f["R22 half last x season 3 years, half (year ago x growth of last four)"]
    # AbbVie's older printed sales with the discount taken off (stricter group)
    if rat and prev(q) in AB:
        s1 = AB[prev(q)][1]; f["C1d last printed sales, discount off"] = roy(s1, Y - S) * avg(rat)
    f["S2 (named beforehand)"] = f["MAIN"] * (avg(rat) if rat else 1)
    return f
ALL = [q for q in AB if (D(ent(q)[0]) - AB[q][0]).days >= 1]; C = [q for q in ALL if not 2020 <= int(q[:4]) <= 2023]; F = {q: fc(q) for q in ALL}
lost = [q for q in AB if q not in ALL]; print("Enanta not later than AbbVie:", [(q, AB[q][0].isoformat(), ent(q)[0]) for q in lost])
print("\nquarter   sales   AbbVie      Enanta (time filed, UTC)  days  royalty   main    miss%   A9 miss%  B3 miss%")
for q in C: print(q, f"{AB[q][1]:7.0f}   {AB[q][0]}  {ent(q)[1][:16]}      {(D(ent(q)[0]) - AB[q][0]).days:5d} {R[q]:8.3f} {F[q]['MAIN']:8.3f}", *[f"{100*(F[q][n]/R[q]-1):+8.2f}" if F[q].get(n) else "     n/a" for n in list(F[q])[0:1] + ["A9 last quarter's implied sales", "B3 sales x year-ago rate"]])
er = lambda n, q: abs(F[q][n] / R[q] - 1) * 100
def line(m, n, hs, flip=0):
    hs = [q for q in hs if F[q].get(n) is not None and F[q].get(m) is not None]; w = sum(er(m, q) < er(n, q) for q in hs) - flip; l8 = sum(er(m, q) < er(n, q) for q in hs[-8:]) - flip; a, b = avg([er(m, q) for q in hs]), avg([er(n, q) for q in hs])
    g = "too few" if len(hs) < 12 else "worth building" if w >= .7 * len(hs) and l8 >= 5 and a < b else "caution" if a <= .9 * b and w >= len(hs) / 2 else "skip"
    return f"{w}/{len(hs)}, last 8 {l8}, {a:.2f} against {b:.2f}: {g}"
print("\nties (counted):", [(q, n) for q in C for n in F[q] if n != "MAIN" and F[q][n] and abs(er('MAIN', q) - er(n, q)) < .02] or "none")
print("\nmain formula against each rival | one win flipped | without each quarter in turn: verdicts seen, fewest wins")
for n in F[C[-1]]:
    if n == "MAIN": continue
    loo = [line("MAIN", n, [x for x in C if x != q]) for q in C]
    print(f"{n:55s} {line('MAIN', n, C)} | {line('MAIN', n, C, 1).split(': ')[1]} | {sorted({x.split(': ')[1] for x in loo})}, {min(int(x.split('/')[0]) for x in loo)}/15")
RV = [n for n in F[C[-1]] if n[0] in "AR"]; h = min(RV, key=lambda n: avg([er(n, q) for q in C])); h8 = min(RV, key=lambda n: avg([er(n, q) for q in C[-8:]]))
print(f"\nsmallest miss without AbbVie's sales: counted {h}; last 8 {h8} ({avg([er(h8, q) for q in C[-8:]]):.2f})")
print("smallest-miss rival chosen with hindsight in every quarter (no one could do this):", sum(er("MAIN", q) < min(er(n, q) for n in RV) for q in C), "of 16 won by the main formula")
print("two odd quarters removed at a time, against", h, ":", sorted({line("MAIN", h, [x for x in C if x not in p]).split(": ")[1] for p in itertools.combinations(C, 2)}))
print("2018Q3 out:", line("MAIN", h, C[1:]), "| 2018Q3 to 2019Q3 out:", line("MAIN", h, C[5:]))
wi = [q for q in C if er("MAIN", q) < er(h, q)]
print("\nB3 against the main formula:", line("MAIN", "B3 sales x year-ago rate", C), "(quarters with a printed year-ago figure only)")
print("B3 against", h, ":", line("B3 sales x year-ago rate", h, C), "| S2 against", h, ":", line("S2 (named beforehand)", h, C))
print("sales alone: size of the royalty change from the quarter before, average", f"{avg([abs(R[q]/R[prev(q)]-1)*100 for q in C]):.1f}%", "; what is left after the main formula", f"{avg([er('MAIN', q) for q in C]):.1f}%; after S2 {avg([er('S2 (named beforehand)', q) for q in C]):.1f}%")
q = "2022Q4"; print("\n2022Q4 if it were scored:", [(n[:3], round(fc(q)[n], 2)) for n in ("MAIN", h)], "reported", R[q])
