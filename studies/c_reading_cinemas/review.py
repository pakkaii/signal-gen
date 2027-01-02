"""Independent rebuild of c_reading_cinemas from frozen_choices.json and the saved data.sec.gov files. Nothing is imported from score.py.
Run from the project root: .venv/Scripts/python -I -X utf8 studies/c_reading_cinemas/review.py > studies/c_reading_cinemas/out_review.txt"""
import csv, json, zipfile, io, pathlib
from collections import defaultdict, Counter
from datetime import date, timedelta, datetime
from statistics import fmean, median
H = pathlib.Path(__file__).resolve().parent; D = date.fromisoformat; dd = timedelta
load = lambda n: json.load(open(H / "data" / n, encoding="utf8"))
Qn = lambda s: (int(s[:4]), int(s[5]))
def add(q, n): i = q[0] * 4 + q[1] - 1 + n; return (i // 4, i % 4 + 1)
def end(q): a = add(q, 1); return date(a[0], a[1] * 3 - 2, 1) - dd(1)
def span(a, b):                                       # all quarters from a to b
    o = [Qn(a)]
    while o[-1] != Qn(b): o.append(add(o[-1], 1))
    return o
name = lambda q: f"{q[0]}Q{q[1]}"
LINES = ("Revenues", "SalesRevenueNet", "RevenueFromContractWithCustomerExcludingAssessedTax")

def raw(k):
    """accession -> line -> list of (days, end quarter, value, filed, form)"""
    o = defaultdict(lambda: defaultdict(list)); f = load(f"facts_{k}.json")["facts"]["us-gaap"]
    for t in LINES:
        for x in f.get(t, {}).get("units", {}).get("USD", []):
            s, e = D(x["start"]), D(x["end"]); q = next((c for y in (e.year - 1, e.year) for c in ((y, 1), (y, 2), (y, 3), (y, 4)) if abs((end(c) - e).days) <= 8), None)
            if q: o[x["accn"]][t].append(((e - s).days + 1, q, x["val"] / 1e6, D(x["filed"]), x["form"]))
    return o
def filings(k):
    o = set()
    for n in (f"sub_{k}.json", f"sub_{k}_old.json"):
        if (H / "data" / n).exists():
            j = load(n); r = j["filings"]["recent"] if "filings" in j else j
            o |= set(zip(r["form"], r["filingDate"], r["reportDate"], r["items"], r["acceptanceDateTime"]))
    return sorted(o, key=lambda x: x[1])
is_q = lambda n: 80 <= n <= 100
is_9 = lambda n: 260 <= n <= 290
is_y = lambda n: 340 <= n <= 375

def chain(k):
    R, S = raw(k), filings(k); notices = sorted(D(f[1]) for f in S if f[0][:3] == "8-K" and "2.02" in f[3]); got = {}
    def same_report(test, q):
        best = None
        for acc, L in R.items():
            for t, v in L.items():
                a = [x for x in v if test(x[0]) and x[1] == q and x[4] in ("10-Q", "10-K")]; b = [x for x in v if test(x[0]) and x[1] == add(q, -4)]
                if a and b and (best is None or a[0][3] < best[0]): best = (a[0][3], a[0][2], b[0][2], a[0][0], b[0][0])
        return best
    for y in range(2011, 2027):
        for n in (1, 2, 3, 4):
            q = (y, n)
            if n < 4: p = same_report(is_q, q)
            else:
                a, b = same_report(is_y, q), same_report(is_9, (y, 3)); p = a and b and (a[0],) + tuple(u - v for u, v in zip(a[1:], b[1:]))
            if p:
                w = [d for d in notices if 0 <= (p[0] - d).days <= 28]; got[q] = (w[-1] if w else p[0],) + p[1:]
    return got
C = {"Marcus": chain("mcs"), "Cinemark": chain("cnk"), "AMC": chain("amc")}

def reading():
    R, S, prints = raw("rdi"), filings("rdi"), defaultdict(list)
    nine = sorted((x[3], x[1], x[2]) for L in R.values() for x in L.get("Revenues", []) if is_9(x[0]) and x[1][1] == 3)
    for L in R.values():
        v = L.get("Revenues", []); qs_ = {x[1]: x for x in v if is_q(x[0]) and x[3] > end(x[1])}
        for q, x in qs_.items(): prints[q].append((x[3], x[2]))
        for x in v:
            if is_y(x[0]) and x[1][1] == 4 and x[1] not in qs_:
                n9 = [z for z in nine if z[1] == (x[1][0], 3) and z[0] <= x[3]]
                if n9: prints[x[1]].append((x[3], x[2] - n9[-1][2]))
    first = {}
    for q, p in prints.items():
        p.sort(key=lambda z: z[0]); f = p[0][0]; form = "10-K" if q[1] == 4 else "10-Q"; c = [f]
        for fm, fd, rd, it, acc in S:
            d = D(fd); us = (datetime.fromisoformat(acc.replace("Z", "+00:00")) - dd(hours=5)).date(); e = min(d, us)
            if fm in (form, "NT " + form, "NT " + form + "/A") and end(q) < d <= f: c.append(e)
            if fm[:3] == "8-K" and "2.02" in it and abs((d - f).days) <= 6: c.append(e); c += [D(rd)] if rd and (f - D(rd)).days <= 6 else []
        first[q] = min(c)
    return prints, first
P, FIRST = reading()

fx = defaultdict(list)
with zipfile.ZipFile(H / "data" / "eurofxref-hist-2026-12-23.zip") as z:
    for r in csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())):
        if r["AUD"] != "N/A" and r["NZD"] != "N/A" and r["Date"] > "2008": d = D(r["Date"]); fx[(d.year, (d.month + 2) // 3)].append((float(r["USD"]) / float(r["AUD"]), float(r["USD"]) / float(r["NZD"])))
FX = {q: (fmean(a for a, _ in v), fmean(b for _, b in v)) for q, v in fx.items()}
step = lambda new, old: .5 + .42 * FX[new][0] / FX[old][0] + .08 * FX[new][1] / FX[old][1]

FROZEN = {"AMC": span("2016Q4", "2018Q1"), "Marcus": span("2019Q1", "2020Q1")}
WEHR = span("2016Q4", "2017Q4"); RAVE = span("2013Q2", "2014Q2")
BYRULE = {"AMC": span("2016Q4", "2017Q4"), "Marcus": WEHR + FROZEN["Marcus"]}      # sizes measured: Wehrenberg in, Nordic under a tenth so AMC back in 2018Q1

def growth(c, q, organic=None):
    _, v, b, n, m = C[c][q]; g = v / b
    if c == "Marcus" and abs(n - m) >= 4: g *= m / n
    if organic and c == "Marcus" and q in organic: g /= organic[q]
    return min(2, max(.5, g))

def rivals(q, known, cur):
    X = lambda i: None if (v := known(add(q, -i))) is None else v * (step(q, add(q, -i)) if cur else 1)
    avg = lambda I: fmean(X(i) for i in I) if all(X(i) is not None for i in I) else None
    mix = lambda a, b: None if a is None or b is None else (a + b) / 2
    A = {m: avg(range(1, m + 1)) for m in (2, 3, 4, 6, 8)}; y = X(4); y2 = avg((4, 8)); y3 = avg((4, 8, 12)) or y2; g1 = X(1) / X(5); g4 = A[4] / avg(range(5, 9))
    s = {"last": X(1), "year ago": y, "two years": y2, "three years": y3, "last + year ago": mix(X(1), y), "last + two years": mix(X(1), y2), "three years + avg4": mix(y3, A[4]),
         "ya x g1": y * g1, "ya x half g1": y * (1 + g1) / 2, "ya x g4": y * g4, "ya x half g4": y * (1 + g4) / 2, "two years x half g4": y2 * (1 + g4) / 2, "last x last year's step": X(1) * y / X(5),
         "avg4 x season": A[4] * y / avg(range(4, 8)), "weighted": sum(X(i) * .5 ** i for i in range(1, 7)) / sum(.5 ** i for i in range(1, 7)) if X(6) else A[4]}
    for m, a in A.items(): s[f"avg{m}"] = a; s[f"year ago + avg{m}"] = mix(y, a); s[f"two years + avg{m}"] = mix(y2, a)
    v = [a for a in s.values() if a is not None]; s["mean of all"] = fmean(v); s["median of all"] = median(v)
    extra = {f"three years + avg{m}": mix(y3, A[m]) for m in (2, 3, 6, 8)}                 # nobody named these
    extra["three years + last"] = mix(y3, X(1)); extra["three years x half g4"] = y3 * (1 + g4) / 2
    extra["third each: year ago, two years' and avg4"] = fmean((y, y2, A[4])); extra["four years"] = avg((4, 8, 12, 16)) or y3
    return s, extra

def cases(bought, lead=5, organic=None, abroad=.5):
    global step
    step = lambda new, old: 1 - abroad + abroad * (.84 * FX[new][0] / FX[old][0] + .16 * FX[new][1] / FX[old][1])
    out = []
    for q in sorted(P):
        if add(q, -8) not in P or q > (2026, 3): continue
        ks = [c for c in C if q in C[c] and (FIRST[q] - C[c][q][0]).days >= lead and q not in bought.get(c, ())]
        if not ks: continue
        day = max(C[c][q][0] for c in ks) + dd(1)                                                # the frozen forecast date
        def known(k): v = [x for x in P.get(k, []) if x[0] <= day]; return v[-1][1] if v else None
        ours = known(add(q, -4)) * fmean(growth(c, q, organic) for c in ks) * step(q, add(q, -4)); riv, ext = {}, {}
        for cur in (0, 1):
            a, b = rivals(q, known, cur); riv |= {n + (" fx" if cur else ""): v for n, v in a.items()}; ext |= {n + (" fx" if cur else ""): v for n, v in b.items()}
        base, f = known(add(q, -4)), step(q, add(q, -4)); gs = {c: growth(c, q, organic) for c in ks}; order = sorted(ks, key=lambda c: C[c][q][0]); allk = [c for c in C if q in C[c] and (FIRST[q] - C[c][q][0]).days >= lead]
        short = {"no currency step": base * fmean(gs.values()), "first chain only": base * gs[order[0]] * f, "latest chain only": base * gs[order[-1]] * f, "lowest growth": base * min(gs.values()) * f,
                 "purchases kept in": base * fmean(growth(c, q) for c in allk) * f, **{c + " alone where out": base * gs.get(c, fmean(gs.values())) * f for c in C}}
        out.append(dict(short=short, ya=base, q=q, a=P[q][0][1], ours=ours, riv=riv, ext=ext, ks=ks, lead=(FIRST[q] - day).days + 1))
    return out
outside = lambda r: not 2020 <= r["q"][0] <= 2023
def score(rs, key="riv", extra=False):
    res = []; A = fmean(r["a"] for r in rs); last = {r["q"] for r in rs[-8:]}
    for me in (0, 1):
        den = lambda r: A if me else r["a"]; pool = [{**r["riv"], **(r["ext"] if extra else {})} for r in rs]; L = []
        def one(n, f):
            e = [(abs(r["ours"] - r["a"]) / den(r), abs(f(i) - r["a"]) / den(r), r["q"]) for i, r in enumerate(rs)]
            return (fmean(x[1] for x in e), n, fmean(x[0] for x in e), sum(x[0] < x[1] - 1e-12 for x in e), sum(x[0] < x[1] - 1e-12 for x in e if x[2] in last))
        L = sorted(one(n, lambda i, n=n: pool[i][n]) for n in pool[0] if all(p.get(n) is not None for p in pool))
        a, b = L[0][1], L[1][1]; L = sorted(L + [one(f"mean of two hardest ({a}; {b})", lambda i: (pool[i][a] + pool[i][b]) / 2)])
        m, n, o, w, w8 = L[0]; N = len(rs); word = lambda w, w8: "worth building" if w / N >= .7 and w8 >= 5 and o < m else "caution" if o <= .9 * m and w / N >= .5 else "skip"
        g = word(w, w8); g = "caution" if g == "worth building" and word(w - 1, w8 - 1) != g else g
        res.append((g, N, w, w8, o, m, n, L, word(w - 1, w8 - 1)))
    return res
RANK = ["skip", "caution", "worth building"]
low = lambda R: "too few" if R[0][1] < 12 else min((r[0] for r in R), key=RANK.index)
def show(t, rs, **k):
    R = score(rs, **k); print(f"{t}\n" + "\n".join(f"    {m}: ours {r[4]:.2%} / {r[5]:.2%} (ratio {r[4] / r[5]:.3f}), won {r[2]} of {r[1]} ({r[2] / r[1]:.0%}), last 8: {r[3]}, hardest: {r[6]} -> {r[0]}" for m, r in zip(("share of the quarter", "share of the average"), R)) + f"\n    WORD: {low(R)}"); return low(R)

if __name__ == "__main__":
    F = [r for r in cases(FROZEN) if outside(r)]
    print("1. AS FROZEN, rebuilt\n"); show("frozen list of purchases", F)
    o = {}
    for l in (H / "out_first.txt").read_text(encoding="utf8").splitlines():
        p = l.split()
        if len(p) > 5 and p[0][:4].isdigit() and "%" in l: o[p[0].strip("*")] = (float(p[3]), float(p[4]))
    print(f"    forecasts that differ from out_first.txt by more than 0.01: {sum(abs(r['ours'] - o[name(r['q'])][1]) > .0101 or abs(r['a'] - o[name(r['q'])][0]) > .0101 for r in F)} of {len(F)}; simple forecasts per quarter: {len(F[0]['riv'])} + the average of the two hardest")
    show("up to 2019", [r for r in F if r["q"][0] < 2020]); show("since 2024", [r for r in F if r["q"][0] > 2023])
    print("\n2. WHICH QUARTERS COUNT (days between each chain and Reading's first print)\n")
    have = {r["q"] for r in F}; al = [q for q in sorted(P) if (2012, 2) <= q <= (2026, 3) and not 2020 <= q[0] <= 2023]
    print(f"    outside 2020 to 2023 from April 2012: {len(al)}; counted {len(have)}; not counted:")
    for q in al:
        if q not in have: print("     ", name(q), "; ".join(f"{c} {(FIRST[q] - C[c][q][0]).days} days" + (" (purchase)" if q in FROZEN.get(c, ()) else "") for c in C if q in C[c]))
    print("\n3. HOW LARGE WERE THE PURCHASES (revenue, from the companies' own reports)\n")
    t = lambda n, a, b: print(f"    {n}: {a:.1f} of {b:.1f} million = {a / b:.1%}" + (" -> over a tenth" if a / b > .1 else " -> under a tenth"))
    t("Marcus, Wehrenberg (16 Dec 2016): 2016 as if owned all year 607.934 less printed 543.864", 607.934 - 543.864, 543.864)
    t("   the same, two weeks already in (5.111) moved to Wehrenberg's side", 607.934 - 543.864 + 5.111, 543.864 - 5.111)
    t("   the tester's other reading: less 574.324, 2016 re-stated in 2019 under new accounting", 607.934 - 574.324, 574.324)
    t("Marcus, Movie Tavern (1 Feb 2019): 125.839 in 2019 against Marcus's 2018", 125.839, 707.12)
    t("Cinemark, Rave (29 May 2013): 2012 as if owned 2714.131 less printed 2473.531", 2714.131 - 2473.531, 2473.531)
    t("AMC, all three (2016-17): 2016 as if owned 5256.5 less printed 3235.846", 5256.5 - 3235.846, 3235.846)
    t("AMC, January to March 2018, only Nordic not fully in the year before: 1359.3 less 1281.4", 1359.3 - 1281.4, 1281.4)
    print("    AMC, Starplex (Dec 2015): 346 screens; Rave's 483 screens brought Cinemark 241 million a year, so about 172 of AMC's 2947 = 6% -> under a tenth")
    for k, e, n, price in (("mcs", "2016-12-29", "Wehrenberg", 65.0), ("cnk", "2012-12-31", "Rave", 236.875)):
        a = [x["val"] / 1e6 for x in load(f"facts_{k}.json")["facts"]["us-gaap"]["Assets"]["units"]["USD"] if x["end"] == e]; t(f"for comparison only, price paid against the buyer's total assets, {n}", price, a[0])
    print("\n4. THE PURCHASE RULE APPLIED TO EVERY PURCHASE\n")
    B = [r for r in cases(BYRULE) if outside(r)]; show("by measured size: Marcus also out October 2016 to December 2017; AMC back in January to March 2018; Rave and Starplex stay in", B)
    print("    quarters lost:", [name(q) for q in sorted(have - {r["q"] for r in B})], "; quarters whose chains changed:", [name(r["q"]) for r in B if r["ks"] != next(x["ks"] for x in F if x["q"] == r["q"])])
    show("    up to 2019", [r for r in B if r["q"][0] < 2020]); show("    since 2024", [r for r in B if r["q"][0] > 2023])
    print("    leaving out one quarter:", Counter(low(score([x for x in B if x is not r])) for r in B), "; two:", Counter(low(score([x for x in B if x is not r and x is not s])) for i, r in enumerate(B) for s in B[:i]))
    print("    against each simple forecast alone (share of the quarter):", Counter("caution" if x[2] <= .9 * x[0] and x[3] / len(B) >= .5 else "skip" for x in score(B)[0][7]))
    print("\n5. NEIGHBOURS (they can lower trust, never raise the word)\n")
    V = {"Marcus out only January to December 2017": {**FROZEN, "Marcus": span("2017Q1", "2017Q4") + FROZEN["Marcus"]},
         "and Cinemark out for Rave, April 2013 to June 2014 (9.7%, just under)": {**BYRULE, "Cinemark": RAVE},
         "frozen list, but Cinemark out for Rave": {**FROZEN, "Cinemark": RAVE}, "no purchase taken out at all": {}}
    for n, b in V.items(): show(n, [r for r in cases(b) if outside(r)])
    org = {q: (607.934 / 543.864) for q in span("2017Q1", "2017Q4")}
    show("all 35 quarters kept: Marcus in, but its 2017 growth divided by 1.118 (the purchase taken out of it)", [r for r in cases(FROZEN, organic=org) if outside(r)])
    show("the 33 quarters of point 4, scored with the frozen forecasts", [r for r in F if r["q"] in {x["q"] for x in B}])
    for L in (1, 3, 4, 7, 10): show(f"lead of at least {L} days", [r for r in cases(BYRULE, lead=L) if outside(r)])
    for w in (0, .4, .6): show(f"{w:.0%} of revenue abroad in the currency step, for us and the rivals", [r for r in cases(BYRULE, abroad=w) if outside(r)])
    print("\n5b. SHORTER FORMS WITH THE SIGNAL (grade B, never decides), purchases by the rule; average miss, share of the quarter / of the average\n")
    A = fmean(r["a"] for r in B); f2 = lambda g: f"{fmean(abs(g(r) / r['a'] - 1) for r in B):.1%} / {fmean(abs(g(r) - r['a']) for r in B) / A:.1%}"
    print("    ours", f2(lambda r: r["ours"])); [print("   ", n, f2(lambda r, n=n: r["short"][n])) for n in B[0]["short"]]
    gb = score([{**r, "riv": r["short"]} for r in B]); print("    grade B:", low(gb), "| hardest:", gb[0][6])
    print(f"    right direction against a year ago: {sum((r['ours'] - r['ya']) * (r['a'] - r['ya']) > 0 for r in B)} of {len(B)}; average signed miss up to 2019 {fmean(r['ours'] / r['a'] - 1 for r in B if r['q'][0] < 2020):+.1%}, since 2024 {fmean(r['ours'] / r['a'] - 1 for r in B if r['q'][0] > 2023):+.1%}")
    print("    days between the last chain used and Reading:", min(r["lead"] for r in B), "to", max(r["lead"] for r in B), ", middle", median(r["lead"] for r in B))
    V20 = [r for r in cases(BYRULE) if not outside(r)]; show("2020 to 2023, not counted", V20)
    print("\n6. SIMPLE FORECASTS NOBODY NAMED\n"); show("frozen list, with more mixes", F, extra=True); show("purchases by the rule, with more mixes", B, extra=True)
    print("    hardest five, share of the quarter:", [(x[1], f"{x[0]:.2%}") for x in score(B, extra=True)[0][7][:5]])
    print("\n7. VALUES AGAINST QUARTR (Reading, million dollars)\n")
    QV = {"2019Q1": 61.551, "2019Q2": 76.096, "2019Q3": 70.456, "2024Q1": 45.052, "2024Q2": 46.809, "2024Q3": 60.090, "2025Q1": 40.169, "2025Q2": 60.378, "2025Q3": 52.170, "2025Q4": 50.272, "2026Q1": 45.124, "2026Q2": 66.896, "2026Q3": 65.280}
    print("    equal:", sum(abs(P[Qn(k)][0][1] - v) < .001 for k, v in QV.items()), "of", len(QV))
    for y, v in ((2012, 2473.5), (2013, 2682.9)): print(f"    Cinemark {y}: four quarters add up to {sum(C['Cinemark'][(y, n)][1] for n in (1, 2, 3, 4)):.1f}; annual report on Quartr {v}")
    rows = {(r["chain"], r["quarter"]): r for r in csv.DictReader(open(H / "inputs_chains.csv"))}; rd = {r["quarter"]: r for r in csv.DictReader(open(H / "inputs_reading.csv"))}
    print("    chain values and results days that differ from inputs_chains.csv:", sum(abs(float(r["revenue_musd"]) - C[c][Qn(q)][1]) > .001 or abs(float(r["year_ago_same_report_musd"]) - C[c][Qn(q)][2]) > .001 or r["results_day"] != str(C[c][Qn(q)][0]) for (c, q), r in rows.items() if Qn(q) in C[c]), "of", len(rows), "; missing:", [k for k in rows if Qn(k[1]) not in C[k[0]]])
    print("    Reading's first prints and first days that differ from inputs_reading.csv:", sum(abs(float(r["revenue_first_filed_musd"]) - P[Qn(q)][0][1]) > .001 or r["first_day_out"] != str(FIRST[Qn(q)]) for q, r in rd.items()), "of", len(rd))
