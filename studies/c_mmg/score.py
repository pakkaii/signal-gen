"""MMG half-year revenue from metal sold. Rules: frozen_choices.json. Inputs: tonnes.csv, open_pricing.csv, guidance.csv,
hedges.csv, revenue.csv, hedge_in_revenue.csv, accounts_tonnes.csv, documents.csv and the World Bank price file.
Run:  python -I -X utf8 score.py          scores the real figures
      python -I -X utf8 score.py --fake   replaces every reported figure by an invented one (tests the code only)"""
import csv, json, math, pathlib, random, statistics as st, sys
import openpyxl
H = pathlib.Path(__file__).resolve().parent
FAKE = "--fake" in sys.argv
read = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
num = lambda x: float(str(x).replace(",", "")) if str(x).strip() not in ("", "-") else 0.0
HALVES = ["2010FY"] + [f"{y}H{h}" for y in range(2011, 2027) for h in (1, 2)][:-1]
IX = {h: i for i, h in enumerate(HALVES)}
OUT = {"2016H1", "2016H2", "2018H1"}                       # left out (2010H2 has no base and is not in the list)
LATE_BASE = {"2011H1"}                                     # amendment 1: base tonnes printed after the forecast date
CRISIS = {f"{y}H{h}" for y in range(2020, 2024) for h in (1, 2)}
METALS = ["copper", "zinc", "lead", "gold", "silver", "molybdenum", "cobalt"]
PRICED = ["copper", "zinc", "lead", "gold", "silver"]
GONE = {"Century": "2016H2", "Golden Grove": "2017H1", "Sepon": "2018H1"}   # first half in which rivals leave the mine out
MAIN_METAL = {"Sepon": "copper", "Kinsevere": "copper", "Century": "zinc", "Rosebery": "zinc", "Golden Grove": "copper",
              "Las Bambas": "copper", "Khoemacau": "copper", "Dugald River": "zinc"}

# ---------------------------------------------------------------- prices
ws = openpyxl.load_workbook(H / "data/CMO-Historical-Data-Monthly.xlsx", data_only=True, read_only=True)["Monthly Prices"]
rows = [r for r in ws.iter_rows(values_only=True)]
hdr = next(r for r in rows if r and any(isinstance(c, str) and c.strip() == "Copper" for c in r))
col = {m: next(i for i, c in enumerate(hdr) if isinstance(c, str) and c.strip().lower() == m) for m in PRICED}
PM = {str(r[0]): {m: r[col[m]] for m in PRICED} for r in rows if r and isinstance(r[0], str) and "M" in r[0] and r[0][:4].isdigit()}
def months(h):
    y = h[:4]
    return [f"{y}M{i:02d}" for i in (range(1, 13) if h.endswith("FY") else range(1, 7) if h.endswith("H1") else range(7, 13))]
def P(m, h):
    return 1.0 if m not in PRICED else st.mean(PM[x][m] for x in months(h))
UNIT = 1e6                                                  # tonnes x US$ -> US$ million

# ---------------------------------------------------------------- tonnes: S[report half][half][mine][metal]
S, Q = {}, {}
for r in read("tonnes.csv"):
    k = (r["report"], r["half"], r["mine"], r["metal"])
    S[k] = num(r["sold"]); Q[k] = num(r["produced"])
def counted_in_revenue(mine, h):
    if mine == "Las Bambas" and h < "2016H2": return False
    if mine == "Dugald River" and h < "2018H2": return False
    if mine == "Sepon" and h >= "2018H1": return False
    return True
def sold(report, h, mine=None, metal=None, raw=False):
    """tonnes sold; Khoemacau's silver counts at 20% (stream price)"""
    t = 0.0
    for (a, b, c, d), v in S.items():
        if a == report and b == h and (mine is None or c == mine) and (metal is None or d == metal) and (raw or counted_in_revenue(c, h)):
            t += v * (0.2 if (c == "Khoemacau" and d == "silver" and not raw) else 1)
    return t
def mines(report, h):
    return sorted({c for (a, b, c, d) in S if a == report and b == h and counted_in_revenue(c, h)})
ACC = {(r["half"], r["metal"]): num(r["sold"]) for r in read("accounts_tonnes.csv")}
def base_sold(t, k, m):                                     # last half's tonnes, on the newest report's definition
    if k == "2018H1" and (k, m) in ACC: return ACC[k, m]
    return sold(t, k, metal=m)

# ---------------------------------------------------------------- figures, first prints; second half = year less first half
DOC = {}
for r in read("revenue.csv"): DOC[r["doc"], r["item"]] = num(r["value"])
HR = {(r["doc"], r["metal"]): num(r["value"]) for r in read("hedge_in_revenue.csv")}
def docs(h):
    if h == "2010FY": return [("r_2010FY", 1)]
    return [(f"r_{h}", 1)] if h.endswith("H1") else [(f"r_{h[:4]}FY", 1), (f"r_{h[:4]}H1", -1)]
def item(h, it):
    if any((d, "total") not in DOC for d, _ in docs(h)): return None
    if not it.startswith("total") and all((d, it) not in DOC for d, _ in docs(h)): return None
    return sum(s * DOC.get((d, it), 0.0) for d, s in docs(h))
def hedge_actual(h, m): return sum(s * HR.get((d, m), 0.0) for d, s in docs(h))
def metal_mode(h): return all((d, "metal:copper") in DOC for d, _ in docs(h))
REV = {h: item(h, "total") for h in HALVES}
RM = {h: {m: item(h, "metal:" + m) or 0.0 for m in METALS} for h in HALVES if metal_mode(h)}
RN = {h: {n: item(h, "mine:" + n) or 0.0 for n in MAIN_METAL} for h in HALVES}
if FAKE:
    rnd = random.Random(1)
    for h in HALVES:
        rep = h if h != "2010FY" else "2011H1"
        RN[h] = {n: sum(sold(rep, h, n, m) * P(m, h) / UNIT * 0.85 for m in PRICED) * rnd.uniform(.95, 1.05) for n in MAIN_METAL}
        f = rnd.uniform(.95, 1.05)
        if h in RM: RM[h] = {m: sold(rep, h, metal=m) * P(m, h) / UNIT * 0.85 * f for m in METALS}
        REV[h] = sum(RM[h].values()) if h in RM else sum(RN[h].values())
    HR.clear()

# ---------------------------------------------------------------- hedges published by the forecast date, settling in the half
HG = {}
for r in read("hedges.csv"):
    T, p = num(r["tonnes"]), PM[r["month"]][r["metal"]]
    g = T * (num(r["fixed"]) - p) if r["type"] == "swap" else T * (max(num(r["put"]) - p, 0) - max(p - num(r["call"]), 0))
    HG[r["half"], r["metal"]] = HG.get((r["half"], r["metal"]), 0.0) + g / UNIT
def H1(t, m=None): return sum(v for (h, x), v in HG.items() if h == t and (m is None or x == m))

# ---------------------------------------------------------------- open tonnes
OP = {}
for r in read("open_pricing.csv"): OP[r["at"], r["metal"]] = [num(r[f"m{i}"]) for i in range(1, 7)]
ATS = {a for a, _ in OP}
def V(t, h, m, qty=None):
    """market value of what is priced in half h: settled tonnes at the average, open tonnes at the last month"""
    s = qty if qty is not None else base_sold(t, h, m) if h != t else sold(t, t, metal=m)
    prev = HALVES[IX[h] - 1] if h in IX and IX[h] > 0 else None
    if m not in PRICED or h == "2010FY" or prev is None or h not in ATS or (prev if prev != "2010FY" else "2010H2") not in ATS:
        return s * P(m, h)
    pv = prev if prev != "2010FY" else "2010H2"
    o1, o0 = OP.get((h, m), [0] * 6), OP.get((pv, m), [0] * 6)
    ms = months(h); last = PM[ms[-1]][m]; start = PM[months(prev)[-1]][m]
    return (s - sum(o1)) * P(m, h) + sum(q * PM[x][m] for q, x in zip(o0, ms)) + sum(o1) * last - sum(o0) * start

# ---------------------------------------------------------------- forecasts with the tonnes
def group_ratio(t, k):
    a = sum(base_sold(t, k, m) * P(m, k) for m in PRICED) / UNIT
    return (REV[k] - sum(hedge_actual(k, m) for m in METALS)) / a
def metal_fc(t, m, price=True, hedge=True, openp=False, two=False):
    k = HALVES[IX[t] - 1]
    s1, s0 = sold(t, t, metal=m), base_sold(t, k, m)
    r0 = RM[k][m] - (hedge_actual(k, m) if hedge else 0)
    h = H1(t, m) if hedge else 0
    if s0 <= 0 or RM[k][m] <= 0:
        return (s1 * P(m, t) / UNIT * group_ratio(t, k) if m in PRICED else 0.0) + h
    if openp: return r0 / V(t, k, m) * V(t, t, m) + h
    rho = r0 / (s0 * (P(m, k) if price else 1))
    if two:
        k2 = HALVES[IX[k] - 1]
        if k2 in RM and k2 not in OUT and k not in OUT and base_sold(k, k2, m) > 0 and RM[k2][m] > 0:
            rho = (rho + (RM[k2][m] - hedge_actual(k2, m)) / (base_sold(k, k2, m) * P(m, k2))) / 2
    return rho * s1 * (P(m, t) if price else 1) + h
def basket(rep, h, n, pr):                                  # pr = half whose prices are used, None = no price step
    ref = pr or HALVES[IX[rep] - 1]
    return sum(sold(rep, h, n, m) * P(m, ref) for m in PRICED) / UNIT
def mine_fc(t, price=True, two=False):
    k = HALVES[IX[t] - 1]; tot = 0.0
    def rho(n, a, b):                                       # revenue of half b per dollar of basket, tonnes from report a
        d = basket(a, b, n, b); return RN[b].get(n, 0) / d if d > 0 and RN[b].get(n, 0) > 0 else None
    for n in mines(t, t):
        r = rho(n, t, k)
        if two and r is not None and IX[k] > 0 and k not in OUT and HALVES[IX[k] - 1] not in OUT:
            r2 = rho(n, k, HALVES[IX[k] - 1]); r = r if r2 is None else (r + r2) / 2
        if r is None: r = rho("Sepon", t, k) if n == "Kinsevere" else group_ratio(t, k)
        tot += r * basket(t, t, n, t if price else k)
    return tot
def open_factor(t):
    k = HALVES[IX[t] - 1]
    f = lambda h: sum(V(t, h, m) for m in PRICED) / sum((base_sold(t, h, m) if h != t else sold(t, t, metal=m)) * P(m, h) for m in PRICED)
    return f(t) / f(k)
def ours(t, **kw):
    k = HALVES[IX[t] - 1]
    if k in RM: return sum(metal_fc(t, m, **kw) for m in METALS)
    op = kw.pop("openp", False); kw.pop("hedge", None)
    return mine_fc(t, **kw) * (open_factor(t) if op else 1)
def plain_value(t): return sum(sold(t, t, metal=m) * P(m, t) for m in PRICED) / UNIT
def one_basket(t):
    k = HALVES[IX[t] - 1]; b = lambda h: sum((base_sold(t, h, m) if h != t else sold(t, t, metal=m)) * P(m, h) for m in PRICED)
    return REV[k] * b(t) / b(k)

# ---------------------------------------------------------------- forecasts without this half's tonnes
def moved(k, t):
    """revenue of half k at the prices of half t, without mines sold or closed before t"""
    rep = k if k != "2010FY" else "2011H1"
    if k in RM:
        tot = H1(t)
        for m in METALS:
            al = sold(rep, k, metal=m); gone = sum(sold(rep, k, n, m) for n, h in GONE.items() if t >= h)
            tot += (RM[k][m] - hedge_actual(k, m)) * P(m, t) / P(m, k) * ((al - gone) / al if al > 0 else 1)
    else:
        tot = 0.0
        for n in MAIN_METAL:
            if RN[k].get(n, 0) <= 0 or (n in GONE and t >= GONE[n]): continue
            b0 = basket(rep, k, n, k); tot += RN[k][n] * (basket(rep, k, n, t) / b0 if b0 > 0 else 1)
    return tot * (0.5 if k == "2010FY" else 1)
def plainrev(k, t): return REV[k] * (0.5 if k == "2010FY" else 1)
GD = {(r["half"], r["mine"], r["metal"]): (num(r["low"]) + num(r["high"])) / 2 for r in read("guidance.csv")}
def made(h, n, m):
    rep = h if h != "2010FY" else "2011H1"
    return Q.get((rep, h, n, m), 0.0)
def guided(t, split):
    """output expected from the yearly range: half of it (or last year's share), or the year less the first half"""
    k = HALVES[IX[t] - 1]; y = t[:4]; exp = {}
    for (h, n, m), g in GD.items():
        if h != t or not counted_in_revenue(n, t) or (n in GONE and t >= GONE[n]): continue
        if t.endswith("H2"): exp[n, m] = max(g - made(y + "H1", n, m), 0)
        else:
            ly = str(int(y) - 1); a, b = made(ly + "H1", n, m), made(ly + "H2", n, m)
            exp[n, m] = g * (a / (a + b) if split and a > 0 and b > 0 else .5)
    half = 0.5 if k == "2010FY" else 1
    rep = k if k != "2010FY" else "2011H1"
    if k in RM:
        tot = H1(t)
        for m in METALS:
            r0 = (RM[k][m] - hedge_actual(k, m)) * P(m, t) / P(m, k)
            s0 = sold(rep, k, metal=m)
            if m in ("copper", "zinc") and s0 > 0:
                q0 = sum(made(k, n, m) for n in MAIN_METAL if counted_in_revenue(n, k))
                q1 = sum(exp.get((n, m), made(k, n, m)) for n in MAIN_METAL
                         if counted_in_revenue(n, t) and not (n in GONE and t >= GONE[n]))
                r0 *= q1 / q0 if q0 > 0 else 1
            tot += r0
        return tot
    tot = 0.0
    for n, mm in MAIN_METAL.items():
        if n in GONE and t >= GONE[n] or not counted_in_revenue(n, t): continue
        r0 = RN[k].get(n, 0) * half
        if r0 > 0:
            b0 = basket(rep, k, n, k); r0 *= basket(rep, k, n, t) / b0 if b0 > 0 else 1
            q0 = made(k, n, mm) * half
            tot += r0 * (exp[n, mm] / q0 if (n, mm) in exp and q0 > 0 else 1)
        elif (n, mm) in exp and mm == "copper":             # a mine bought in this half: guided output at the market price
            tot += exp[n, mm] * P(mm, t) / UNIT
    return tot
def rivals(t):
    i = IX[t]; back = lambda j: HALVES[i - j] if i - j >= 0 else None; F = {}
    for tag, f in (("", plainrev), (" + price", moved)):
        last = f(back(1), t)
        val = lambda j: f(back(j), t) if back(j) and not (back(j) == "2010FY" and j > 1) else None
        av = lambda js: (lambda v: st.mean(v) if None not in v else last)([val(j) for j in js])
        F["last half" + tag] = last
        F["year ago" + tag] = av([2])
        F["mean of last half and year ago" + tag] = av([1, 2])
        F["mean of same half, last two years" + tag] = av([2, 4])
        for n in (3, 4, 6): F[f"average of last {n}" + tag] = av(range(1, n + 1))
        if val(2) is not None and val(3) is not None:
            F["year ago x latest growth" + tag] = val(2) * REV[back(1)] / f(back(3), back(1))
        else: F["year ago x latest growth" + tag] = last
        r = []
        for j in (2, 4, 6):
            a, b = back(j), back(j + 1)
            if a and b and b != "2010FY" and a not in OUT and b not in OUT: r.append(REV[a] / f(b, a))
        F["last half x usual season" + tag] = last * (st.mean(r) if r else 1)
    F["guidance (even halves) + price"] = guided(t, False)
    F["guidance (last year's split) + price"] = guided(t, True)
    F["mean of guidance and last half + price"] = (F["guidance (even halves) + price"] + F["last half + price"]) / 2
    F["mean of guidance and year ago + price"] = (F["guidance (even halves) + price"] + F["year ago + price"]) / 2
    return F

# ---------------------------------------------------------------- scoring
def verdict(miss, riv, last8):
    n = len(miss); w = sum(a < b for a, b in zip(miss, riv)); a, b = st.mean(miss), st.mean(riv)
    w8 = sum(miss[i] < riv[i] for i in last8)
    if n < 12: return "too few"
    if w >= .7 * n and w8 >= 5 and a < b: return "worth building"
    if a <= .9 * b and w >= .5 * n: return "build with caution"
    return "skip"
if __name__ == "__main__":
    if FAKE: print("INVENTED FIGURES: this run only tests the code")
    T = [h for h in HALVES[1:] if REV.get(h) is not None]
    main = {t: ours(t) for t in T}
    sideF = {"open tonnes at the closing price": {t: ours(t, openp=True) for t in T},
             "mine by mine all through": {t: mine_fc(t) for t in T},
             "ratio of the last two halves": {t: ours(t, two=True) for t in T}}
    B = {"no price step (last price x new tonnes)": {t: ours(t, price=False) for t in T},
         "tonnes x market price, no accounts": {t: plain_value(t) for t in T},
         "no hedge step": {t: ours(t, hedge=False) for t in T},
         "one ratio for the whole basket": {t: one_basket(t) for t in T}}
    R = {t: rivals(t) for t in T}
    names = list(R[T[0]])
    ms = lambda f, t: abs(f / REV[t] - 1) * 100
    cnt = [t for t in T if t not in OUT and t not in CRISIS and t not in LATE_BASE]
    allp = [t for t in T if t not in OUT]
    def table(per, title):
        M = [ms(main[t], t) for t in per]; l8 = list(range(len(per)))[-8:]
        print(f"\n== {title}: {len(per)} half-years; main formula misses by {st.mean(M):.2f}% on average (middle {st.median(M):.2f}%)")
        def line(nm, f):
            X = [ms(f(t), t) for t in per]; w = sum(a < b for a, b in zip(M, X)); w8 = sum(M[i] < X[i] for i in l8)
            print(f"   {nm:46s} miss {st.mean(X):6.2f}  middle {st.median(X):6.2f} | main wins {w}/{len(per)}, last 8 {w8} | {verdict(M, X, l8)}")
            return st.mean(X)
        print(" GRADE A, without this half's tonnes"); a = {n: line(n, lambda t, n=n: R[t][n]) for n in names}
        print(" GRADE B, shorter forms with the tonnes"); b = {n: line(n, lambda t, n=n: B[n][t]) for n in B}
        print(" SIDE VERSIONS"); [line(n, lambda t, n=n: sideF[n][t]) for n in sideF]
        ha, hb = min(a, key=a.get), min(b, key=b.get)
        print(f" hardest A: {ha} ({a[ha]:.2f}); hardest B: {hb} ({b[hb]:.2f})")
        return ha, hb
    ha, hb = table(cnt, "COUNTED (outside 2020 to 2023)")
    M = {t: ms(main[t], t) for t in allp}; XA = {t: ms(R[t][ha], t) for t in allp}; XB = {t: ms(B[hb][t], t) for t in allp}
    l8 = list(range(len(cnt)))[-8:]
    print("\nVERDICT (grade A):", verdict([M[t] for t in cnt], [XA[t] for t in cnt], l8))
    print("Second grade (B): ", verdict([M[t] for t in cnt], [XB[t] for t in cnt], l8))
    print("\nhalf     counted   ours%   rivalA%  rivalB%  open%   won")
    for t in allp:
        s = lambda f: (f / REV[t] - 1) * 100
        print(f"{t}  {'yes' if t in cnt else 'no ':4s}   {s(main[t]):7.1f} {s(R[t][ha]):8.1f} {s(B[hb][t]):8.1f} {s(sideF['open tonnes at the closing price'][t]):7.1f}   {'W' if M[t] < XA[t] else 'L'}")
    print("\nOne half-year taken out at a time (verdict against the same rival):")
    for x in cnt:
        c = [t for t in cnt if t != x]; v = verdict([M[t] for t in c], [XA[t] for t in c], list(range(len(c)))[-8:])
        print("  without", x, v, f"{st.mean(M[t] for t in c):.2f} v {st.mean(XA[t] for t in c):.2f}")
    w = sum(M[t] < XA[t] for t in cnt); w8 = sum(M[t] < XA[t] for t in cnt[-8:])
    print(f"One win flipped: {w - 1}/{len(cnt)}, last 8 {w8 - 1}:", "still passes" if (w - 1) >= .7 * len(cnt) and w8 - 1 >= 5 else "no longer passes the top bar")
    print("By age: " + "; ".join(f"{a} to {b}: {sum(M[t] < XA[t] for t in c)}/{len(c)}, {st.mean(M[t] for t in c):.1f} v {st.mean(XA[t] for t in c):.1f}"
          for a, b in (("2011", "2015"), ("2017", "2019"), ("2024", "2026")) for c in [[t for t in cnt if a <= t[:4] <= b]]))
    print("Partly seen (rival's size of miss read in the check note) 2015H2, 2017H1, left out:",
          (lambda c: verdict([M[t] for t in c], [XA[t] for t in c], list(range(len(c)))[-8:]) + f", {sum(M[t] < XA[t] for t in c)}/{len(c)}")([t for t in cnt if t not in ("2015H2", "2017H1")]))
    table(allp, "ALL, with 2020 to 2023")
    print("\n== METAL BY METAL (counted half-years that have revenue by metal before and after)")
    for m in PRICED:
        c = [t for t in cnt if t in RM and HALVES[IX[t] - 1] in RM and RM[t][m] > 0 and RM[HALVES[IX[t] - 1]][m] > 0]
        if not c: continue
        k = lambda t: HALVES[IX[t] - 1]
        a = [abs(metal_fc(t, m) / RM[t][m] - 1) * 100 for t in c]
        b = [abs((RM[k(t)][m] - hedge_actual(k(t), m)) * P(m, t) / P(m, k(t)) / RM[t][m] - 1) * 100 for t in c]
        o = [abs(metal_fc(t, m, openp=True) / RM[t][m] - 1) * 100 for t in c]
        print(f"   {m:8s} n={len(c)}  ours {st.mean(a):5.1f}  last half + price {st.mean(b):5.1f}  wins {sum(x < y for x, y in zip(a, b))}   with open tonnes {st.mean(o):5.1f}")
    D = {r["name"]: r["filed_hk_time"][:10] for r in read("documents.csv")}
    import datetime as dt
    d = lambda x: dt.datetime.strptime(x, "%d/%m/%Y")
    lead = [(d(D["r_" + (t if t.endswith("H1") else t[:4] + "FY")]) - d(D[f"p_{t[:4]}Q{2 if t.endswith('H1') else 4}"])).days for t in cnt]
    print("\nDays from the production report to the results:", lead, "least", min(lead), "middle", st.median(lead))
