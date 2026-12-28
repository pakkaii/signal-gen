"""Independent review, 28 December 2026. Own code, written from frozen_choices.json and frozen_amendment.json.
Rebuilds turnover from the saved day pages, the score, and rivals nobody named. Everything here comes after the score.
Run from this folder; output is out_review.txt."""
import csv, datetime as dt, glob, itertools, json, re, statistics as st
D = dt.date
def rd(n): return list(csv.DictReader(open(n, encoding="utf-8")))
def num(s):
    s = re.sub(r"[^\d.]", "", s); return float(s) if s else None
def back(q, n=1):
    y, k = int(q[:4]), int(q[5]) - n
    while k < 1: y, k = y - 1, k + 4
    return f"{y}Q{k}"
# ---------------------------------------------------------------- 1. turnover from the day pages
DAY, stale, seen = {}, 0, {}
for f in sorted(glob.glob("data/days/*.json")):
    asked = dt.datetime.strptime(re.search(r"(\d{8})\.json", f)[1], "%Y%m%d").date()
    R = json.load(open(f, encoding="utf-8"))["data"]
    head = [c[0] for c in R[0]["td"]]
    lab = {re.sub(r"\W+", " ", re.sub("<.*?>", " ", r["td"][0][0])).strip().lower(): r["td"] for r in R}
    for ex, j, nm in (("sh", 2, "Shanghai"), ("sz", 3, "Shenzhen")):
        assert nm in head[j] and lab["no of listed companies"] and R[1]["td"][j][0] == "A Share"
        own = dt.datetime.strptime(re.search(r"\d\d/\d\d/\d{4}", head[j])[0], "%d/%m/%Y").date()
        if own != asked: stale += 1; continue
        t, c = num(lab["total turnover mil dollars"][j][0]), num(lab["total market capitalisation bil dollars"][j][0])
        assert "RMB" in lab["total turnover mil dollars"][j][0]
        DAY.setdefault(asked, {})[ex] = (t, c)
        seen.setdefault((ex, t), []).append(asked)
print("pages with an older own date (closed day):", stale, "| days with own figures:", len(DAY),
      "| days lacking one exchange:", [str(d) for d, v in DAY.items() if len(v) < 2 or None in v["sh"] + v["sz"]])
print("same turnover on two dates:", [(k[0], [str(x) for x in v]) for k, v in seen.items() if len(v) > 1])
T, CAP, END, ND = {}, {}, {}, {}
for d in sorted(DAY):
    q = f"{d.year}Q{(d.month + 2) // 3}"
    T[q] = T.get(q, 0) + DAY[d]["sh"][0] + DAY[d]["sz"][0]
    CAP.setdefault(q, []).append(DAY[d]["sh"][1] + DAY[d]["sz"][1]); ND[q] = ND.get(q, 0) + 1
from trading_days import open_days                          # only for 2016 and 2023, whose pages were not needed
for y in ("2016", "2022", "2023"):
    for i in "1234": ND.setdefault(f"{y}Q{i}", len(open_days(f"{y}Q{i}")))
END = {q: v[-1] for q, v in CAP.items()}; CAP = {q: sum(v) / len(v) for q, v in CAP.items()}
tq = {r["quarter"]: r for r in rd("turnover_quarters.csv")}
print("quarters:", len(T), "| largest gap to turnover_quarters.csv:", f"{max(abs(T[q] / (float(r['sh_a_sum']) + float(r['sz_a_sum'])) - 1) for q, r in tq.items()):.6%}",
      "| market value:", f"{max(abs(CAP[q] / (float(r['sh_cap_mean']) + float(r['sz_cap_mean'])) - 1) for q, r in tq.items()):.6%}",
      "| day counts differ:", [q for q in tq if ND[q] != int(tq[q]["open_days"])])
# ---------------------------------------------------------------- 2. figures
OUT = dict(re.findall(r'"(\d{4}Q\d)": "(\d{4}-\d\d-\d\d)"', open("score.py", encoding="utf-8").read()))
QS = list(OUT); CUT = {q: str(D.fromisoformat(v) - dt.timedelta(5)) for q, v in OUT.items()}
def book(name, kind="net"):
    b = {}
    for r in rd(name):
        if r["kind"] == kind: b.setdefault(r["period"], []).append((r["printed"], float(r["value"])))
    return {k: sorted(v) for k, v in b.items()}
G, C, CG = book("prints.csv"), book("citic.csv"), book("citic.csv", "gross")
def at(b, p, cut):
    v = [x for d, x in b.get(p, []) if d <= cut]; return v[-1] if v else None
def one(q, cut, b=G):
    y, n = q[:4], q[5]; g = lambda k: at(b, y + k, cut)
    m = lambda a, c: None if a is None or c is None else a - c
    if n == "1": return g("Q1")
    if n == "2": return m(g("H1") if g("H1") else m(g("M9"), g("Q3")), g("Q1"))
    if n == "3": return g("Q3") or m(g("M9"), g("H1"))
    return m(g("FY"), g("M9"))
ACT = {q: (G["2018H1"][0][1] - G["2018Q1"][-1][1]) if q == "2018Q2" else one(q, OUT[q]) for q in QS}
bad = [q for q in QS if OUT[q] not in [d for p in ({"1": ["Q1"], "2": ["H1"], "3": ["M9"], "4": ["FY"]}[q[5]]) for d, _ in G[q[:4] + p]]]
print("result dates without a document of that date:", bad)
F = {q: {i: one(back(q, i), CUT[q]) for i in range(1, 10)} for q in QS}
MAIN = {q: F[q][1] * T[q] / T[back(q)] for q in QS}
miss = lambda S, q: abs(S[q] / ACT[q] - 1)
missf = lambda S, q: abs(S[q] - ACT[q]) / PER                                # share of the average period
PER = sum(ACT.values()) / len(ACT)
# ---------------------------------------------------------------- 3. named bases, and the unnamed ones
def k(q, days, price, cap=CAP): return (ND[q] if days else 1) * (cap[q] if price else 1)
TAGS = (("", 0, 0), (" +days", 1, 0), (" +price", 0, 1), (" +days+price", 1, 1))
RIV, NEW = {}, {}
def put(where, name, fn):
    s = {q: fn(q) for q in QS}
    if None not in s.values(): where[name] = s
def scaled(q, idx, d, p, cap=CAP, w=None):
    idx = [i for i in idx if F[q][i] is not None]
    p = p and all(back(q, i) in cap for i in idx); d = d and all(back(q, i) in ND for i in idx)
    return st.mean(F[q][i] / k(back(q, i), d, p, cap) for i in idx) * k(q, d, p, cap)
for t, d, p in TAGS:
    for nm, idx in (("last", [1]), ("year_ago", [4]), ("mean", [1, 4]), ("avg3", [1, 2, 3]), ("avg4", [1, 2, 3, 4]), ("avg6", range(1, 7))):
        put(RIV, nm + t, lambda q: scaled(q, idx if F[q][4] is not None or nm not in ("year_ago", "mean") else [1], d, p))
    for nm, idx in (("avg2", [1, 2]), ("avg5", range(1, 6)), ("avg8", range(1, 9))):
        put(NEW, nm + t, lambda q: scaled(q, idx, d, p))
# notices
N = {r["month"]: r for r in rd("notices.csv")}; PN = {r["quarter"]: r for r in rd("profit_notices.csv")}
def nq(q, cut, f="revenue"):
    m = [N.get(f"{q[:4]}-{3 * int(q[5]) - i:02d}") for i in (2, 1, 0)]
    return sum(float(r[f]) for r in m) if all(m) and all(r["printed"] <= cut for r in m) else None
def early(q):
    c, L, Y, e = CUT[q], F[q][1], F[q][4], {}
    a, b, y = nq(q, c), nq(back(q), c), nq(back(q, 4), c)
    if a and b: e["N1"] = L * a / b; e["N4"] = (e["N1"] + L) / 2
    if a and y and Y: e["N2"] = Y * a / y
    if "N1" in e and "N2" in e: e["N3"] = (e["N1"] + e["N2"]) / 2
    if q in PN and PN[q]["printed"] <= c and Y: e["NP"] = Y * (1 + float(PN[q]["growth"]))
    # CITIC
    y0, n, y1 = q[:4], q[5], str(int(q[:4]) - 1); g = lambda p, bk=C: at(bk, p, c)
    if n in "13":
        u, v = g(y0 + "Q" + n), g(y1 + "Q" + n)
        if u and v and Y: e["C1"] = Y * u / v
        elif n == "3" and None not in (z := (g(y0 + "M9"), g(y1 + "M9"), at(G, y1 + "M9", c), at(G, y0 + "H1", c))): e["C1"] = z[2] * z[0] / z[1] - z[3]
    else:
        t, s = ("H1", "Q1") if n == "2" else ("FY", "M9")
        z = (g(y0 + t, CG), g(y1 + t, CG), at(G, y1 + t, c), at(G, y0 + s, c))
        if None not in z: e["C1"] = z[2] * z[0] / z[1] - z[3]
    def cit(p):
        yy, m = p[:4], p[5]; r = None
        for w in range(int(yy), int(yy) - 3, -1):
            z = (g(f"{w}M9"), g(f"{w}Q3"), g(f"{w}H1", CG))
            if None not in z: r = (z[0] - z[1]) / z[2]; break
        if m in "13": return g(yy + "Q" + m)
        z = (g(yy + "H1", CG), g(yy + "Q1")) if m == "2" else (g(yy + "FY", CG), g(yy + "M9"))
        return None if None in z or not r else z[0] * r - z[1]
    u, v = cit(q), cit(back(q))
    if u and v: e["C2"] = L * u / v
    elif n == "2":
        z = [g(y0 + "H1", CG), g(y1 + "FY", CG), g(y1 + "H1", CG)] + [at(G, x, c) for x in (y1 + "FY", y1 + "H1", y0 + "Q1")]
        if None not in z: e["C2"] = (z[3] - z[4]) * z[0] / (z[1] - z[2]) - z[5]
    if "C1" in e and "C2" in e: e["C3"] = (e["C1"] + e["C2"]) / 2
    return e
E = {q: early(q) for q in QS}
B = lambda n: RIV.get(n) or NEW.get(n)
for e in ("N1", "N2", "N3", "N4", "NP", "C1", "C2", "C3"):
    for fb in ("last", "mean", "avg4"):
        for t in ("", " +days+price"): put(RIV, f"{e} else {fb}{t}", lambda q: E[q].get(e, B(fb + t)[q]))
    for fb in ("last +price", "mean +price", "avg2 +price", "avg3 +price", "avg4 +price", "avg3", "avg3 +days+price"):
        put(NEW, f"{e} else {fb}", lambda q: E[q].get(e, B(fb)[q]))
        put(NEW, f"half {e} half ({fb}), else {fb}", lambda q: (E[q].get(e, B(fb)[q]) + B(fb)[q]) / 2)
# mixes: half year ago (or last) with half of each average
for t, _, _ in TAGS:
    for a in ("avg3", "avg4", "avg6", "avg8"):
        for h in ("year_ago", "last"): put(NEW, f"half {h} half {a}{t}", lambda q: (B(h + t)[q] + B(a + t)[q]) / 2)
# falling fee trend: last quarter with price x the average yearly drift held over what is in print
def drift(q, base, idx):
    r = [F[q][i] / CAP[back(q, i)] if F[q][i] and back(q, i) in CAP else None for i in range(1, 9)]
    n = [i for i in range(4) if r[i] and r[i + 4]]
    return base[q] * (st.mean(r[i] / r[i + 4] for i in n) ** (idx / 4) if n else 1)
put(NEW, "avg3 +price, with fee trend", lambda q: drift(q, B("avg3 +price"), 2))
put(NEW, "last +price, with fee trend", lambda q: drift(q, B("last +price"), 1))
for i, nm in (([1], "last"), ([1, 2, 3], "avg3"), ([1, 2, 3, 4], "avg4")):      # last day's market value instead of the mean
    put(NEW, nm + " +price at quarter end", lambda q: scaled(q, i, 0, 1, END))
def grade(w, n, w8, m, r): return "worth building" if w >= .7 * n and w8 >= 5 and m < r else "caution" if m <= .9 * r and w >= n / 2 else "skip"
def duel(S, R, qs=QS, f=miss):
    w = [q for q in qs if f(S, q) < f(R, q)]; m, r = (sum(f(X, q) for q in qs) / len(qs) for X in (S, R))
    w8 = sum(q in QS[-8:] for q in w)
    return f"{len(w):2d} of {len(qs)}, last 8 {w8}, {m:.2%} against {r:.2%}  {grade(len(w), len(qs), w8, m, r)}"
def top(P, qs=QS, f=miss): return sorted(P, key=lambda n: sum(f(P[n], q) for q in qs))
ALL = {**RIV, **NEW}
print("\nmain against the recorded rival:", duel(MAIN, RIV["avg3 +price"]))
print("hardest of the named ones rebuilt here:", top(RIV)[:6])
print("as a share of the average quarter: hardest", (h := top(RIV, f=missf)[0]), duel(MAIN, RIV[h], f=missf))
print("\nRIVALS NOBODY NAMED:", len(NEW))
for n in top(NEW)[:22]: print(f"  {n:46s}", duel(MAIN, NEW[n]))
print("  -- the unnamed averages, trends and quarter-end prices by themselves")
for n in [n for n in top(NEW) if "half" not in n and "else" not in n][:6]: print(f"  {n:46s}", duel(MAIN, NEW[n]))
print("  -- by share of the average quarter")
for n in top(ALL, f=missf)[:8]: print(f"  {n:46s}", duel(MAIN, ALL[n], f=missf))
print("\nLEAVING OUT ONE QUARTER, three hardest named rivals")
for x in ("2018Q2", "2018Q4", "2024Q3", "2025Q3"):
    qs = [q for q in QS if q != x]
    for n in top(RIV, qs)[:3]: print(f"  without {x}: {n:32s}", duel(MAIN, RIV[n], qs))
# ---------------------------------------------------------------- 4. the mixes our brief asks for, on both measures
print("\nTHE BRIEF'S OWN MIXES (TEST_BRIEF_R13, points 1 and 2): half company notice with half of an average, else that average")
print("notice = the company's early profit notice, in print in", [q for q in QS if "NP" in E[q]])
FAM = {}
for t in ("", " +price"):
    for a in ("avg3", "avg4", "avg6", "avg8"):
        put(FAM, f"half NP half {a}{t}", lambda q: (E[q].get("NP", B(a + t)[q]) + B(a + t)[q]) / 2)
        put(FAM, f"half year_ago half {a}{t}", lambda q: (B("year_ago" + t)[q] + B(a + t)[q]) / 2)
for n in top(FAM, f=missf)[:5]:
    print(f"  {n:28s} own quarter: {duel(MAIN, FAM[n])} | average quarter: {duel(MAIN, FAM[n], f=missf)}")
X = FAM["half NP half avg3 +price"]
for lab_, f in (("own quarter", miss), ("average quarter", missf)):
    r = [duel(MAIN, X, [q for q in QS if q != x], f).split()[-1] for x in QS]
    print(f"  hardest mix, leaving out one quarter, {lab_}: skip {r.count('skip')}, caution {r.count('caution')} of 22")
print("  half main half last (side version S2) against it:", duel({q: (MAIN[q] + F[q][1]) / 2 for q in QS}, X), "|",
      duel({q: (MAIN[q] + F[q][1]) / 2 for q in QS}, X, f=missf))
# ---------------------------------------------------------------- 5. a broker that reports earlier: East Money
print("\nEAST MONEY (another broker; total revenue, read through Quartr; table kept in data/). Last quarter x its change")
EM = {r["quarter"]: r for r in rd("data/review_eastmoney.csv")}
def em(q): return F[q][1] * float(EM[q]["revenue"]) / float(EM[back(q)]["revenue"]) if q in EM and back(q) in EM and EM[q]["filed"] <= CUT[q] else None
have = [q for q in QS if em(q)]
print("  in print five days before in", len(have), "quarters:", have)
S = {q: em(q) for q in have}
print("  those quarters alone:", duel(MAIN, S, have), "| average quarter:", duel(MAIN, S, have, missf))
for fb in ("avg3 +price", "mean +days+price", "last +price"):
    Z = {q: em(q) or B(fb)[q] for q in QS}
    print(f"  East Money, else {fb:18s}", duel(MAIN, Z), "| average quarter:", duel(MAIN, Z, f=missf))
Z = {q: em(q) or X[q] for q in QS}
print(f"  East Money, else the mix        ", duel(MAIN, Z), "| average quarter:", duel(MAIN, Z, f=missf))
# ---------------------------------------------------------------- 6. futures broker, counted from 2018 only
print("\nFUTURES BROKER: 2017 inputs raised by 8.2% (its share in the 2017 fee note) for every forecast from 2018 on")
F0 = {q: dict(v) for q, v in F.items()}
for q in QS:
    if q >= "2018Q1":
        for i in F[q]:
            if F[q][i] and back(q, i) < "2018Q1": F[q][i] *= 1.082
M2 = {q: F[q][1] * T[q] / T[back(q)] for q in QS}
R2 = {n: {q: scaled(q, i, d, 1) for q in QS} for n, i, d in (("avg3 +price", [1, 2, 3], 0), ("avg4 +price", [1, 2, 3, 4], 0))}
for n in R2: print(f"  {n}:", duel(M2, R2[n]), "| average quarter:", duel(M2, R2[n], f=missf))
print("  2018Q1 alone: main", f"{miss(M2, '2018Q1'):.1%}, avg3 +price {miss(R2['avg3 +price'], '2018Q1'):.1%}")
q8 = [q for q in QS if q[:4] != "2018"]
print("  without the four quarters of 2018:", duel(MAIN, RIV["avg3 +price"], q8))
