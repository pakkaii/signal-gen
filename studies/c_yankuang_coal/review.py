"""Independent review of 2 January 2027. Own code, written from frozen_choices.json and frozen_amendment.json; score.py is not imported.
Prints averages, wins and verdict words only. Anything by quarter goes to data/review_periods.csv (not tracked).
Simple forecasts added by the reviewer (list fixed before any of them was scored; they may lower the word, never raise it):
  N1 average tonnes of the last 2, 3, 4, 6, 8 quarters x last quarter's average price (tonnes and price averaged apart)
  N2 year-ago tonnes x last average price; half year-ago and half last-four tonnes x last average price
  N3 last income, average of last 2 and N1 x growth of coal tonnes sold by Shenhua and China Coal in the same quarter (their own monthly notices, out before ours)
  N4 year-ago income x yearly growth of the two sisters' tonnes
  N5 the frozen hardest with Yancoal's own early price in place of the World Bank's for the Australian part (from 2024)
  N6 the same, Australian part also moved by Yancoal's own early tonnes
  N7 middle value of the last 4 quarters; last 4 weighted 4, 3, 2, 1
  N8 the frozen hardest corrected by its own average error so far
  N1 to N4 and N7 each with every free price step."""
import csv, datetime as dt, itertools, pathlib, re, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
R = lambda p: list(csv.DictReader(open(H / p, encoding="utf-8")))
T = lambda y, k: 4 * int(y) + int(k) - 1
name = lambda t: f"{t // 4}Q{t % 4 + 1}"
avg = lambda x: sum(x) / len(x)
filed = {(r["kind"], T(r["year"], r["quarter"])): dt.date.fromisoformat(r["date"]) for r in R("documents.csv")}
F5 = ("own_t", "tr_t", "own_inc", "tr_inc", "aus_inc")
ytd = {(T(r["year"], r["quarter"]), r["column"]): [float(r[k]) for k in F5] for r in R("data/tables.csv")}
note = {T(r["year"], r["quarter"]): (float(r["own"]), float(r["total"]) - float(r["own"]), float(r["own_ytd"] or 0), float(r["total_ytd"] or 0)) for r in R("data/notices.csv")}
ycp = {T(r["year"], r["quarter"]): float(r["price_aud"]) for r in R("data/yancoal.csv")}
plans = {int(r["year"]): (float(r["own_plan_kt"]), dt.date.fromisoformat(r["printed"])) for r in R("data/plan.csv")}
PX = {T(r["quarter"][:4], r["quarter"][-1]): r for r in R("data/prices_q.csv")}
Q3 = (T(2017, 3), T(2017, 4))


def price(s, t):
    r = PX[t]
    if s in ("coke", "power"):
        return float(r[s]) if int(r[s + "_months"]) >= 2 else None
    return {"wb": float(r["wb_usd"]) * float(r["usdcny"]), "usd": float(r["usdcny"]), "aud": float(r["audcny"])}[s]


def move(s, t, refs):
    v = [price(s, t)] + [price(s, x) for x in refs]
    if None in v:
        v = [price("wb", t)] + [price("wb", x) for x in refs]
    return v[0] / avg(v[1:])


class Rule:
    """one reading of the frozen text. wording 'new' or 'old' = bought-mines rule; pair True = the frozen 'restated' sentence applied to every past quarter"""
    def __init__(s, wording="new", pair=False, a=.05, b=.25):
        s.w, s.pair, s.a, s.b = wording, pair, a, b

    def differs(s, t):           # first-printed quarter against the notice, all coal
        x = ytd[(t, "cur")]; y = ytd[(t - 1, "cur")] if t % 4 else [0] * 5
        n = note[t]
        return abs(x[0] + x[1] - y[0] - y[1] - n[0] - n[1]) / (n[0] + n[1])

    def other(s, t):             # does quarter t stand on another footing?
        if t not in note:
            return False
        if s.w == "old":
            return s.differs(t) > s.a
        o, _, oy, _ = note[t]
        if t % 4 == 0 or not oy:
            return False
        return abs(oy - o - ytd[(t - 1, "cur")][0]) > s.a * o or abs(oy - ytd[(t, "cur")][0]) > s.b * o

    def past(s, t, D):           # figures of past quarter t from papers out by day D; quarters its price stands for
        get = lambda u, v: ytd.get((u, "cur") if v else (u + 4, "prev")) if filed.get(("report", u if v else u + 4), dt.date.max) <= D else None
        sub = lambda a, b: [p - q for p, q in zip(a, b)]
        if t % 4 == 0:
            x = get(t, 0) or get(t, 1)
            return (x, [t]) if x else None
        if get(t, 0) and get(t - 1, 0):
            return sub(get(t, 0), get(t - 1, 0)), [t]
        c = get(t, 1)
        if not c:
            return None
        P = [sub(c, z) for z in (get(t - 1, 1), get(t - 1, 0)) if z]
        if t in note and (s.pair or s.other(t) or s.w == "old"):
            n = note[t]; tot = n[0] + n[1]; d = lambda x: abs(x[0] + x[1] - tot) / tot
            P.sort(key=d)
            if s.other(t) and (not P or d(P[0]) > .05):
                po = c[2] / c[0]; pt = c[3] / c[1] if c[1] else po
                return [n[0], n[1], n[0] * po, n[1] * pt, 0], list(range(t - t % 4, t + 1))
        return (P[0], [t]) if P else None


def work(rule, t):
    """main form, last prices x new tonnes, one-line form, all frozen simple forecasts, reviewer's"""
    D = filed[("notice", t)]
    L, refs = rule.past(t - 1, D)
    N = ytd[(t - 1, "cur")]; a = N[4] / N[2]
    po = L[2] / L[0]; fair = lambda p: .5 * po <= p <= 2 * po
    pt = next((p for p in (L[3] / L[1] if L[1] > 0 else 0, N[3] / N[1] if N[1] > 0 else 0) if fair(p)), po)
    o, tr = note[t][:2]
    dom = lambda r: (move("coke", t, r) + move("power", t, r)) / 2
    hasy = refs == [t - 1] and all(u in ycp and filed[("yancoal", u)] <= D for u in (t, t - 1))
    gy = ycp[t] / ycp[t - 1] * move("aud", t, refs) if hasy else None
    ga = gy or move("wb", t, refs)
    G, pw = a * ga + (1 - a) * dom(refs), move("power", t, refs)
    I, K = L[2] + L[3], L[0] + L[1]
    out = {"ours": o * po * G + tr * pt * pw, "last": o * po + tr * pt, "line": I / K * (o + tr) * pw, "yancoal": bool(hasy)}
    past = {u: rule.past(u, D) for u in range(t - 13, t) if u in PX}
    past = {u: x for u, x in past.items() if x and x[0][2] > 0}
    w = L[2] / I
    bl = lambda r, au=None: w * (a * (au or move("wb", t, r)) + (1 - a) * dom(r)) + (1 - w) * move("power", t, r)
    step = {"none": lambda r: 1, "power": lambda r: move("power", t, r), "coking": lambda r: move("coke", t, r), "mean": dom, "World Bank": lambda r: move("wb", t, r),
            "blend": bl, "half blend": lambda r: (1 + bl(r)) / 2, "US dollar": lambda r: move("usd", t, r), "Australian dollar": lambda r: move("aud", t, r)}
    V, W = {}, {}
    sis = sister(t, D); out["sis"] = sis[0] != 1
    for s, f in step.items():
        J = {u: (x[0][2] + x[0][3]) * f(x[1]) for u, x in past.items()}
        last = J[t - 1]
        m = lambda us, e=None: avg([J[u] for u in us if u in J]) if any(u in J for u in us) else e
        A = {"last": last, **{f"avg{n}": m(range(t - n, t)) for n in (2, 3, 4, 6, 8)}}
        ya = J.get(t - 4, last)
        r5 = last / J[t - 5] if t - 5 in J else None
        B = {"year ago": ya, "2 years": m([t - 4, t - 8], last), "3 years": m([t - 4, t - 8, t - 12], last), "year ago x growth": ya * r5 if r5 else ya,
             "season": last * J[t - 4] / J[t - 5] if t - 5 in J and t - 4 in J else last}
        z = [J[t - i] / J[t - i - 1] for i in (4, 8) if t - i in J and t - i - 1 in J]
        C = {"season2": last * avg(z) if z else last}
        pl = plans.get(t // 4); k = t % 4
        plan = ((pl[0] - (N[0] if k else 0)) / (4 - k) * po + L[3]) * f(refs) if pl and pl[1] <= D else last
        for d in (A, B, C):
            V.update({(n, s): v for n, v in d.items()})
        V.update({(f"half {x} half {y}", s): (A[x] + B[y]) / 2 for x in A for y in B})
        V.update({(f"half plan half {x}", s): (v + plan) / 2 for d in (A, B, C) for x, v in d.items()}); V[("plan", s)] = plan
        # reviewer's
        ton = {u: x[0][0] + x[0][1] for u, x in past.items()}; p1 = I / K * f(refs)
        tm = lambda n: avg([ton[u] for u in range(t - n, t) if u in ton])
        for n in (2, 3, 4, 6, 8): W[(f"N1 tonnes of last {n} x last price", s)] = tm(n) * p1
        ty = ton.get(t - 4, ton[t - 1])
        W[("N2 year-ago tonnes x last price", s)] = ty * p1; W[("N2 half year-ago, half last 4 tonnes x last price", s)] = (ty + tm(4)) / 2 * p1
        if sis:
            for n, v in (("last", last), ("average of last 2", A["avg2"]), ("last 4 tonnes x last price", tm(4) * p1)): W[(f"N3 {n} x sisters' tonnes", s)] = v * sis[0]
            W[("N4 year ago x sisters' yearly growth", s)] = ya * sis[1]
        four = [J[u] for u in range(t - 4, t) if u in J]
        W[("N7 middle of last 4", s)] = st.median(four); q = [(4 - i, J[t - 1 - i]) for i in range(4) if t - 1 - i in J]; W[("N7 last 4 weighted", s)] = sum(i * v for i, v in q) / sum(i for i, _ in q)
    x5 = []; x6 = []
    for u, x in past.items():
        if u < t - 4: continue
        chain = None; tonn = 1
        if all(z in ycp and filed[("yancoal", z)] <= D for z in x[1] + [t]):
            chain = ycp[t] / avg([ycp[z] * price("aud", z) for z in x[1]]) * price("aud", t)
            if t in YT and len(x[1]) == 1 and x[1][0] in YT: tonn = YT[t] / YT[x[1][0]]
        v = x[0][2] + x[0][3]
        x5.append((u, v * bl(x[1], chain)))
        au = chain or move("wb", t, x[1])
        x6.append((u, v * (w * (a * au * tonn + (1 - a) * dom(x[1])) + (1 - w) * move("power", t, x[1]))))
    for n, x in (("N5 hardest with Yancoal's price", x5), ("N6 hardest with Yancoal's price and tonnes", x6)):
        W[(n, "blend")] = (avg([v for u, v in x if u >= t - 2]) + avg([v for _, v in x])) / 2
    out["V"], out["W"] = V, W
    return out


YT = {}
for f in sorted((H / "data/docs").glob("yancoal_*.pdf.txt")):   # attributable tonnes sold, this quarter and a year before
    y, k = re.search(r"_(\d+)Q(\d)", f.name).groups(); x = f.read_text(encoding="utf-8")
    m = re.search(r"(?is)average\s*reali", x); z = x[:m.start()] if m else ""; z = z[[i.start() for i in re.finditer(r"(?i)sales\s*volume\s*of", z)][-1]:]
    v = re.findall(r"(?<![\d.])(\d{1,2}\.\d)\s+(\d{1,2}\.\d)", z)
    if v: YT[T(y, k)] = float(v[0][0])

S = {}
for r in R("../c_china_coal/volumes.csv"):
    if r["product"] == {"shenhua": "coal", "chinacoal": "coal_total"}[r["company"]] and int(r["month"][5:]) % 3 == 0:
        S[(r["company"], T(r["month"][:4], int(r["month"][5:]) // 3))] = (float(r["ytd_volume"]) * (1 if r["company"] == "chinacoal" else 100), dt.date.fromisoformat(r["date"]))


def sister(t, D):
    def q(c, u):
        x, y = S.get((c, u)), S.get((c, u - 1)) if u % 4 else (0, dt.date.min)
        return x[0] - y[0] if x and y and x[1] <= D else None
    o = []
    for b in (1, 4):
        c = [(q(c, t), q(c, t - b)) for c in ("shenhua", "chinacoal")]
        c = [z for z in c if None not in z]
        o.append(sum(z[0] for z in c) / sum(z[1] for z in c) if c else 1)      # neither notice out yet: no step
    return o


def word(w, n, l, mo, mr):
    if n < 12: return "too few"
    full = lambda w, l: w / n >= .7 and l >= 5 and mo < mr
    return ("worth building" if full(w - 1, l - 1) else "caution (bar met, one flipped win loses it)") if full(w, l) else "caution" if mo <= .9 * mr and w / n >= .5 else "skip"


def miss(X, f, m):
    return 100 * (avg([abs(f(r) / r["act"] - 1) for r in X]) if m == 1 else sum(abs(f(r) - r["act"]) for r in X) / sum(r["act"] for r in X))


def res(X, f, g, m):
    w = [abs(f(r) - r["act"]) < abs(g(r) - r["act"]) for r in X]
    return sum(w), len(w), sum(w[-8:]), miss(X, f, m), miss(X, g, m)


def say(t, x):
    print(f"  {t:<66}{x[0]:>3} of {x[1]:<3} last8 {x[2]}  {x[3]:5.2f}% v {x[4]:5.2f}%  {word(*x)}")


def score(rule, show=True, title=""):
    X = []
    for t in range(T(2015, 3), T(2026, 3) + 1):
        if t in DROP: continue
        x = ytd[(t, "cur")]; y = ytd[(t - 1, "cur")] if t % 4 else [0] * 5
        r = work(rule, t); r.update(t=t, act=x[2] + x[3] - y[2] - y[3], lead=(filed[("report", t)] - filed[("notice", t)]).days, off=rule.other(t), mid=2020 <= t // 4 <= 2023, tot=rule.differs(t))
        X.append(r)
    C = [r for r in X if not r["mid"] and not r["off"] and r["lead"] >= 5]
    return X, C, pick(C)


def pick(C, keys=None, src="V"):
    """hardest of the frozen ones on each measure, and the average of the two hardest with different bases"""
    o = []
    for m in (1, 2):
        rk = sorted(C[0][src], key=lambda n: miss(C, lambda r: r[src][n], m))
        p = (rk[0], next(n for n in rk if n[0] != rk[0][0]))
        o.append(min([(rk[0],), p], key=lambda q: miss(C, lambda r: avg([r[src][n] for n in q]), m)))
    return o


ours = lambda r: r["ours"]; b1 = lambda r: r["last"]
riv = lambda q: (lambda r: avg([r["V"][n] for n in q]))
DROP = set()


def main():
    X, C, hard = score(Rule())
    print("1. REBUILT as scored (amended rule for bought mines; past quarters as score.py did)")
    print(f"  {len(X)} quarters, {len(C)} counted, {len(C[0]['V'])} named simple forecasts; lead {min(r['lead'] for r in C)} to {max(r['lead'] for r in C)} days; Yancoal's price used in {sum(r['yancoal'] for r in C)}")
    P = {T(r["quarter"][:4], r["quarter"][-1]): r for r in R("data/out_periods.csv")}
    d = [max(abs(r["ours"] - float(P[r["t"]]["OURS"])), abs(r["last"] - float(P[r["t"]]["B1 last prices x new tonnes"])), abs(r["act"] - float(P[r["t"]]["actual"])), abs(riv(hard[0])(r) - float(P[r["t"]]["hard1"]))) for r in C]
    print(f"  largest gap to the tester's figures (ours, last prices, income, hardest), million yuan: {max(d):.2f}")
    for m in (1, 2):
        print(f"  measure {m}; hardest: {hard[m - 1]}")
        say("VERDICT", res(C, ours, riv(hard[m - 1]), m)); say("second question: v last prices x new tonnes", res(C, ours, b1, m))
        say("one-line form (average price x tonnes x power coal) v hardest", res(C, lambda r: r["line"], riv(hard[m - 1]), m))
        seen = {"2015Q3", "2015Q4", "2016Q1", "2016Q3", "2016Q4", "2017Q3", "2018Q3", "2025Q3", "2025Q4", "2026Q1", "2026Q3"}
        views = {"Jan-Mar and Jul-Sep": lambda r: r["t"] % 2 == 0, "Apr-Jun and Oct-Dec": lambda r: r["t"] % 2, "without quarters the scouts had seen": lambda r: name(r["t"]) not in seen,
                 "before 2020": lambda r: r["t"] < T(2020, 1), "from 2024": lambda r: r["t"] >= T(2024, 1), "without the second half of 2017": lambda r: r["t"] not in Q3}
        for n, f in views.items():
            Z = [r for r in C if f(r)]; say(n, res(Z, ours, riv(hard[m - 1]), m)); say("    second question", res(Z, ours, b1, m))
        M = [r for r in X if r["mid"] and not r["off"] and r["lead"] >= 5]
        say("2020 to 2023, not counted", res(M, ours, riv(hard[m - 1]), m))
        al = [res(C, ours, lambda r, n=n: r["V"][n], m) for n in C[0]["V"]]
        L = [(x, word(*x)) for x in al]
        print("   words against each of the named ones alone:", {w: sum(z == w for _, z in L) for w in sorted({z for _, z in L})}, "| fewest wins", min(x[0] for x in al))

    print("2. THE TWO WORDINGS of the rule for bought mines (each scored as its own text says, bases too)")
    for n, ru in (("new wording, as scored", Rule()), ("new wording + frozen sentence on restated pairs", Rule(pair=True)), ("first wording, whole text (targets and bases)", Rule("old", True))):
        Y, D, h = score(ru)
        for m in (1, 2): say(f"{n}, m{m}, n {len(D)}", res(D, ours, riv(h[m - 1]), m))
        print("     hardest:", *h, sep=" | ")
        for m in (1, 2): say(f"    second question, m{m}", res(D, ours, b1, m))
    for a, b in ((.03, .25), (.05, .10), (.05, .15), (.05, .35), (.10, .25)):
        Y, D, h = score(Rule("new", True, a, b)); print(f"   limits {a:.0%} and {b:.0%}: n {len(D)}", *[f"{x[0]} of {x[1]}, {x[3]:.1f} v {x[4]:.1f}, {word(*x)}" for x in (res(D, ours, riv(h[m - 1]), m) for m in (1, 2))], sep=" | ")
    bad = [r for r in C if r["tot"] > .05]
    print("   notices over 5% off in counted quarters:", len(bad), "| we won", sum(abs(ours(r) - r["act"]) < abs(riv(hard[0])(r) - r["act"]) for r in bad))
    prevn = {T(r["year"], r["quarter"]) - 4: float(r["total_prev"]) for r in R("data/notices.csv")}
    print("   of them, the company's notice a year later gives the papers' tonnes instead (within 0.1%):", sum(abs(prevn[r["t"]] / (sum(ytd[(r["t"], "cur")][:2]) - sum(ytd[(r["t"] - 1, "cur")][:2])) - 1) < .001 for r in bad))

    X, C, hard = score(Rule(pair=True))
    print("3. HARDER SIMPLE FORECASTS, on the corrected score. Any may lower the word, none may raise it")
    for m in (1, 2):
        V = list(C[0]["V"]); h = hard[m - 1]
        top = sorted(V, key=lambda n: miss(C, lambda r: r["V"][n], m))[:120]
        best = min(itertools.combinations(top, 2), key=lambda q: miss(C, riv(q), m))
        print(f"  best pair of named ones, chosen on measure {m} with hindsight: {best}")
        for k in (1, 2): say(f"    on measure {k}", res(C, ours, riv(best), k))
        ok = [n for n in C[0]["W"] if all(n in r["W"] for r in C)]
        print(f"  reviewer's {len(ok)} (of {len(C[0]['W'])}) that exist in every quarter, measure {m}; best form of each, its own miss second")
        for g in sorted({n[0] for n in ok}):
            n = min((n for n in ok if n[0] == g), key=lambda n: miss(C, lambda r: r["W"][n], m)); say(f"{g} [{n[1]}]", res(C, ours, lambda r: r["W"][n], m))
        bw = min(ok, key=lambda n: miss(C, lambda r: r["W"][n], m))
        mix = min(((n, q) for n in ok for q in [*[(v,) for v in top[:40]]]), key=lambda z: miss(C, lambda r: (r["W"][z[0]] + riv(z[1])(r)) / 2, m))
        fair_ = [n for n in ok if n[0][:2] not in ("N5", "N6")]
        mx2 = min(((n, (v,)) for n in fair_ for v in top[:40]), key=lambda z: miss(C, lambda r: (r["W"][z[0]] + riv(z[1])(r)) / 2, m))
        print("  best half-and-half without Yancoal's own early figures (looked for after the list was scored):", mx2)
        for k in (1, 2): say(f"    on measure {k}", res(C, ours, lambda r: (r["W"][mx2[0]] + riv(mx2[1])(r)) / 2, k))
        print("  best half-and-half of one of mine and a named one (same warning):", mix)
        for k in (1, 2): say(f"    on measure {k}", res(C, ours, lambda r: (r["W"][mix[0]] + riv(mix[1])(r)) / 2, k))
        # N8: the hardest corrected by its own average error on earlier quarters (papers out by then)
        f = riv(h); A = [r for r in X if r["lead"] >= 0]
        def n8(r):
            e = [z["act"] / f(z) for z in A if z["t"] < r["t"] and filed[("report", z["t"])] <= filed[("notice", r["t"])] and not z["off"]]
            return f(r) * (avg(e) if len(e) >= 4 else 1)
        if m == 1: print(f"   sisters' notices out in time in {sum(r['sis'] for r in C)} of {len(C)}")
        say("N8 hardest corrected by its own past error", res(C, ours, n8, m))

    print("4. SECOND QUESTION on the corrected score")
    gain = sorted(C, key=lambda r: abs(ours(r) / r["act"] - 1) - abs(b1(r) / r["act"] - 1))
    for k in (0, 1, 2, 3, 4):
        Z = [r for r in C if r not in gain[:k]]
        for m in (1, 2):
            x = res(Z, ours, b1, m); print(f"   without the {k} quarters that help most, measure {m}: {x[3]:.1f}% v {x[4]:.1f}%, {x[0]} of {x[1]}; frozen test: {'yes' if x[3] <= .9 * x[4] and x[0] / x[1] >= .5 else 'no'}")
    Z = [r for r in C if r not in gain[-3:]]
    for m in (1, 2): x = res(Z, ours, b1, m); print(f"   fair check, without the 3 that hurt most, measure {m}: {x[3]:.1f}% v {x[4]:.1f}%, {x[0]} of {x[1]}")
    st2 = [r for r in C if name(r["t"]) not in ("2024Q1", "2025Q4")]
    for m in (1, 2): x = res(st2, ours, b1, m); print(f"   without the two quarters whose base is a running average, measure {m}: {x[3]:.1f}% v {x[4]:.1f}%, {x[0]} of {x[1]}")
    small = [r for r in C if abs(r["ours"] / r["last"] - 1) < .05]; big = [r for r in C if r not in small]
    for n, Z in (("price move under 5%", small), ("price move over 5%", big)): x = res(Z, ours, b1, 1); print(f"   {n}: {x[3]:.1f}% v {x[4]:.1f}%, {x[0]} of {x[1]}")
    import random; random.seed(1)
    dd = [abs(b1(r) / r["act"] - 1) - abs(ours(r) / r["act"] - 1) for r in C]; bs = sorted(avg(random.choices(dd, k=len(dd))) for _ in range(20000))
    print(f"   gain {100 * avg(dd):.1f} points; 95% range by redrawing quarters {100 * bs[500]:.1f} to {100 * bs[19500]:.1f}; middle gain {100 * st.median(dd):.1f}")

    print("5. FRAGILITY: each quarter dropped in turn, hardest chosen again each time")
    rank = ["skip", "caution", "caution (bar met, one flipped win loses it)", "worth building"]; W2 = []
    for m in (1, 2):
        w = []
        for i in range(len(C)):
            Z = C[:i] + C[i + 1:]; w.append(word(*res(Z, ours, riv(pick(Z)[m - 1]), m)))
        W2.append(w); print(f"   measure {m}:", {k: w.count(k) for k in sorted(set(w))})
    w = [min(z, key=rank.index) for z in zip(*W2)]; print("   the lower of the two:", {k: w.count(k) for k in sorted(set(w))})
    d = sorted(abs(abs(ours(r) / r["act"] - 1) - abs(riv(hard[0])(r) / r["act"] - 1)) * 100 for r in C); print(f"   quarters decided by less than half a point: {sum(x < .5 for x in d)}; by less than one point: {sum(x < 1 for x in d)}")
    for k in (17, 19, 20): print(f"   with {k} wins of 26:", word(k, 26, 7, miss(C, ours, 1), miss(C, riv(hard[0]), 1)))
    for lim in (4, 7, 8, 10, 14):
        Z = [r for r in X if not r["mid"] and not r["off"] and r["lead"] >= lim]; h = pick(Z)
        print(f"   lead at least {lim} days: n {len(Z)}", *[f"{x[0]} of {x[1]}, {x[3]:.1f} v {x[4]:.1f}, {word(*x)}" for x in (res(Z, ours, riv(h[m - 1]), m) for m in (1, 2))], sep=" | ")
    with open(H / "data/review_periods.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow("quarter lead tot income ours last hard1 hard2 win1 win2".split())
        for r in C: w.writerow([name(r["t"]), r["lead"], round(r["tot"], 4), round(r["act"]), round(ours(r)), round(b1(r)), *[round(riv(h)(r)) for h in hard], *[abs(ours(r) - r["act"]) < abs(riv(h)(r) - r["act"]) for h in hard]])

    print("6. PAPERS: every table total and traded line looked for again in the text, with tonnes and price side by side")
    ok = [0, 0]; miss_ = []
    for (t, c), x in sorted(ytd.items()):
        txt = re.sub(r"\s+", " ", (H / f"data/docs/report_{name(t)}.pdf.txt").read_text(encoding="utf-8"))
        for i, (q, v) in enumerate(((x[0] + x[1], x[2] + x[3]), (x[1], x[3]))):
            hit = any(re.search(rf"(?<![\d,]){q:,.0f} {p:,.2f}(?!\d)", txt) for p in [round(1000 * v / q, 2) + e / 100 for e in range(-60, 61)])
            ok[i] += hit
            if not hit: miss_.append((name(t), c, ("total", "traded")[i]))
    print(f"   of {len(ytd)} columns: totals {ok[0]}, traded {ok[1]}; not found by machine: {len(miss_)}", miss_)
    no = []
    for t, n in note.items():
        x = (H / f"data/docs/notice_{name(t)}.pdf.txt").read_text(encoding="utf-8")
        if not all(re.search(rf"(?<![\d,.]){v / 10:,.0f}(?![\d,])", x) for v in (n[0], n[0] + n[1])): no.append(name(t))
    print(f"   notices: own and total tonnes found in {len(note) - len(no)} of {len(note)}; not: {no}")
    M = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
    bad = []
    for (k, t), d in filed.items():
        p = H / f"data/docs/{k}_{name(t)}.pdf.txt"
        if not p.exists(): continue
        s = re.sub(r"\s+", "", p.read_text(encoding="utf-8")); ds = {dt.date(int(y), M[m], int(a)) for a, m, y in re.findall(r"(\d{1,2})(" + "|".join(M) + r")(20\d\d)", s) if 0 < int(a) < 29 or (0 < int(a) < 31 and m != "February") or (int(a) == 31 and m in "January March May July August October December")}
        if not any(0 <= (d - e).days <= 3 for e in ds): bad.append(f"{k} {name(t)}")
    import email.utils as eu
    late = []; seen = 0
    link = {r["link"]: (r["kind"], T(r["year"], r["quarter"])) for r in R("documents.csv")}
    for r in csv.reader(open(H / "requests_log.csv", encoding="utf-8")):
        if len(r) > 6 and r[3] in link and "GMT" in r[6]:
            seen += 1; d = (eu.parsedate_to_datetime(r[6]) + dt.timedelta(hours=8)).date(); k = link[r[3]]
            if d != filed[k]: late.append(f"{k[0]} {name(k[1])} {(d - filed[k]).days:+d} days")
    print(f"   the exchange's own file stamp (Hong Kong day) against the filing day used: {seen} compared; different: {late}")
    print("   filing day at most 3 days after a day printed in the paper itself; not so for:", bad)


if __name__ == "__main__":
    main()
