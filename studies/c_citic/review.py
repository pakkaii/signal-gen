"""Independent review, 28 December 2026. Own code, written from frozen_choices.json, not copied from score.py.
Rebuilds the turnover sums from the saved day pages, the 44 forecasts, all named rivals, and adds harder ones.
Everything here comes after the first score. Run from this folder: ../../.venv/Scripts/python -X utf8 review.py > out_review.txt"""
import csv, datetime as dt, glob, json, re, statistics as st, subprocess
rd = lambda n: list(csv.DictReader(open(n, encoding="utf-8")))
num = lambda s: float(re.sub(r"[^\d.]", "", s) or 0)
def back(q, n=1):
    y, k = int(q[:4]), int(q[5]) - n
    while k < 1: y, k = y - 1, k + 4
    return f"{y}Q{k}"
OUT = dict(re.findall(r'"(\d{4}Q\d)": "(\d{4}-\d\d-\d\d)"', open("score.py", encoding="utf-8").read()))
QS = list(OUT); CUT = {q: str(dt.date.fromisoformat(v) - dt.timedelta(5)) for q, v in OUT.items()}

print("1. TURNOVER FROM THE SAVED DAY PAGES (own reader)")
DAY, old, dup = {}, 0, {}
for f in sorted(glob.glob("data/days/*.json") + glob.glob("../c_china_galaxy/data/days/*.json")):
    ask = dt.datetime.strptime(re.search(r"(\d{8})\.json", f)[1], "%Y%m%d").date()
    R = json.load(open(f, encoding="utf-8"))["data"]
    lab = {re.sub(r"\W+", " ", re.sub("<.*?>", " ", r["td"][0][0])).strip().lower(): r["td"] for r in R}
    for ex, j, nm in (("sh", 2, "Shanghai"), ("sz", 3, "Shenzhen")):
        h = R[0]["td"][j][0]; assert nm in h and R[1]["td"][j][0] == "A Share"
        if dt.datetime.strptime(re.search(r"\d\d/\d\d/\d{4}", h)[0], "%d/%m/%Y").date() != ask: old += 1; continue
        a = lab["total turnover mil dollars"][j][0]; assert "RMB" in a
        DAY.setdefault(ask, {})[ex] = [num(x) for x in (a, lab["total market capitalisation bil dollars"][j][0], lab["total turnover mil shares"][j][0])]
        dup.setdefault((ex, a), []).append(str(ask))
Qd = lambda d: f"{d.year}Q{(d.month + 2) // 3}"
part = [str(d) for d, v in DAY.items() if len(v) < 2 or min(v["sh"] + v["sz"]) <= 0]
T, C, V, ND = {}, {}, {}, {}
for d, v in DAY.items():
    q = Qd(d); T[q] = T.get(q, 0) + v["sh"][0] + v["sz"][0]; V[q] = V.get(q, 0) + v["sh"][2] + v["sz"][2]
    C.setdefault(q, []).append(v["sh"][1] + v["sz"][1]); ND[q] = ND.get(q, 0) + 1
C = {q: st.mean(v) for q, v in C.items()}
TQ = {r["quarter"]: r for r in rd("turnover_quarters.csv")}
g = lambda q, *k: sum(float(TQ[q][x]) for x in k)
print(f"days with own date {len(DAY)}, pages of a closed exchange {old}, days lacking a figure {part}, same figure on two dates {[v for v in dup.values() if len(v) > 1]}")
print(f"quarters {len(T)}; not the same quarters as published: {sorted(set(T) ^ set(TQ))}")
print(f"largest gap to the published totals: turnover {max(abs(T[q] / g(q, 'sh_a_sum', 'sz_a_sum') - 1) for q in TQ):.7%}, market value {max(abs(C[q] / g(q, 'sh_cap_mean', 'sz_cap_mean') - 1) for q in TQ):.7%},"
      f" shares {max(abs(V[q] / g(q, 'sh_vol_sum', 'sz_vol_sum') - 1) for q in TQ):.7%}; day counts differ {[q for q in TQ if ND[q] != int(TQ[q]['open_days'])]}")
for q in ("2011Q4", "2015Q2", "2019Q1", "2024Q4"): print("  ", q, "turnover, million yuan:", round(T[q]), "| days", ND[q])
from trading_days import open_days, quarter_range                 # days of quarters whose pages were not fetched
for y in range(2010, 2027):
    for n in "1234": ND.setdefault(f"{y}Q{n}", len(open_days(f"{y}Q{n}")))

B = {}
for r in rd("prints.csv"): B.setdefault((r["kind"], r["period"]), []).append((r["printed"], float(r["value"]), r["how"], r["document"]))
for v in B.values(): v.sort(key=lambda z: z[0])
def at(k, p, c):
    v = [x[1] for x in B.get((k, p), []) if x[0] <= c]; return v[-1] if v else None
sub = lambda a, b: None if a is None or b is None else a - b
def qv(k, q, c):
    y = q[:4]; z = lambda p: at(k, y + p, c)
    if q[5] == "1": return z("Q1")
    if q[5] == "2": return sub(z("H1"), z("Q1"))
    if q[5] == "3": return z("Q3") if z("Q3") is not None else sub(z("M9"), z("H1"))
    return sub(z("FY"), z("M9"))
def first(p): return B[("net", p)][0][1] if ("net", p) in B else None
ACT = {}
for q in QS:
    y, n = q[:4], q[5]
    ACT[q] = first(y + "Q1") if n == "1" else first(y + "H1") - first(y + "Q1") if n == "2" else first(y + "FY") - first(y + "M9") if n == "4" \
        else first(y + "Q3") or first(y + "M9") - first(y + "H1")
FIRST13 = ACT["2013Q4"]
ACT["2013Q4"] = first("2013FY") - B[("net", "2013M9")][-1][1]       # frozen rule on a reprinted shorter total
F = {q: {i: qv("net", back(q, i), CUT[q]) for i in range(1, 9)} for q in QS}
MAIN = {q: F[q][1] * T[q] / T[back(q)] for q in QS}
S2 = {q: (MAIN[q] + F[q][1]) / 2 for q in QS}

# ---- named rivals
TAG = (("", 0, 0), (" +days", 1, 0), (" +price", 0, 1), (" +days+price", 1, 1)); KA = (3, 4, 6, 8)
def base(q, nm, d, p):
    f = F[q]; h = lambda ix: [i for i in ix if f[i] is not None]
    if nm.startswith("avg"): ix = h(range(1, int(nm[3:]) + 1))
    elif nm.startswith("ya_"): ix = h(range(1, int(nm[6:]) + 1)); 
    else:
        ix = {"last": [1], "year_ago": [4], "mean": [1, 4], "season": [1, 4, 5]}[nm]
        if len(h(ix)) < len(ix): ix, nm = [1], "last"
    ya = nm.startswith("ya_") and f[4] is not None
    p = p and back(q, 0) in C and all(back(q, i) in C for i in set(ix) | ({4} if ya else set()))
    k = lambda x: (ND[x] if d else 1) * (C[x] if p else 1)
    v = lambda i: f[i] / k(back(q, i))
    r = v(1) * v(4) / v(5) if nm == "season" else (v(4) + st.mean(map(v, ix))) / 2 if ya else st.mean(map(v, ix))
    return r * k(q)
BN = ["last", "year_ago", "mean", "season"] + [f"avg{k}" for k in KA] + [f"ya_avg{k}" for k in KA]
RIV = {n + t: {q: base(q, n, d, p) for q in QS} for t, d, p in TAG for n in BN}
MON = {r["month"]: r for r in rd("notices.csv")}
def nq(q, c):
    m = [MON.get(f"{q[:4]}-{3 * int(q[5]) - i:02d}") for i in (2, 1, 0)]
    if not all(m) or any(r["printed"] > c for r in m): return None
    return [sum(float(r[k]) for r in m) for k in ("revenue", "net_profit", "revenue_all")] + [[r["companies"] for r in m]]
def early(q):
    c, L, Y, e = CUT[q], F[q][1], F[q][4], {}
    n = [nq(back(q, i), c) if i else nq(q, c) for i in range(5)]
    R, P = ([qv(k, back(q, i) if i else q, c) for i in range(5)] for k in ("rev", "np"))
    rat = lambda a, b: a / b if a and b and a > 0 and b > 0 else None
    def add(k, b, r):
        if b and r: e[k] = b * r
    half = lambda k, a, b: e.update({k: (a + b) / 2}) if a and b else None
    if n[0]:
        if n[1]: add("N1", L, rat(n[0][0], n[1][0])); add("N5", L, rat(n[0][1], n[1][1])); n[0][3] == n[1][3] and add("M1", L, rat(n[0][2], n[1][2]))
        if n[4]: add("N2", Y, rat(n[0][0], n[4][0])); n[0][3] == n[4][3] and add("M2", Y, rat(n[0][2], n[4][2]))
    add("R1", L, rat(R[0], R[1])); add("R2", Y, rat(R[0], R[4])); add("P1", L, rat(P[0], P[1])); add("P2", Y, rat(P[0], P[4]))
    for k, S in (("N6", [x and x[0] for x in n]), ("R6", R)):
        z = [(F[q][i], S[i]) for i in range(1, 5) if F[q][i] and S[i] and S[i] > 0]
        if z and S[0] and S[0] > 0: e[k] = S[0] * sum(a for a, _ in z) / sum(b for _, b in z)
    E = e.get
    half("N3", E("N1"), E("N2")); half("N4", E("N1"), L); half("M4", E("M1"), L); half("R3", E("R1"), E("R2")); half("R4", E("R1"), L)
    for k, o in (("X1", ("R1", "N1", "P1")), ("X2", ("R2", "N2", "P2")), ("X5", ("R6", "N6"))):
        z = next((e[j] for j in o if j in e), None)
        if z: e[k] = z
    half("X3", E("X1"), E("X2")); half("X4", E("X1"), L)
    for k in KA:
        half(f"X1h{k}", E("X1"), base(q, f"avg{k}", 0, 0)); half(f"X2h{k}", E("X2"), base(q, f"avg{k}", 0, 0))
    return e
E = {q: early(q) for q in QS}
EK = ["N1", "N2", "N3", "N4", "N5", "N6", "M1", "M2", "M4", "R1", "R2", "R3", "R4", "R6", "P1", "P2", "X1", "X2", "X3", "X4", "X5"]
for k in EK + [f"X{j}h{a}" for j in "12" for a in KA]:
    for b in BN:
        for t in ("", " +days+price"): RIV[f"{k} else {b}{t}"] = {q: E[q].get(k, RIV[b + t][q]) for q in QS}

AV = st.mean(ACT.values())
own = lambda S, q: abs(S[q] - ACT[q]) / ACT[q]
avq = lambda S, q: abs(S[q] - ACT[q]) / AV
WAYS = (("of itself", own), ("of average", avq))
m = lambda S, f, qs=QS: sum(f(S, q) for q in qs) / len(qs)
top = lambda P, f, qs=QS: sorted(P, key=lambda n: m(P[n], f, qs))
def word(w, n, w8, a, r):
    return "too few" if n < 12 else "worth building" if w >= .7 * n and w8 >= 5 and a < r else "caution" if a <= .9 * r and w >= n / 2 else "skip"
def duel(S, R, f, qs=QS):
    w = [q for q in qs if f(S, q) < f(R, q)]; w8 = sum(q in QS[-8:] for q in w); a, r = m(S, f, qs), m(R, f, qs)
    return f"{len(w):2d} of {len(qs)}, last 8 {w8}, {a:.2%} against {r:.2%} -> {word(len(w), len(qs), w8, a, r)}"
def both(S, P, qs=QS):
    for t, f in WAYS: h = top(P, f, qs)[0]; print(f"   {t:10s} [{h}] {duel(S, P[h], f, qs)}")

print("\n2. SCORE REBUILT:", len(RIV), "named rivals")
both(MAIN, RIV)
rec = {}
for l in open("out_first.txt", encoding="utf-8"):
    if re.match(r"\d{4}Q\d 20", l) and l.split()[0] not in rec: x = l.split(); rec[x[0]] = (float(x[2]), float(x[3]), float(x[5]))
print("   quarters where reported, ours or 'last +price' differ from out_first.txt by more than 0.1:",
      [q for q in QS if max(abs(a - b) for a, b in zip(rec[q], (ACT[q], MAIN[q], RIV["last +price"][q]))) > .1])
for t, f in WAYS: print(f"   {t}: hardest five", [(n, f"{m(RIV[n], f):.1%}") for n in top(RIV, f)[:5]])

print("\n3. DATES OF INPUTS")
for q in QS:
    assert CUT[q] > str(quarter_range(q)[1]), q
print("   every forecast day is after the last trading day; fewest days between:", min((dt.date.fromisoformat(CUT[q]) - quarter_range(q)[1]).days for q in QS))
moved = {}
for (k, p), v in B.items():
    for x in v:
        u = re.search(r"/sehk/(\d{4})/(\d\d)(\d\d)/", x[3])
        if u and "-".join(u.groups()) != x[0]: moved.setdefault(k, []).append(p)
print("   figures dated earlier than the Hong Kong paper they were read in:", moved)
bad = [r["month"] for r in rd("notices.csv") if "-".join(re.search(r"/sehk/(\d{4})/(\d\d)(\d\d)/", r["document"]).groups()) != r["printed"]]
print("   monthly notices whose date is not the date of the paper:", bad)
H = [q for q in QS if q[5] == "3" and q < "2020"]
print("   without the third quarters 2012-2019 (their 'last quarter' was read in the October paper):"); both(MAIN, RIV, [q for q in QS if q not in H])
print("   first half's profit, October paper less July notice:", " ".join(f"{y} {[x[1] for x in B[('np', f'{y}H1')] if 'nine' in x[2]][0] / [x[1] for x in B[('np', f'{y}H1')] if 'early' in x[2]][0] - 1:+.2%}" for y in range(2012, 2020)))
sv = ACT["2013Q4"]; ACT["2013Q4"] = FIRST13; print(f"   2013Q4 from first prints ({FIRST13:.1f} instead of {sv:.1f}):"); both(MAIN, RIV); ACT["2013Q4"] = sv

B[("np", "2024H1")] = [("2024-08-28", 10569.764, "", "")]; n0 = qv("np", "2024Q4", CUT["2024Q4"]); n1 = qv("np", "2024Q3", CUT["2024Q4"])
print(f"   profit of the first half of 2024 (10,569.764, report page 107) is missing in prints.csv; with it guess P1 for 2024Q4 exists: {F['2024Q4'][1] * n0 / n1:.0f}, reported {ACT['2024Q4']:.0f}")
K = {n: dict(v) for n, v in RIV.items()}
for n in K:
    if n.startswith("P1 else"): K[n]["2024Q4"] = F["2024Q4"][1] * n0 / n1
both(MAIN, K); del B[("np", "2024H1")]
sv = B[("net", "2017FY")][:]; B[("net", "2017FY")] = [(a, 8045.229, c, d) for a, b, c, d in sv]
print(f"   year 2017 from its own report, page 117: 8,045.229; fourth quarter {first('2017FY') - first('2017M9'):.3f} instead of {ACT['2017Q4']:.3f}"); B[("net", "2017FY")] = sv
txt, hit, no = {}, 0, []
for (k, p), v in B.items():
    if k != "net": continue
    for x in v:
        u = next((r["name"] for r in rd("documents.csv") if r["url"] == x[3]), None)
        if not u or "nine months less" in x[2]: continue
        if u not in txt: txt[u] = subprocess.run(["pdftotext", "-raw", "-enc", "UTF-8", f"data/docs/{u}.pdf", "-"], capture_output=True).stdout.decode("utf-8", "replace")
        n = [w for w in re.findall(r"\d[\d,]*\.\d\d", txt[u]) if abs(num(w) / 1e6 - x[1]) < .0006]
        if n: hit += 1
        else: no.append((p, u))
print(f"   fee figures found to the last digit in the saved Hong Kong paper they name: {hit}; not found by program: {no}")

print("\n4. HARDER RIVALS, all named after the score")
NEW = {}
allb = [n for n in RIV if " else " not in n]
for a in allb:
    for k in EK: NEW[f"half {k} half ({a}), else {a}"] = {q: (E[q].get(k, RIV[a][q]) + RIV[a][q]) / 2 for q in QS}
for i, a in enumerate(allb):
    for b in allb[i + 1:]: NEW[f"half ({a}) half ({b})"] = {q: (RIV[a][q] + RIV[b][q]) / 2 for q in QS}
NEW["last x price change squared"] = {q: F[q][1] * (C[q] / C[back(q)]) ** 2 if back(q) in C else F[q][1] for q in QS}
print("   ", len(NEW), "mixes: company notice or a plain guess, half and half with each plain guess")
for t, f in WAYS:
    for n in top(NEW, f)[:4]: print(f"   {t:10s} {n:50s} {duel(MAIN, NEW[n], f)}")
Nn = {n: v for n, v in NEW.items() if any(n.startswith(f"half {k} ") for k in EK)}
print("   the brief's own list only: half company notice with half of an average, else that average")
Bf = {n: v for n, v in Nn.items() if "half (avg" in n and n.startswith(("half P", "half R", "half X"))}; both(MAIN, Bf)
sis = "half P2 half (avg3 +price), else avg3 +price"; print("   the sister test's mix:", sis)
for t, f in WAYS: print(f"   {t:10s} {duel(MAIN, NEW[sis], f)}")
EM = {r["quarter"]: r for r in rd("../c_china_galaxy/data/review_eastmoney.csv")}
em = {q: F[q][1] * float(EM[q]["revenue"]) / float(EM[back(q)]["revenue"]) for q in QS if q in EM and back(q) in EM and EM[q]["filed"] <= CUT[q]}
hv = list(em); print("   East Money's report in print five days before, quarters:", hv)
if hv:
    for t, f in WAYS: print(f"   {t:10s} those quarters alone: {duel(MAIN, em, f, hv)}")
    for b in ("last +price", "avg3 +price", "mean +days+price"):
        Z = {q: em.get(q, RIV[b][q]) for q in QS}
        for t, f in WAYS: print(f"   {t:10s} East Money, else {b}: {duel(MAIN, Z, f)}")

for t, f in WAYS: print(f"   {t}: mixes harder than every named rival: {sum(m(v, f) < min(m(x, f) for x in RIV.values()) for v in NEW.values())}; words of ours against each of them:",
                        {w: [duel(MAIN, v, f).split('-> ')[1] for v in NEW.values() if m(v, f) < min(m(x, f) for x in RIV.values())].count(w) for w in ("skip", "caution", "worth building")})

print("\n5. HOW FIRM IS 'SKIP'?")
for t, f in WAYS:
    P = [n for n in top(RIV, f)[:60]]
    w = [duel(MAIN, RIV[n], f).split('-> ')[1] for n in P]
    print(f"   {t}: rivals to strike out, hardest first, before the word moves: {next((i for i, x in enumerate(w) if x != 'skip'), None)}", "| against", P[next((i for i, x in enumerate(w) if x != 'skip'), 0)])
nonot = {n: RIV[n] for n in allb}
print("   no company notice at all:"); both(MAIN, nonot)
print("   no company notice and no price:"); both(MAIN, {n: v for n, v in nonot.items() if "price" not in n})
for t, f in WAYS:
    r = {x: (lambda qs: duel(MAIN, RIV[top(RIV, f, qs)[0]], f, qs).split("-> ")[1])([q for q in QS if q != x]) for x in QS}
    print(f"   {t}: leaving out one quarter lifts it to caution:", [x for x in QS if r[x] == "caution"], "| worth building:", [x for x in QS if r[x] == "worth building"])

print("\n6. THE SIDE VERSION: half our formula, half last quarter")
both(S2, RIV); print("   against every rival above and the mixes:"); A2 = {**RIV, **NEW}; both(S2, A2)
if hv:
    print("   on East Money's quarters:"); [print(f"   {t:10s} {duel(S2, em, f, hv)}") for t, f in WAYS]
print("   by years, against the hardest of each:")
for a, b in (("2011", "2016Q9"), ("2017", "2019Q9"), ("2024", "2026Q9")):
    qs = [q for q in QS if a <= q <= b]; print("  ", a, len(qs)); both(S2, A2, qs)
print("   other shares of our formula (rest last quarter):", " ".join(f"{int(w * 100)}%: {m({q: w * MAIN[q] + (1 - w) * F[q][1] for q in QS}, own):.1%}/{m({q: w * MAIN[q] + (1 - w) * F[q][1] for q in QS}, avq):.1%}" for w in (0, .25, .4, .5, .6, .75, 1)))
for t, f in WAYS:
    r = [(lambda qs: duel(S2, A2[top(A2, f, qs)[0]], f, qs).split("-> ")[1])([q for q in QS if q != x]) for x in QS]
    print(f"   {t}: leaving out one quarter, against everything:", {w: r.count(w) for w in set(r)})
