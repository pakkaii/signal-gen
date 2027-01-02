"""Scores the frozen rule. Reads data/tables.csv, notices.csv, yancoal.csv, plan.csv, prices_q.csv, documents.csv. Prints averages and wins only;
quarter by quarter goes to data/out_periods.csv (not tracked)."""
import csv, datetime as dt, itertools, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
rd = lambda p: list(csv.DictReader(open(H / p, encoding="utf-8")))
Q = lambda y, k: y * 4 + k - 1
nm = lambda q: f"{q // 4}Q{q % 4 + 1}"
mean = lambda x: sum(x) / len(x)
day = {(r["kind"], Q(int(r["year"]), int(r["quarter"]))): dt.date.fromisoformat(r["date"]) for r in rd("documents.csv")}
KEYS = "own_t tr_t own_inc tr_inc aus_inc".split()
tab = {}
for r in rd("data/tables.csv"):
    tab[(Q(int(r["year"]), int(r["quarter"])), r["column"])] = {k: float(r[k] or 0) for k in KEYS}
nytd = {Q(int(r["year"]), int(r["quarter"])): float(r["own_ytd"]) for r in rd("data/notices.csv") if r["own_ytd"]}
notice = {Q(int(r["year"]), int(r["quarter"])): (float(r["own"]), float(r["total"]) - float(r["own"])) for r in rd("data/notices.csv")}
yanc = {Q(int(r["year"]), int(r["quarter"])): float(r["price_aud"]) for r in rd("data/yancoal.csv") if r["price_aud"]}
plan = {int(r["year"]): (float(r["own_plan_kt"]), dt.date.fromisoformat(r["printed"])) for r in rd("data/plan.csv")}
px = {}
for r in rd("data/prices_q.csv"):
    px[Q(int(r["quarter"][:4]), int(r["quarter"][-1]))] = {
        "coke": float(r["coke"]) if int(r["coke_months"]) >= 2 else None, "power": float(r["power"]) if int(r["power_months"]) >= 2 else None,
        "wb": float(r["wb_usd"]) * float(r["usdcny"]), "usd": float(r["usdcny"]), "aud": float(r["audcny"])}


def leg(q, v):       # year to date at quarter q: first print, or year-ago column a year later
    return (tab.get((q, "cur")), day.get(("report", q))) if v == "first" else (tab.get((q + 4, "prev")), day.get(("report", q + 4)))


def minus(a, b):
    return {k: a[k] - b[k] for k in KEYS}


def gap(x, q):
    return abs(x["own_t"] + x["tr_t"] - sum(notice[q])) / sum(notice[q])


def footing(q):
    """frozen_amendment.json: does this paper stand on another footing than the one before? Own coal, seen from the notice's own year to date."""
    if q not in nytd or q % 4 == 0:
        return False
    o = notice[q][0]
    return abs(nytd[q] - o - tab[(q - 1, "cur")]["own_t"]) > .05 * o or abs(nytd[q] - tab[(q, "cur")]["own_t"]) > .25 * o


def known(q, D):
    """quarter q as it could be worked out from papers printed by day D -> figures, quarters its price refers to"""
    ok = lambda q, v: (lambda a: a[0] if a[0] and a[1] and a[1] <= D else None)(leg(q, v))
    k = q % 4
    if k == 0:
        x = ok(q, "re") or ok(q, "first")
        return (x, [q]) if x else None
    a, b, c, d = ok(q, "re"), ok(q - 1, "re"), ok(q, "first"), ok(q - 1, "first")
    if a and b:
        return minus(a, b), [q]
    if not c:
        return None
    P = [minus(c, z) for z in (d, b) if z]
    if not footing(q):
        return (P[0], [q]) if P else None
    P.sort(key=lambda x: gap(x, q))
    if P and gap(P[0], q) <= .05:
        return P[0], [q]
    o, t = notice[q]
    po, pt = c["own_inc"] / c["own_t"], (c["tr_inc"] / c["tr_t"] if c["tr_t"] else c["own_inc"] / c["own_t"])
    return {"own_t": o, "tr_t": t, "own_inc": o * po, "tr_inc": t * pt, "aus_inc": 0}, list(range(q - k, q + 1))


def g(s, q, refs):
    a, b = px[q][s], [px[r][s] for r in refs]
    if a is None or None in b:
        s = "wb"; a, b = px[q][s], [px[r][s] for r in refs]
    return a / mean(b)


def setup(q):
    D = day[("notice", q)]
    k = known(q - 1, D)
    if not k:
        return None
    L, refs = k
    T = tab[(q - 1, "cur")]
    a = T["aus_inc"] / T["own_inc"]
    po = L["own_inc"] / L["own_t"]
    pt = L["tr_inc"] / L["tr_t"] if L["tr_t"] > 0 else 0
    if not .5 * po <= pt <= 2 * po:
        pt = T["tr_inc"] / T["tr_t"] if T["tr_t"] > 0 else 0
        if not .5 * po <= pt <= 2 * po:
            pt = po
    return D, L, refs, a, po, pt


def ours(q):
    s = setup(q)
    if not s:
        return None
    D, L, refs, a, po, pt = s
    o, t = notice[q]
    dom = lambda r=refs: (g("coke", q, r) + g("power", q, r)) / 2
    wb = g("wb", q, refs); pw = g("power", q, refs)
    yp = lambda x: yanc.get(x) if day.get(("yancoal", x), dt.date.max) <= D else None
    au = yp(q) / yp(q - 1) * g("aud", q, refs) if refs == [q - 1] and yp(q) and yp(q - 1) else wb
    f = lambda go, gt: o * po * go + t * pt * gt
    G = a * au + (1 - a) * dom()
    I, N = L["own_inc"] + L["tr_inc"], L["own_t"] + L["tr_t"]
    out = {"OURS": f(G, pw), "B1 last prices x new tonnes": f(1, 1), "B2 one average price x total tonnes": I / N * (o + t), "B3 B2 x power coal": I / N * (o + t) * pw,
           "B4 World Bank for everything": f(wb, wb), "B5 no Australian part": f(dom(), pw), "B6 half of every price move": f(1 + (G - 1) / 2, 1 + (pw - 1) / 2),
           "B7 World Bank instead of Yancoal": f(a * wb + (1 - a) * dom(), pw), "B8 no own/traded split": I / N * (o + t) * (L["own_inc"] * G + L["tr_inc"] * pw) / I}
    four = [known(q - i, D) for i in (1, 2, 3, 4)]
    four = [x[0] for x in four if x]
    out["B9 average price of four quarters"] = sum(x["own_inc"] + x["tr_inc"] for x in four) / sum(x["own_t"] + x["tr_t"] for x in four) * (o + t)
    y = known(q - 4, D)
    if y:
        y = y[0]; out["B10 year ago x growth of tonnes"] = (y["own_inc"] + y["tr_inc"]) / (y["own_t"] + y["tr_t"]) * (o + t)
    return out, refs, au != wb


STEPS = ["none", "power", "coking", "mean of both", "World Bank", "blend", "half blend", "US dollar", "Australian dollar"]


def rivals(q):
    D, L, refs, a, po, pt = setup(q)
    share = L["own_inc"] / (L["own_inc"] + L["tr_inc"])
    hist = {}
    for r in range(q - 13, q):
        x = known(r, D) if r in px else None
        if x and x[0]["own_inc"] > 0:
            hist[r] = (x[0]["own_inc"] + x[0]["tr_inc"], x[1])

    def step(s, r):
        if s == "none": return 1
        if s == "power": return g("power", q, r)
        if s == "coking": return g("coke", q, r)
        d = (g("power", q, r) + g("coke", q, r)) / 2
        if s == "mean of both": return d
        if s == "World Bank": return g("wb", q, r)
        if s == "US dollar": return g("usd", q, r)
        if s == "Australian dollar": return g("aud", q, r)
        b = share * (a * g("wb", q, r) + (1 - a) * d) + (1 - share) * g("power", q, r)
        return b if s == "blend" else 1 + (b - 1) / 2
    out = {}
    for s in STEPS:
        J = {r: v * step(s, rr) for r, (v, rr) in hist.items()}
        av = lambda rs: (lambda x: mean(x) if x else None)([J[r] for r in rs if r in J])
        last = J[q - 1]
        B = {"last quarter": last, **{f"average of last {n}": av(range(q - n, q)) for n in (2, 3, 4, 6, 8)}}
        ya = J.get(q - 4, last)
        y = {"year ago": ya, "same quarter of 2 years": av([q - 4, q - 8]) or last, "same quarter of 3 years": av([q - 4, q - 8, q - 12]) or last,
             "year ago x latest growth": ya * last / J[q - 5] if q - 5 in J else ya, "last x season": last * J[q - 4] / J[q - 5] if q - 5 in J and q - 4 in J else last}
        z = [J[q - i] / J[q - i - 1] for i in (4, 8) if q - i in J and q - i - 1 in J]
        y2 = {"last x season of 2 years": last * mean(z) if z else last}
        k = q % 4
        pl = plan.get(q // 4)
        if pl and pl[1] <= D:
            T = tab.get((q - 1, "cur")) if k else None
            left = (pl[0] - (T["own_t"] if k else 0)) / (4 - k)
            G = left * po * step(s, refs) + L["tr_inc"] * step(s, refs)
        else:
            G = last
        F = {**B, **y, **y2}
        F.update({f"half {b}, half {c}": (B[b] + y[c]) / 2 for b in B for c in y})
        F.update({"half plan, half " + b: (v + G) / 2 for b, v in {**B, **y, **y2}.items()})
        F["yearly plan"] = G
        for b, v in F.items():
            out[(b, s)] = v
    return out


def verdict(w, n, l8, mo, mr):
    if n < 12: return "too few"
    f = lambda w, l: w / n >= .7 and l >= 5 and mo < mr
    if f(w, l8): return "worth building" if f(w - 1, l8 - 1) else "caution (one flipped win loses the bar)"
    return "caution" if mo <= .9 * mr and w / n >= .5 else "skip"


def main():
    A, rows = {}, []
    for q in range(Q(2015, 3), Q(2026, 3) + 1):
        if q not in notice or (q, "cur") not in tab:
            print("missing", nm(q)); continue
        x = tab[(q, "cur")] if q % 4 == 0 else minus(tab[(q, "cur")], tab[(q - 1, "cur")])
        o = ours(q)
        if not o: print("no base", nm(q)); continue
        gp = 1 if footing(q) else 0
        act = x
        if gp:                                     # only for the extra view: newest footing in print today
            k = known(q, dt.date(2027, 1, 1)); act = k[0]
        y = q // 4
        lead = (day[("report", q)] - day[("notice", q)]).days
        tot = gap(x, q)
        rows.append(dict(q=q, tot=tot, act=act["own_inc"] + act["tr_inc"], gap=gp, lead=lead, mid=2020 <= y <= 2023, ok=gp <= .05 and lead >= 5, f=o[0], refs=o[1], yp=o[2], r=rivals(q)))
    C = [r for r in rows if r["ok"] and not r["mid"]]
    print("quarters worked out", len(rows), "| counted", len(C), "| left out for footing (all years)", sum(r["gap"] > .05 for r in rows), "| for lead", sum(r["lead"] < 5 for r in rows),
          "| counted with Yancoal's own price", sum(r["yp"] for r in C), "| lead", min(r["lead"] for r in C), "to", max(r["lead"] for r in C), "days")
    names = list(C[0]["r"])
    miss = lambda R, f, m: mean([abs(f(r) - r["act"]) / (r["act"] if m == 0 else 1) for r in R]) / (1 if m == 0 else mean([r["act"] for r in R]))
    O = lambda r: r["f"]["OURS"]
    hard = []
    for m in (0, 1):
        rank = sorted(names, key=lambda n: miss(C, lambda r: r["r"][n], m))
        a = rank[0]; b = next(n for n in rank if n[0] != a[0])
        duo = ("average of the two hardest", f"{a} + {b}")
        for r in rows: r["r"][duo] = (r["r"][a] + r["r"][b]) / 2
        h = min([a, duo], key=lambda n: miss(C, lambda r: r["r"][n], m))
        hard.append(h)
        print(f"\n== measure {m + 1}: {'share of the quarter itself' if m == 0 else 'share of the average quarter'} ==")
        print("hardest without the notice:", h)
        for n in rank[:8]: print(f"   {100 * miss(C, lambda r: r['r'][n], m):5.1f}%  {n[0]} | {n[1]}")
        print(f"   plain: last quarter {100 * miss(C, lambda r: r['r'][('last quarter', 'none')], m):.1f}%, year ago {100 * miss(C, lambda r: r['r'][('year ago', 'none')], m):.1f}%, plan {100 * miss(C, lambda r: r['r'][('yearly plan', 'none')], m):.1f}%")

        def line(t, R, f=O, riv=None):
            riv = riv or (lambda r: r["r"][h])
            if not R: return
            w = [abs(f(r) - r["act"]) < abs(riv(r) - r["act"]) for r in R]
            mo, mr = miss(R, f, m), miss(R, riv, m)
            print(f"  {t:<52} {sum(w):>2} of {len(w):<2} last8 {sum(w[-8:])}  {100 * mo:5.1f}% vs {100 * mr:5.1f}%  {verdict(sum(w), len(w), sum(w[-8:]), mo, mr)}")
        line("VERDICT: ours v hardest, counted", C)
        B1 = lambda r: r["f"]["B1 last prices x new tonnes"]
        line("SECOND QUESTION: ours v last prices x new tonnes", C, riv=B1)
        line("  the same, half the price move", C, f=lambda r: r["f"]["B6 half of every price move"], riv=B1)
        print(" views (ours v hardest)")
        S = set("2015Q3 2015Q4 2016Q1 2016Q3 2016Q4 2017Q3 2018Q3 2025Q3 2025Q4 2026Q1 2026Q3".split())
        V = {"last 8": C[-8:], "before 2020": [r for r in C if r["q"] < 8080], "from 2024": [r for r in C if r["q"] > 8080], "2020 to 2023 (not counted)": [r for r in rows if r["mid"] and r["ok"]],
             "counted and 2020 to 2023": [r for r in rows if r["ok"]], "without quarters the scouts saw on both sides": [r for r in C if nm(r["q"]) not in S],
             "without quarters needing a stand-in price": [r for r in C if r["q"] > Q(2016, 1)], "without July to December 2017 (Coal & Allied)": [r for r in C if r["q"] not in (Q(2017, 3), Q(2017, 4))],
             "January-March and July-September": [r for r in C if r["q"] % 2 == 0], "April-June and October-December": [r for r in C if r["q"] % 2],
             "first wording of the 5% rule (all tonnes)": [r for r in C if r["tot"] <= .05],
             "with the quarters left out for footing or lead": [r for r in rows if not r["mid"]]}
        for t, R in V.items(): line(t, R)
        print(" second question in the same views (ours v last prices x new tonnes)")
        for t, R in V.items(): line(t, R, riv=B1)
        lo = []
        for i in range(len(C)):
            R = C[:i] + C[i + 1:]; w = [abs(O(r) - r["act"]) < abs(r["r"][h] - r["act"]) for r in R]
            lo.append((verdict(sum(w), len(w), sum(w[-8:]), miss(R, O, m), miss(R, lambda r: r["r"][h], m)), miss(R, O, m) / miss(R, lambda r: r["r"][h], m)))
        print(" leaving out any one quarter: verdicts", {v: sum(x[0] == v for x in lo) for v in {x[0] for x in lo}}, f"our miss / rival's {min(x[1] for x in lo):.2f} to {max(x[1] for x in lo):.2f}")
        print(" grade B: every shorter form v hardest without the notice")
        for n in C[0]["f"]:
            line(n, [r for r in C if n in r["f"]], f=lambda r: r["f"][n])
        print(" grade B: ours v each shorter form")
        for n in C[0]["f"]:
            if n != "OURS": line(n, [r for r in C if n in r["f"]], riv=lambda r: r["f"][n])
    with open(H / "data/out_periods.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); fn = list(C[-1]["f"])
        w.writerow(["quarter", "counted", "lead", "gap", "actual", *fn, "hard1", "hard2", "yancoal_price", "refs"])
        for r in rows:
            w.writerow([nm(r["q"]), r["ok"] and not r["mid"], r["lead"], round(r["tot"], 4), round(r["act"]), *[round(r["f"].get(n, 0)) for n in fn], *[round(r["r"][h]) for h in hard], r["yp"], len(r["refs"])])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main()
