"""Independent rebuild and extra checks for the Tesla test. Written from frozen_choices.json; score.py is not imported.
Section 1 re-reads the counts from the notices; 2 compares revenue typed from Quartr by the reviewer; 3 dates; 4 score; 5 missing rivals (review_candidates.md); 6 robustness."""
import csv, datetime as dt, glob, html, json, pathlib, re
from statistics import mean, median
H = pathlib.Path(__file__).resolve().parent
NOT = H.parent / "f_car_registrations" / "data" / "sec" / "tesla"
load = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
day = dt.date.fromisoformat
ALL = [f"{y}Q{k}" for y in range(2013, 2027) for k in range(1, 5)]
prev = lambda q, n=1: ALL[ALL.index(q) - n]
TEST = [q for q in ALL if "2015Q1" <= q <= "2019Q4" or "2024Q1" <= q <= "2026Q3"]
LEFT_OUT = ("2016Q3", "2018Q1"); COUNT = [q for q in TEST if q not in LEFT_OUT]
S = {r["quarter"]: r for r in load("signals.csv")}
def n(q, col="deliveries"):
    v = S.get(q, {}).get(col, ""); return float(v) if v != "" else None

print("1. COUNTS, read again from the notices")
def text(f): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", open(f, encoding="utf-8", errors="replace").read())))
OLD = [r"delivers ([\d,]+) vehicles in q", r"q2 deliveries were lower than anticipated at ([\d,]+)", r"tesla delivered approximately ([\d,]+) vehicles in q", r"tesla delivered just over ([\d,]+) vehicles in q",
       r"in q\d, tesla delivered ([\d,]+) vehicles", r"q\d deliveries totaled ([\d,]+) vehicles", r"q4 deliveries grew to ([\d,]+)", r"deliveries were approximately ([\d,]+) vehicles"]
ok = bad = 0
for q in [x for x in ALL if x in S and x >= "2015"]:
    fs = [f for f in glob.glob(str(NOT / (S[q]["notice_date"] + "_*.htm"))) if re.search("ex99|exhibit99", f)]
    t = " ".join(text(f) for f in fs); g = None
    m = re.search(r"Total ([\d,]{5,}) ([\d,]{5,})", t)
    if m: g = int(m[2].replace(",", "")); p = int(m[1].replace(",", "")); same_p = p == n(q, "production")
    else:
        same_p = True
        for pat in OLD:
            m = re.search(pat, t.lower())
            if m: g = int(m[1].replace(",", "")); break
    good = g == n(q) and same_p; ok += good; bad += not good
    if not good: print("  differs or not read:", q, g, n(q))
print(f"  {ok} notices agree, {bad} do not")

print("\n2. REVENUE, read by the reviewer in Quartr (million dollars)")
SEEN = {"2015Q1": 893.320, "2015Q2": 878.090, "2015Q3": 852.555, "2015Q4": 1117.007, "2023Q2": 21268, "2023Q3": 19625, "2023Q4": 21563, "2024Q1": 17378, "2024Q2": 19878, "2024Q3": 20016, "2024Q4": 19798,
        "2025Q1": 13967, "2025Q2": 16661, "2025Q3": 21205, "2025Q4": 17693, "2026Q1": 16234, "2026Q2": 20516, "2026Q3": 20560}
P = {}
for r in load("prints.csv"): P.setdefault((r["line"], r["quarter"]), []).append((day(r["print_date"]), float(r["value"])))
for v in P.values(): v.sort()
A = {q: P["automotive", q][0][1] for q in TEST}
print("  checked", len(SEEN), "| different:", [q for q, v in SEEN.items() if P["automotive", q][0][1] != v])
X = json.load(open(H / "data/sec/tsla_facts.json"))["facts"]["us-gaap"]["Revenues"]["units"]["USD"]
xb = {r["frame"][2:]: r["val"] / 1e6 for r in X if re.fullmatch(r"CY\d{4}Q\d", r.get("frame", ""))}
tot = {q: v[0][1] for (l, q), v in P.items() if l == "total"}
print("  total revenue against data.sec.gov:", sum(q in xb for q in tot), "quarters, differing by more than 0.6 million:", [q for q in tot if q in xb and abs(tot[q] - xb[q]) > .6], "| not there one by one:", [q for q in tot if q not in xb])

print("\n3. DATES")
sub = []
for f in ("submissions.json", "tsla_sub1.json"):
    d = json.load(open(H / "data/sec" / f)); d = d["filings"]["recent"] if "filings" in d else d
    sub += [(d["acceptanceDateTime"][i][:10], d["filingDate"][i], d["items"][i], d["accessionNumber"][i]) for i in range(len(d["form"])) if d["form"][i] == "8-K" and "2.02" in d["items"][i]]
REL = {r["quarter"]: day(r["first_release"]) for r in load("dates.csv")}
gaps = {}
for q in TEST:
    acc = S[q]["source"].split()[-1]; nt = next(x for x in sub if x[3] == acc); f = REL[q].isoformat()
    gaps[q] = (REL[q] - day(max(nt[0], nt[1]))).days
    if not any(f in x[:2] for x in sub): print("  no results filing on", f, q)
    odd = [x for x in sub if day(nt[1]) < day(x[1]) < REL[q] and x[3] != acc]
    if odd: print("  another results filing between notice and release:", q, odd)
print(f"  notice filed before the release in every quarter: {min(gaps.values()) >= 5}; days: fewest {min(gaps.values())}, middle {median(gaps.values())}, most {max(gaps.values())}")

def known(line, q, by):
    v = [x for d, x in P.get((line, q), []) if d <= by]; return v[-1] if v else None
O0 = {}
for r in load("outlook.csv"): O0.setdefault(r["quarter"], []).append((r["scope"], r["basis"], float(r["value"])))
year = lambda v: [("total", "year", v)]
READ = {"T": O0, "G": {**O0, "2019Q4": year(360000)}, "G+S": {**O0, "2019Q4": year(360000), "2024Q2": year(1808581), "2024Q3": year(1808581)}}

def cars(q, how, O):
    """Company outlook for the quarter: (all, S/X, 3/Y); the last two None if not given apart."""
    if q not in O: return None
    y, k, part = int(q[:4]), int(q[5]), {}
    for scope, basis, v in O[q]:
        c = {"total": "deliveries", "sx": "sx", "m3": "m3"}[scope]
        if basis != "quarter":
            span = [1, 2, 3, 4] if basis == "year" else [1, 2] if k < 3 else [3, 4]
            left = v - sum(n(f"{y}Q{j}", c) for j in span if j < k); togo = [j for j in span if j >= k]
            v = left / len(togo) if how == "even" else left * n(f"{y-1}Q{k}", c) / sum(n(f"{y-1}Q{j}", c) for j in togo)
        if v <= 0: return None
        part[scope] = v
    if "total" in part: return part["total"], None, None
    a = part.get("sx", n(prev(q), "prod_sx")); b = part.get("m3", n(prev(q), "prod_m3")); return a + b, a, b

def length(q):
    y, k = int(q[:4]), int(q[5]); a = dt.date(y, 3 * k - 2, 1); return ((dt.date(y + 1, 1, 1) if k == 4 else dt.date(y, 3 * k + 1, 1)) - a).days

def build(q, O):
    by = REL[q] - dt.timedelta(days=5); r = [None] + [known("automotive", prev(q, i), by) for i in range(1, 7)]
    d = [n(prev(q, i)) if i else n(q) for i in range(5)]; av = lambda k: mean(r[1:k + 1])
    w = lambda i: 2 * n(prev(q, i) if i else q, "sx") + n(prev(q, i) if i else q, "m3")
    ours = {"MAIN": r[1] * d[0] / d[1], "S1": r[1] * w(0) / w(1), "S2": d[0] * sum(r[1:5]) / sum(d[1:5])}
    own = {"B1": r[4] * d[0] / d[4], "B2": ours["S2"], "B4": r[1] * (1 + (d[0] / d[1] - 1) / 2)}
    pp, p0 = n(prev(q), "production"), n(q, "production"); own["B3"] = r[1] * p0 / pp if pp and p0 else ours["MAIN"]; own["B5"] = (ours["MAIN"] + own["B1"]) / 2
    a4 = r[4] * r[1] / r[5]; half = (r[1] + r[4]) / 2; lastprod = r[1] * pp / d[1] if pp else r[1]
    plain = {"A01": r[1], "A02": r[4], "A03": half, "A04": a4, "A05": av(3), "A06": av(4), "A07": av(6), "A08": r[1] + r[4] - r[5], "A09": r[1] + (r[1] - r[5]) / 4, "A10": (r[1] + a4) / 2, "A11": r[1] * length(q) / length(prev(q)), "A12": lastprod}
    E, Z = cars(q, "even", O), cars(q, "season", O)
    f = lambda o, back: r[1] * o[0] / d[1] if o else back
    g = lambda o, back: back if not o else f(o, back) if o[1] is None else r[1] * (2 * o[1] + o[2]) / w(1)
    T = dict(plain); T.update({"A13": f(E, r[1]), "A14": f(E, half), "A15": f(E, av(4)), "A16": f(Z, r[1]), "A17": f(Z, half), "A18": f(Z, av(4)), "A19": g(E, r[1]), "A20": g(Z, r[1])})
    T["A21"] = (T["A13"] + r[1]) / 2; T["A22"] = (T["A16"] + r[1]) / 2
    N = {"W1": g(E, av(4)), "W2": g(E, half), "W3": g(Z, av(4)), "W4": g(Z, half)}
    for k, b in zip(("F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9"), ("A02", "A04", "A08", "A05", "A07", "A12", "A11", "A09", "A10")): N[k] = f(Z, plain[b])
    rpc = sum(r[1:5]) / sum(d[1:5]) if None not in d[1:5] else None
    N["P1"] = rpc * Z[0] if Z else av(4); N["P2"] = rpc * Z[0] if Z else half
    N["H1"] = (r[1] + f(Z, 0)) / 2 if Z else av(4); N["H2"] = (r[1] + f(Z, 0)) / 2 if Z else half
    N["D1"] = N["D2"] = N["D3"] = T["A18"]
    if q[:4] == "2015":
        k = int(q[5]); share = r[1] / known("total", prev(q), by); done = sum(known("total", f"2015Q{j}", by) for j in range(1, k)); dc = sum(n(f"2015Q{j}") for j in range(1, k))
        N["D1"] = 4800 / 55000 * Z[0] * share; N["D3"] = (4800 - done) / (5 - k) * share
        if k < 3: N["D2"] = (4800 - done) * Z[0] / (55000 - dc) * share
    MX = {"M1": (T["A17"] + T["A18"]) / 2, "M2": (T["A18"] + plain["A05"]) / 2}      # A05 has the smallest average miss of A03, A05, A06
    return ours, T, N, own, MX
ERR = {k: {q: tuple({m: abs(v / A[q] - 1) for m, v in grp.items()} for grp in build(q, O)) for q in TEST} for k, O in READ.items()}

def word(k, w, l8, m, h):
    if k < 12: return "too few"
    if w >= .7 * k and l8 >= 5 and m < h: return "worth building" if w - 1 >= .7 * k and l8 - 1 >= 5 else "caution (one flipped win breaks the pass)"
    return "caution" if m <= .9 * h and w >= k / 2 else "skip"
def judge(qs, read="G", groups=(1, 2), ours="MAIN", rival=None, flip=0):
    e = ERR[read]; pool = {k: mean(e[q][g][k] for q in qs) for g in groups for k in e[qs[0]][g]}
    h = rival or min(pool, key=pool.get); g = next(g for g in (1, 2, 3, 4) if h in e[qs[0]][g]); w = [e[q][0][ours] < e[q][g][h] for q in qs]
    m, hm = mean(e[q][0][ours] for q in qs), mean(e[q][g][h] for q in qs)
    return dict(h=h, m=m, hm=hm, w=sum(w) - flip, l8=sum(w[-8:]), k=len(qs), word=word(len(qs), sum(w) - flip, sum(w[-8:]) - flip, m, hm), pool=pool, wins=w)
def show(name, j): print(f"  {name:47s} {j['w']:2d} of {j['k']}, last 8: {j['l8']}, {j['m']:.2%} v {j['hm']:.2%} ({j['h']}), {1 - j['m'] / j['hm']:+.0%}: {j['word']}")

print("\n4. MAIN SCORE, rebuilt (the tester's 22 opponents, reading T)")
show("29 counted", judge(COUNT, "T", (1,))); show("all 31", judge(TEST, "T", (1,)))
for s in ("S1", "S2"): show(s, judge(COUNT, "T", (1,), s))
show("grade B, hardest shorter form", judge(COUNT, "T", (3,)))

print("\n5. MISSING RIVALS")
for rd in READ:
    j = judge(COUNT, rd); show(f"reading {rd}, 22 + natural, hardest", j); show(f"reading {rd}, tester's 22 only", judge(COUNT, rd, (1,)))
print("  reading G, every opponent under 10%, and all of the reviewer's:")
for k, v in sorted(judge(COUNT)["pool"].items(), key=lambda x: x[1]):
    if v < .10 or k[0] != "A": j = judge(COUNT, rival=k); print(f"    {k} {v:.2%}, we win {j['w']}, last 8 {j['l8']}, alone: {j['word']}")
for k in ("M1", "M2"): show("mixture " + k, judge(COUNT, rival=k))
print("  2015 by dollar outlook, miss:", {q: {k: f"{ERR['G'][q][g][k]:.1%}" for g, k in ((0, "MAIN"), (1, "A18"), (2, "D1"), (2, "D2"), (2, "D3"))} for q in COUNT if q[:4] == "2015"})
nat = judge(COUNT)["pool"]; words = {}
for k in nat:
    x = judge(COUNT, rival=k)["word"]; words[x] = words.get(x, 0) + 1
print("  word against each opponent alone, reading G:", words)

print("\n6. ROBUSTNESS (reading G, 22 + natural, hardest picked again)")
base = judge(COUNT); show("counted", base)
show("one win flipped", judge(COUNT, flip=1))
for nm, qs in (("2015 to 2019", [q for q in COUNT if q < "2020"]), ("2015 to 2017", [q for q in COUNT if q < "2018"]), ("2018 to 2019 and 2024 on", [q for q in COUNT if q >= "2018"]), ("2024 on", [q for q in COUNT if q > "2020"]), ("all 31", TEST),
               ("with Q3 2016 only", [q for q in TEST if q != "2018Q1"]), ("with Q1 2018 only", [q for q in TEST if q != "2016Q3"]), ("without Q1 2019 (one-off cut)", [q for q in COUNT if q != "2019Q1"]), ("without Q1 2015", [q for q in COUNT if q != "2015Q1"])): show(nm, judge(qs))
gn = {q: next(ERR["G"][q][g][base["h"]] for g in (1, 2) if base["h"] in ERR["G"][q][g]) - ERR["G"][q][0]["MAIN"] for q in COUNT}
best = sorted(gn, key=gn.get)[-2:]; show("without the two best " + " ".join(best), judge([q for q in COUNT if q not in best]))
show("  the same against the same opponent", judge([q for q in COUNT if q not in best], rival=base["h"]))
one = {q: judge([x for x in COUNT if x != q]) for q in COUNT}
print("  one quarter left out:", {w: [q for q in COUNT if one[q]["word"] == w] if w != "caution" else sum(x["word"] == w for x in one.values()) for w in {x["word"] for x in one.values()}}, "wins", min(x["w"] for x in one.values()), "to", max(x["w"] for x in one.values()))
has = [q for q in COUNT if q in READ["G"]]; show("quarters with a company number", judge(has)); show("quarters without", judge([q for q in COUNT if q not in has]))
g = list(gn.values()); m = mean(g); se = (sum((x - m) ** 2 for x in g) / (len(g) - 1) / len(g)) ** .5; print(f"  mean gain {m:.2%} points, standard error {se:.2%}")
show("grade B", judge(COUNT, groups=(3,))); show("grade B, 2018 to 2019 and 2024 on", judge([q for q in COUNT if q >= "2018"], groups=(3,)))
ch = [(A[q] / known("automotive", prev(q), REL[q] - dt.timedelta(days=5)) - 1, n(q) / n(prev(q)) - 1) for q in COUNT]
mx, my = mean(x for x, _ in ch), mean(y for _, y in ch); cv = sum((x - mx) * (y - my) for x, y in ch); print(f"  bookkeeping: the change in the count explains {cv**2 / sum((x-mx)**2 for x,_ in ch) / sum((y-my)**2 for _,y in ch):.0%} of the change in car revenue; direction right {sum((x>0)==(y>0) for x,y in ch)} of {len(ch)}")
print("  thin spots: hardest and the next ones, with one win flipped:", {k: judge(COUNT, rival=k, flip=1)["word"] + f" {judge(COUNT, rival=k, flip=1)['w']}/29" for k in ("W3", "W4", "D2", "A18", "A17")}, "| reading G+S:", judge(COUNT, "G+S", flip=1)["word"])
rev = {"2015Q2": 10045, "2015Q3": 11532, "2015Q4": 11603, "2016Q1": 17478}     # last quarter's count as corrected in the results letters
fix = {q: abs(ERR["G"][q][0]["MAIN"] - abs(known("automotive", prev(q), REL[q] - dt.timedelta(days=5)) * n(q) / c / A[q] - 1)) for q, c in rev.items()}
print("  corrected counts as the base: our miss moves by at most", f"{max(fix.values()):.2%} points;", "wins changed:", [q for q, c in rev.items() if (abs(known("automotive", prev(q), REL[q] - dt.timedelta(days=5)) * n(q) / c / A[q] - 1) < gn[q] + ERR["G"][q][0]["MAIN"]) != (gn[q] > 0)])
ng = {"2014Q4": 890.396 + 138.973, "2015Q1": 893.320 + 163.676, "2015Q2": 878.090 + 242.147, "2015Q3": 852.555 + 307.048, "2015Q4": 1117.007 + 532.646}
print("  2015 with revenue put off by buy-back promises added back (information only), our miss:", {q: f"{ng[prev(q)] * n(q) / n(prev(q)) / ng[q] - 1:+.1%}" for q in list(ng)[1:]})
rows = [f"    {q} {ERR['G'][q][0]['MAIN']:6.1%} {ERR['G'][q][1]['A18']:6.1%} {gn[q] + ERR['G'][q][0]['MAIN']:6.1%}" for q in COUNT]
print("  miss by quarter: ours, A18, hardest", *rows, sep="\n")
