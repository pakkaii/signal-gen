"""Independent rebuild of the NVR score, written from frozen_choices.json. Census is read again from the PDFs with another method,
KB Home again from the SEC file. Post-freeze looks are marked and cannot improve the verdict. Prints to out_review.txt."""
import csv, json, math, re, subprocess, datetime as dt
from pathlib import Path
day = dt.date.fromisoformat; ln = math.log
MON = "January February March April May June July August September October November December".split()
def q(s): return (int(s[:4]), int(s[5]))
def back(a, n): k = a[0] * 4 + a[1] - 1 - n; return (k // 4, k % 4 + 1)
def lab(a): return f"{a[0]}Q{a[1]}"
def end(a): return dt.date(a[0] + (a[1] == 4), a[1] * 3 % 12 + 1, 1) - dt.timedelta(1)
mean = lambda v: sum(v) / len(v)

# ---- NVR
R, H, B, P = {}, {}, {}, {}
for r in csv.DictReader(open("nvr.csv", encoding="utf8")):
    for d, c in ((R, "revenue_k"), (H, "settled"), (B, "backlog_units_end"), (P, "backlog_price_end_k")):
        if r[c]: d[q(r["quarter"])] = float(r[c])
def eightk(f):
    s = json.load(open(f, encoding="utf8"))["filings"]["recent"]
    return sorted(day(d) for t, d, i in zip(s["form"], s["filingDate"], s["items"]) if t == "8-K" and "2.02" in i)
nv8, kb8 = eightk("data/sec/sub_nvr.json"), eightk("data/sec/sub_kbh.json")
OUT = {a: next((d for d in nv8 if end(a) < d < end(a) + dt.timedelta(60)), None) for a in [(y, k) for y in range(2013, 2027) for k in (1, 2, 3, 4)]}

# ---- Census, read again: plain text, only the unadjusted block of each table; the last 13 months
def cells(txt):
    """{(year, month): numbers} for lines holding unadjusted values (decimals) for a month"""
    got, yr = {}, None
    for l in txt.splitlines():
        l = l.strip(); m = re.match(r"^(20\d\d)\b:?", l)
        if m and (len(l) <= 5 or l[4:5] == ":"): yr = int(m[1]); l = l[5:].strip()
        m = re.match(r"^(" + "|".join(MON) + r")\b", l)
        if m and yr:
            v = [float(x.replace(",", "")) for x in re.findall(r"(?<![\d.])\d[\d,]*\.\d(?!\d)(?!%)", l)]
            if len(v) >= 11: got[(yr, MON.index(m[1]) + 1)] = v
    return got
C, why = {}, []
mine = {(r["release_month"]): r for r in csv.DictReader(open("census.csv", encoding="utf8"))}
for f in sorted(Path("data/nrc").glob("*.pdf")):
    t = subprocess.run(["pdftotext", "-raw", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace")
    y, m = int(f.stem[-6:-2]), int(f.stem[-2:]); g = re.search("(" + "|".join(MON).upper() + r") (\d{1,2}), (20\d\d)", t.upper())
    when = dt.date(int(g[3]), [x.upper() for x in MON].index(g[1]) + 1, int(g[2])); n = (m - 1) % 3 + 1
    pg = t.split("\f")
    def tab(no):
        for p in pg[1:]:
            if re.search(rf"Table {no}(b|\. New)", p):
                c = cells(p)
                if len(c) >= 12: return c
        return {}
    uc, co = tab(4), tab(5); prev = lambda k: ((y * 12 + m - 1 - k) // 12, (y * 12 + m - 1 - k) % 12 + 1)
    row = mine[f"{y}-{m:02d}"]
    try:   # columns from the right: West one-family is last; one-family total is 11th from the right
        a = sum(co[prev(k)][-11] - co[prev(k)][-1] for k in range(n)); b = uc[prev(n)][-11] - uc[prev(n)][-1]
        same = abs(a - float(row["completions_k"])) < .06 and abs(b - float(row["under_construction_k"])) < .06 and str(when) == row["release_date"]
        if not same: why.append((f.stem, round(a, 1), round(b, 1), str(when), row["completions_k"], row["under_construction_k"], row["release_date"]))
        else: C[((y, (m - 1) // 3 + 1), n)] = (a / b, when)
    except (KeyError, IndexError): why.append((f.stem, "not readable this way", len(uc), len(co)))
print(f"CENSUS re-read: {len(C)} of {len(mine)} releases agree in completions, houses under construction and date. Others:", *why, sep="\n   ")
for r in mine.values():   # the ones my plain reader could not take come from census.csv
    k = (q(r["quarter"]), int(r["months_in_print"]))
    if k not in C: C[k] = (float(r["completions_k"]) / float(r["under_construction_k"]), day(r["release_date"]))

# ---- KB Home, again from the SEC file: first filed values
g = json.load(open("data/sec/facts_kbh.json", encoding="utf8"))["facts"]["us-gaap"]
flow = {}
for tag in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"):
    for r in sorted(g[tag]["units"]["USD"], key=lambda r: r["filed"]):
        if "start" in r: flow.setdefault((tag, r["start"], r["end"]), r["val"])
def kbrev(e):
    for tag in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"):
        o = {(day(b) - day(a)).days: (a, v) for (t, a, b), v in flow.items() if t == tag and b == e}
        s = [v for n, (a, v) in o.items() if n < 100]
        if s: return s[0]
        yr = [(a, v) for n, (a, v) in o.items() if n > 350]
        if yr:
            nine = [v for (t, a, b), v in flow.items() if t == tag and a == yr[0][0] and 260 < (day(b) - day(a)).days < 290]
            if nine: return yr[0][1] - nine[0]
wip = {}
for r in sorted(g["InventoryHomesUnderConstruction"]["units"]["USD"], key=lambda r: r["filed"]): wip.setdefault(r["end"], (r["val"], day(r["filed"])))
def kbend(a): return str(dt.date(a[0], a[1] * 3, 1) - dt.timedelta(1))
def kbpace(a):
    v, w = kbrev(kbend(a)), wip.get(kbend(back(a, 1))); return v / w[0] if v and w else None
diff = [r["quarter_end"] for r in csv.DictReader(open("kbh.csv", encoding="utf8")) if r["homes_under_construction"] and r["quarter_end"] in wip and
        (abs(float(r["homes_under_construction"]) - wip[r["quarter_end"]][0]) > 1 or abs(float(r["revenues_total"] or r["revenue_from_contracts"] or 0) - (kbrev(r["quarter_end"]) or 0)) > 1)]
print("KB HOME rebuilt; quarters that differ from kbh.csv:", diff)

# ---- the frozen method
def census_part(a):
    for n in (2, 1):
        x, z = C.get((a, n)), C.get((back(a, 4), n))
        if x and z and (OUT[a] is None or (OUT[a] - x[1]).days >= 3): return ln(x[0] / z[0]), x[1]
    return None
def signal(a, use="both"):
    k, z = kbpace(a), kbpace(back(a, 4)); c = census_part(a)
    if not (k and z): return None
    v = {"both": [ln(k / z)] + ([c[0]] if c else []), "census": [c[0]] if c else [], "kb": [ln(k / z)]}[use]
    if not v: return None
    kd = next((d for d in kb8 if 0 < (d - day(kbend(a))).days < 75), None)
    return mean(v), max(x for x in (kd, c and c[1]) if x)
def sh(a): p = back(a, 1); return H[a] / B[p] if a in H and p in B else None
def pr(a): return R[a] / H[a] if a in R else None
def ra(a): p = back(a, 1); return pr(a) / P[p] if pr(a) and p in P else None
def weight(a, use="both", start=.5, least=8, lo=0, hi=1):
    s = signal(a, use); xy = xx = n = 0; b = (2014, 1)
    while b < a:
        t = signal(b, use)
        if t and sh(b) and sh(back(b, 4)) and OUT[b] < s[1]:
            y = ln(sh(b) / sh(back(b, 4))); xy += y * t[0]; xx += t[0] ** 2; n += 1
        b = back(b, -1)
    return min(hi, max(lo, xy / xx)) if n >= least else start
def homes(a): return B[back(a, 1)] * sh(back(a, 4))
def price(a): r = ra(back(a, 1)) or ra(back(a, 4)); p = back(a, 1); return P[p] * r if p in P and r else None
def f1(a): return homes(a) * price(a) if price(a) else None
def f2(a, use="both", **k): return f1(a) * math.exp(weight(a, use, **k) * signal(a, use)[0]) if price(a) else None
def b2(a): return homes(a) * math.exp(weight(a) * signal(a)[0]) * pr(back(a, 1))
yo = lambda a, n=1: R[back(a, n)] / R[back(a, n + 4)]
S = {"last quarter": lambda a: R[back(a, 1)], "year ago": lambda a: R[back(a, 4)], "year ago x latest growth": lambda a: R[back(a, 4)] * yo(a),
     "last quarter + last change": lambda a: 2 * R[back(a, 1)] - R[back(a, 2)], "average of last four": lambda a: mean([R[back(a, k)] for k in (1, 2, 3, 4)]),
     "same quarter, two years": lambda a: mean([R[back(a, 4)], R[back(a, 8)]]) if back(a, 8) in R else None}
allq = [(y, k) for y in range(2015, 2027) for k in (1, 2, 3, 4) if (y, k) in R]
wide = [a for a in allq if not 2020 <= a[0] <= 2023]; cnt = [a for a in wide if price(a)]; gone = [a for a in wide if not price(a)]
cov = [a for a in allq if a not in wide]
mi = lambda f, a: abs(f(a) / R[a] - 1) * 100
def line(name, f, qs, ref=None):
    qs = [a for a in qs if f(a)]; s = f"  {name:46s} n={len(qs):2d} miss {mean([mi(f, a) for a in qs]):6.2f}%"
    if ref: s += f" | reference {mean([mi(ref, a) for a in qs]):5.2f}%, reference closer in {sum(mi(ref, a) < mi(f, a) for a in qs)} of {len(qs)}"
    print(s)
print(f"\n1. REBUILD. counted {len(cnt)}, left out {len(gone)}: {' '.join(map(lab, gone))}")
for t, qs in (("counted", cnt), ("last 8", cnt[-8:]), ("2020 to 2023", cov)):
    print(t); line("MAIN", f2, qs); line("backlog only", f1, qs, f2)
    for k, f in S.items(): line(k, f, qs, f2)
theirs = {r["quarter"]: r for r in csv.DictReader(open("forecasts.csv", encoding="utf8"))}
big = max((abs(f(a) - float(theirs[lab(a)][c])), lab(a), c) for a in cnt + cov for f, c in ((f2, "2 MAIN backlog + outside"), (f1, "1 backlog only")))
print("largest difference from forecasts.csv, thousand dollars:", tuple(round(x, 1) if isinstance(x, float) else x for x in big))
lead = [(OUT[a] - max(signal(a)[1], OUT[back(a, 1)])).days for a in cnt]; print("lead days: average", round(mean(lead), 1), "shortest", min(lead))
print("inputs not in print on the forecast date (KB opening stock filed later):", [lab(a) for a in cnt if wip[kbend(back(a, 1))][1] > signal(a)[1]])

g1 = S["year ago x latest growth"]
print("\n2. THE 12 QUARTERS LEFT OUT")
line("side B2 on the 12", b2, gone); line("year ago x latest growth on the 12", g1, gone, b2)
def perfect(a): return homes(a) * math.exp(weight(a) * signal(a)[0]) * pr(a)
print("  Upper limit: give our forecast the true price per home (nobody has it), so only the homes can be wrong")
line("true price on the 12", perfect, gone); line("year ago x latest growth on the 12", g1, gone, perfect)
mix = lambda a: perfect(a) if a in gone else f2(a)
line("31: main, true price on the 12", mix, wide); line("31: year ago x latest growth", g1, wide, mix)
w19 = sum(mi(f2, a) < mi(g1, a) for a in cnt); need = (len(wide) * .9 * mean([mi(g1, a) for a in wide]) - sum(mi(f2, a) for a in cnt)) / len(gone)
print(f"  Winning all 12 would give {w19 + 12} of 31 = {(w19 + 12) / 31:.1%} (needs 70%). For caution the 12 would have to miss by {need:.2f}% or less on average.")
yrs = {y: (P[(y - 1, 4)], P[(y, 4)]) for y in range(2015, 2019)}
def interp(a):   # hindsight: straight line between year-end backlog prices
    bp = lambda e: P.get(e) or yrs[e[0]][0] + (yrs[e[0]][1] - yrs[e[0]][0]) * e[1] / 4
    r = lambda e: pr(e) / bp(back(e, 1)); return homes(a) * math.exp(weight(a) * signal(a)[0]) * bp(back(a, 1)) * r(back(a, 1))
line("backlog prices filled in a straight line (hindsight)", interp, gone); line("year ago x latest growth on the 12", g1, gone, interp)

print("\n3. HARDER RIVALS NOBODY NAMED (scored after the fact; they can only lower a verdict)")
def step(a, ys): return R[back(a, 1)] * mean([R[back(a, 4 * y)] / R[back(a, 4 * y + 1)] for y in ys])
X = {"year ago x average growth, last 4 quarters": lambda a: R[back(a, 4)] * mean([yo(a, n) for n in (1, 2, 3, 4)]) if back(a, 8) in R else None,
     "year ago x average growth, last 2 quarters": lambda a: R[back(a, 4)] * mean([yo(a, n) for n in (1, 2)]),
     "year ago x growth of the four-quarter total": lambda a: R[back(a, 4)] * sum(R[back(a, n)] for n in (1, 2, 3, 4)) / sum(R[back(a, n)] for n in (5, 6, 7, 8)) if back(a, 8) in R else None,
     "last quarter x last year's step (= named rival)": lambda a: step(a, [1]),
     "last quarter x average step of 2 years": lambda a: step(a, [1, 2]) if back(a, 9) in R else None,
     "year ago x half the latest growth": lambda a: R[back(a, 4)] * (1 + yo(a)) / 2}
for t, qs, m in (("counted 19", cnt, f2), ("last 8", cnt[-8:], f2), ("31 quarters, against side B2", wide, b2), ("2020 to 2023", cov, f2)):
    print(t); line("our forecast", m, qs)
    for k, f in X.items(): line(k, f, qs, m)
bk = lambda a: f1(a)

print("\n4. ONE QUARTER REMOVED AT A TIME, and neighbours of the chosen numbers")
def verdict(f, qs):
    names = list(S); hard = min(names, key=lambda k: mean([mi(S[k], a) for a in qs if S[k](a)]))
    h = mean([mi(S[hard], a) for a in qs]); m = mean([mi(f, a) for a in qs]); w = sum(mi(f, a) < mi(S[hard], a) for a in qs)
    l8 = sum(mi(f, a) < mi(S[hard], a) for a in qs[-8:])
    v = "WORTH" if w / len(qs) >= .7 and l8 >= 5 and m < h else "CAUTION" if m <= .9 * h and w / len(qs) >= .5 else "skip"
    return v, f"{m:.2f}% against {h:.2f}% ({hard}), won {w} of {len(qs)}"
v = [(verdict(f2, [b for b in cnt if b != a]), lab(a)) for a in cnt]
print("  leave one out:", {w: sum(x[0][0] == w for x in v) for w in ("skip", "CAUTION", "WORTH")}, "| not skip:", [(x[1], x[0]) for x in v if x[0][0] != "skip"])
two = [(lab(a), lab(b), *verdict(f2, [c for c in cnt if c not in (a, b)])) for i, a in enumerate(cnt) for b in cnt[i + 1:]]
print("  leave two out:", len(two), "pairs, not skip:", sum(x[2] != "skip" for x in two), *[x for x in two if x[2] != "skip"][:4])
for t, f in {"main": f2, "backlog only": f1, "starting weight 0": lambda a: f2(a, start=0), "starting weight 1": lambda a: f2(a, start=1), "weight from 4 quarters on": lambda a: f2(a, least=4),
             "weight not limited": lambda a: f2(a, lo=-9, hi=9), "Census alone": lambda a: f2(a, "census"), "KB Home alone": lambda a: f2(a, "kb"),
             "share: average of last two years": lambda a: B[back(a, 1)] * mean([sh(back(a, 4)), sh(back(a, 8)) or sh(back(a, 4))]) * price(a),
             "price ratio of a year ago throughout": lambda a: homes(a) * math.exp(weight(a) * signal(a)[0]) * P[back(a, 1)] * (ra(back(a, 4)) or ra(back(a, 1)))}.items(): print(f"  {t:40s}", *verdict(f, cnt))

print("\n5. PRICE PER HOME (scored after the fact by the study)")
PX = {"last quarter": lambda a: pr(back(a, 1)), "average of last four": lambda a: mean([pr(back(a, k)) for k in (1, 2, 3, 4)]), "average of last two": lambda a: mean([pr(back(a, k)) for k in (1, 2)]),
      "year ago": lambda a: pr(back(a, 4)), "year ago x average growth, last 4": lambda a: pr(back(a, 4)) * mean([pr(back(a, k)) / pr(back(a, k + 4)) for k in (1, 2, 3, 4)]) if back(a, 8) in R else None,
      "last quarter x last year's step": lambda a: pr(back(a, 1)) * pr(back(a, 4)) / pr(back(a, 5)),
      "last quarter, moved half way to backlog price": lambda a: pr(back(a, 1)) + .5 * (P[back(a, 1)] - pr(back(a, 1))),
      "backlog price itself": lambda a: P[back(a, 1)]}
pm = lambda f, a: abs(f(a) / pr(a) - 1) * 100
for t, qs in (("counted 19", cnt), ("last 8", cnt[-8:]), ("2020 to 2023", cov)):
    print(f"{t}: backlog price x last ratio {mean([pm(price, a) for a in qs]):.2f}%")
    for k, f in PX.items():
        z = [a for a in qs if f(a)]; print(f"  {k:46s} {mean([pm(f, a) for a in z]):.2f}%, ours closer in {sum(pm(price, a) < pm(f, a) for a in z)} of {len(z)}")
bad = [lab(a) for a in cnt if pm(price, a) >= pm(PX["average of last four"], a)]; print("  lost to the average of the last four in:", *bad)

print("\n6. SOURCES OPENED BY THE REVIEWER: 10 documents, figures typed from them, compared with nvr.csv")
SEEN = """2026Q3 2349284 5268 10121 453.0
2025Q3 2560343 5639 9165 479.5
2026Q1 1834879 4015 10171 462.0
2025Q1 2350445 5133 10165 475.9
2025Q4 2635214 5668 8448 474.4
2024Q4 2780717 6180 9953 481.4
2024Q1 2286177 5089 11189 466.4
2023Q1 2131333 4639 10411 460.3
2020Q1 1555707 4230 9018 381.6
2020Q2 - 4296 10623 377.5
2020Q3 - 5180 12124 384.0
2019Q1 1643206 4493 9011 376.8
2019Q2 1757448 4720 9530 369.0
2019Q3 1873331 5124 9172 371.0
2019Q4 1946859 5331 8233 380.2
2018Q1 1490093 3896 9809 -
2018Q2 1750463 4611 10162 -
2018Q3 1809345 4754 9710 -
2018Q4 1954403 5186 8365 376.9
2017Q1 1247587 3256 8052 -
2017Q2 1512714 3917 8813 -
2017Q3 1633726 4158 8855 -
2017Q4 1781494 4630 8531 384.2
2016Q1 1121504 3006 7360 -
2016Q2 1361741 3581 8103 -
2016Q3 1507451 3922 7658 -
2016Q4 1718527 4419 6884 -
2015Q1 941538 2534 6867 -
2015Q2 1221111 3175 7488 -
2015Q3 1374467 3607 7139 -
2015Q4 1528084 4010 6229 -
2014Q1 799187 2211 6059 -
2014Q2 1084080 2943 6531 -
2014Q3 1185160 3236 6231 -
2014Q4 1306632 3469 5475 -"""
n = bad = 0
for l in SEEN.splitlines():
    a, *v = l.split()
    for x, d in zip(v, (R, H, B, P)):
        if x != "-": n += 1; bad += d[q(a)] != float(x)
print(f"  {n} figures compared, {bad} differ")
print("  2026Q2 = nine months less Q1 and Q3:", 6463934 - R[(2026, 1)] - R[(2026, 3)] - R[(2026, 2)], "| 2025Q2 the same way:", 7459055 - R[(2025, 1)] - R[(2025, 3)] - R[(2025, 2)],
      "| 2024Q2 + Q3 = year less Q1 and Q4:", 10292425 - sum(R[(2024, k)] for k in (1, 2, 3, 4)))
ORD = {2014: (3325, 3415, 2936, 2713), 2015: (3926, 3796, 3258, 3100), 2016: (4137, 4324, 3477, 3645), 2017: (4424, 4678, 4200, 4306), 2018: (5174, 4964, 4302, 3841), 2019: (5139, 5239, 4766, 4392)}
print("  homes roll forward 2014 to 2019, differences:", [int(B[back((y, k + 1), 1)] + o[k] - H[(y, k + 1)] - B[(y, k + 1)]) for y, o in ORD.items() for k in range(4)])

print("\n7. KB HOME'S REVENUE: when is the value itself dated in the data used? (results notice, then the quarterly or annual report)")
fst = {}
for t in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"):
    for r in g[t]["units"]["USD"]: fst[r["end"]] = min(fst.get(r["end"], day("2099-01-01")), day(r["filed"]))
z = [(OUT[a] - fst[kbend(a)]).days for a in cnt]; print("  days from that report to NVR's results: average", round(mean(z), 1), "shortest", min(z), z)

import pdfplumber
gap = []
for f in sorted(Path("data/nrc").glob("*.pdf")):
    with pdfplumber.open(f) as p: made = [p.metadata.get(k, "")[2:10] for k in ("CreationDate", "ModDate")]
    gap += [(dt.date(int(m[:4]), int(m[4:6]), int(m[6:])) - day(mine[f"{f.stem[-6:-2]}-{f.stem[-2:]}"]["release_date"])).days for m in made]
print(f"\n8. CENSUS FILES: the dates stored inside the {len(gap) // 2} PDFs (made, last changed) lie {-max(gap)} to {-min(gap)} days before the printed release date; none is later")
e18 = [a for a in cnt if a != (2015, 1)]
print("   the harder rival on its own 18 quarters: step of two years", f"{mean([mi(X['last quarter x average step of 2 years'], a) for a in e18]):.2f}%, named rival {mean([mi(g1, a) for a in e18]):.2f}%, ours {mean([mi(f2, a) for a in e18]):.2f}%")
