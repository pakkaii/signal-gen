"""score.py: rules in frozen_choices.json. Reads litres.csv, service.csv, flights.csv, guidance.csv, part.csv; prints the scores."""
import calendar, csv, datetime as dt, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
D = dt.date.fromisoformat
def rows(n):
    f = H / n if (H / n).exists() else H / "data" / n                                # company figures are kept local, in data/
    return list(csv.DictReader(open(f, encoding="utf-8"))) if f.exists() else []
W = {"bkk_int": 34000, "dmk_int": 10000, "bkk_dom": 4000, "dmk_dom": 4000}          # litres per flight, our estimate
W2 = {"bkk_int": 28000, "dmk_int": 28000, "bkk_dom": 4000, "dmk_dom": 4000}
START, SEEN = [D("2015-03-31")], {D("2016-09-30"), D("2026-09-30")}
CELLS = list(W)
def back(p, k):                                                                     # quarter end k quarters earlier
    y, m = p.year, p.month - 3 * k
    while m < 1: y -= 1; m += 12
    return dt.date(y, m, calendar.monthrange(y, m)[1])
def days(p): return (p - back(p, 1)).days
def covid(p): return 2020 <= p.year <= 2023
mean = lambda v: sum(v) / len(v)

lit = {D(r["period_end"]): r for r in rows("litres.csv")}
L = {p: float(r["litres_m"]) for p, r in lit.items()}
S = {D(r["period_end"]): float(r["service_m"]) for r in rows("service.csv")}
fl = {D(r["period_end"]): r for r in rows("flights.csv")}
F = {p: {c: float(r["air_" + c]) for c in CELLS} for p, r in fl.items()}
P = {p: {c: float(r["pax_" + c]) for c in CELLS} for p, r in fl.items()}
gd, part = rows("guidance.csv"), rows("part.csv")

def noflight(X, p):
    """Every simple forecast from the figure's own past. X holds only quarters already printed."""
    a, b, e, z = back(p, 1), back(p, 4), back(p, 5), back(p, 8); f = {}
    def put(k, fn):
        try: f[k] = fn()
        except (KeyError, ZeroDivisionError): f[k] = None
    g = lambda k: X[back(p, k)] / X[back(p, k + 4)]
    put("R1 last quarter", lambda: X[a]); put("R2 year ago", lambda: X[b])
    put("R3 year ago x latest growth", lambda: X[b] * g(1))
    put("R4 half year ago, half last quarter", lambda: (X[a] + X[b]) / 2)
    put("R12 year ago x half latest growth", lambda: X[b] * (1 + g(1)) / 2)
    put("R13 year ago x average growth of 2", lambda: X[b] * mean([g(1), g(2)]))
    put("R14 year ago x average growth of 4", lambda: X[b] * mean([g(k) for k in (1, 2, 3, 4)]))
    put("R15 year ago x growth of last four together", lambda: X[b] * sum(X[back(p, k)] for k in (1, 2, 3, 4)) / sum(X[back(p, k)] for k in (5, 6, 7, 8)))
    put("R16 two years ago x growth, same quarter", lambda: X[b] * X[b] / X[z])
    put("R17 average of one and two years ago", lambda: (X[b] + X[z]) / 2)
    def season(skip):
        v = [X[q] / X[back(q, 1)] for q in (back(p, 4 * k) for k in range(1, 12)) if q in X and back(q, 1) in X and not (skip and covid(q))]
        return X[a] * mean(v[:3]) if v else X[None]
    put("R5 last quarter x usual season (3 years)", lambda: season(False)); put("R5b the same, 2020-2023 left out", lambda: season(True))
    for n in (3, 4, 6): put(f"R{ {3: 6, 4: 7, 6: 8}[n]} average of last {n}", lambda n=n: mean([X[back(p, k)] for k in range(1, n + 1)]))
    def share(n):                                                                    # smooth level x usual size of this quarter against the average of its four
        v = [X[q] / mean([X[back(q, k)] for k in (0, 1, 2, 3)]) for q in (back(p, 4 * k) for k in range(1, 12)) if all(back(q, k) in X for k in range(4))][:3]
        lev = mean([X[back(p, k)] for k in range(1, n + 1)]); return lev * mean(v) if v else X[None]
    put("R9 average of last 4 x usual share", lambda: share(4))
    A, B = f["R3 year ago x latest growth"], f["R5 last quarter x usual season (3 years)"]
    put("R18 half R3, half R5", lambda: (A + B) / 2 if A and B else X[None])
    C = f["R15 year ago x growth of last four together"]
    put("R19 half R3, half R15", lambda: (A + C) / 2 if A and C else X[None])
    for k in list(f):                                                               # the free calendar step: days in the quarter
        if f[k] and k.startswith(("R2 ", "R3 ", "R12 ", "R13 ", "R14 ", "R15 ")): f[k + " x days"] = f[k] * days(p) / days(b)
    if f["R1 last quarter"]: f["R1 last quarter x days"] = X[a] * days(p) / days(a)
    return f

def company(p, fd):
    """Forecasts from the company's own outlook and its own early part-quarter volume, newest in print on the forecast date."""
    b, f = back(p, 4), {}; y = p.year
    Q = [dt.date(y, m, calendar.monthrange(y, m)[1]) for m in (3, 6, 9, 12)]; OLD = [back(q, 4) for q in Q]
    g = sorted((r for r in gd if int(r["year"]) == y and D(r["published"]) <= fd), key=lambda r: r["published"])
    r3 = L[b] * L[back(p, 1)] / L[back(p, 5)] if back(p, 5) in L else None
    if g and all(q in L for q in OLD):
        g = g[-1]; T = float(g["target_m"]) if g["target_m"] else sum(L[q] for q in OLD) * (1 + float(g["growth"]))
        f["G1 yearly target x last year's share"] = L[b] * T / sum(L[q] for q in OLD)
        left = [q for q in Q if q >= p]; done = sum(L[q] for q in Q if q < p)
        f["G2 target less what is done"] = (T - done) * L[b] / sum(L[back(q, 4)] for q in left)
        if r3: f["G3 half G1, half R3"] = (f["G1 yearly target x last year's share"] + r3) / 2; f["G4 half G2, half R3"] = (f["G2 target less what is done"] + r3) / 2
    h = sorted((r for r in part if D(r["period_end"]) == p and D(r["published"]) <= fd), key=lambda r: r["published"])
    if h:
        h = h[-1]; n = int(h["months"]); inq = float(h["ytd_m"]) - sum(L[q] for q in Q if q < p)
        d = sum(calendar.monthrange(y, p.month - 2 + i)[1] for i in range(n))
        f["C2 printed months x days"] = inq * days(p) / d
        if h["ytd_growth"]: f["C1 year ago x printed growth to date"] = L[b] * (1 + float(h["ytd_growth"]))
        if h["same_months_year_ago_m"]: f["C3 year ago x growth of printed months"] = L[b] * inq / float(h["same_months_year_ago_m"])
    return f

def flightform(X, p):
    a, b, e = back(p, 1), back(p, 4), back(p, 5); f = {}
    s = lambda q, w=W, T=F, c=CELLS: sum(w[k] * T[q][k] for k in c)
    one = dict.fromkeys(CELLS, 1)
    f["M year ago x weighted flights"] = X[b] * s(p) / s(b)
    f["S1 one weight for all international"] = X[b] * s(p, W2) / s(b, W2)
    if a in F and e in F and a in X and e in X: f["S2 M x last quarter's drift in litres a flight"] = f["M year ago x weighted flights"] * (X[a] / X[e]) / (s(a) / s(e))
    if a in F: f["S3 last quarter x weighted flights"] = X[a] * s(p) / s(a)
    f["B1 total flights"] = X[b] * s(p, one) / s(b, one)
    f["B2 Suvarnabhumi only"] = X[b] * s(p, W, F, ["bkk_int", "bkk_dom"]) / s(b, W, F, ["bkk_int", "bkk_dom"])
    f["B3 Don Mueang only"] = X[b] * s(p, W, F, ["dmk_int", "dmk_dom"]) / s(b, W, F, ["dmk_int", "dmk_dom"])
    f["B4 total passengers"] = X[b] * s(p, one, P) / s(b, one, P)
    f["B5 international passengers"] = X[b] * s(p, one, P, ["bkk_int", "dmk_int"]) / s(b, one, P, ["bkk_int", "dmk_int"])
    f["B6 international flights only"] = X[b] * s(p, one, F, ["bkk_int", "dmk_int"]) / s(b, one, F, ["bkk_int", "dmk_int"])
    f["B7 Suvarnabhumi total flights"] = X[b] * s(p, one, F, ["bkk_int", "bkk_dom"]) / s(b, one, F, ["bkk_int", "bkk_dom"])
    return f

def verdict(m, h):                                                                  # lists of misses, in time order
    n = len(m); w = sum(x < y for x, y in zip(m, h)); w8 = sum(x < y for x, y in zip(m[-8:], h[-8:]))
    if n < 12: return "too few"
    if w >= .7 * n and w8 >= 5 and mean(m) < mean(h): return "worth building"
    if mean(m) <= .9 * mean(h) and w >= n / 2: return "caution"
    return "skip"

def run(name, X, make):
    print(f"\n===== {name}")
    res, bad = [], []
    for p in sorted(X):
        if p < START[0] or covid(p): continue
        r = fl.get(p)
        if not r or not r["forecast_date"]: bad.append((str(p), "no dated traffic file with the split")); continue
        fd, rel, prev = D(r["forecast_date"]), D(lit[p]["results_date"]), D(lit[back(p, 1)]["results_date"]) if back(p, 1) in lit and lit[back(p, 1)]["results_date"] else None
        if (rel - fd).days < 5: bad.append((str(p), f"traffic file {fd}, results {rel}")); continue
        if prev and prev >= fd: bad.append((str(p), "previous quarter not yet printed")); continue
        if back(p, 4) not in X or back(p, 4) not in F: bad.append((str(p), "no year-ago figure")); continue
        past = {q: v for q, v in X.items() if q < p}
        riv, com, ours = make(p, past, fd); res.append((p, (rel - fd).days, X[p], riv, com, ours))
    n = len(res); print("counted", n, "| left out:", bad)
    if not n: return
    ld = sorted(x[1] for x in res); print("lead in days: shortest", ld[0], "middle", ld[n // 2], "longest", ld[-1])
    err = lambda v, x: abs(v / x - 1) * 100
    names = [k for k in dict.fromkeys(k for x in res for k in x[3]) if all(x[3].get(k) for x in res)]
    gaps = [k for k in dict.fromkeys(k for x in res for k in x[3]) if k not in names]
    miss = {k: [err(x[3][k], x[2]) for x in res] for k in names}
    base = min(names, key=lambda k: mean(miss[k])); print("best always-available rival:", base, f"{mean(miss[base]):.2f}%", "| rivals with a gap:", [(k, sum(bool(x[3].get(k)) for x in res)) for k in gaps])
    for k in gaps: miss[k + f" [else {base[:3].strip()}]"] = [err(x[3].get(k) or x[3][base], x[2]) for x in res]
    cn = list(dict.fromkeys(k for x in res for k in x[4]))
    for k in cn: miss[k + f" [else {base[:3].strip()}]"] = [err(x[4].get(k) or x[3][base], x[2]) for x in res]
    for c in [k for k in cn if k.startswith("C")]:
        for g in [k for k in cn if k.startswith("G")]: miss[f"{c[:2]} else {g[:2]} else {base[:3].strip()}"] = [err(x[4].get(c) or x[4].get(g) or x[3][base], x[2]) for x in res]
    hard = min(miss, key=lambda k: mean(miss[k])); on = [k for k in dict.fromkeys(k for x in res for k in x[5])]
    our = {k: [err(x[5][k], x[2]) if x[5].get(k) else None for x in res] for k in on}; M = our[on[0]]; Hm = miss[hard]
    ps = [x[0] for x in res]; views = {"all": range(n), "to 2019": [i for i in range(n) if ps[i].year < 2020], "from 2024": [i for i in range(n) if ps[i].year > 2023], "last 8": range(max(0, n - 8), n), "without partly seen": [i for i in range(n) if ps[i] not in SEEN]}
    print("HARDEST:", hard)
    print(f"{'':52}" + "".join(f"{v:>22}" for v in views))
    for grp, tab in (("ours and shorter forms (grade B)", our), ("rivals without flights (grade A)", dict(sorted(miss.items(), key=lambda t: mean(t[1]))))):
        print("--", grp)
        for k, v in tab.items():
            s = ""
            for ix in views.values():
                t = [(M[i], v[i]) for i in ix if v[i] is not None]; s += f"{f'{mean([b for _, b in t]):.2f}%  M {sum(a < b for a, b in t)}/{len(t)}' if t else '-':>22}"
            print(f"{k[:51]:52}" + s)
    print("VERDICT, grade A:", verdict(M, Hm))
    i2 = views["without partly seen"]; print("without partly seen:", verdict([M[i] for i in i2], [Hm[i] for i in i2]))
    full = [k for k in on[1:] if None not in our[k] and k[0] in "SB"]; hb = min(full, key=lambda k: mean(our[k])); print("grade B, hardest of all other flight forms:", hb, verdict(M, our[hb]), f"{sum(a < b for a, b in zip(M, our[hb]))}/{n}")
    print("each other flight form against the hardest rival:", {k[:2]: verdict(our[k], Hm) for k in full})
    out = [(str(ps[i]), verdict(M[:i] + M[i + 1:], Hm[:i] + Hm[i + 1:])) for i in range(n)]; print("one quarter removed, verdicts that change:", [o for o in out if o[1] != verdict(M, Hm)])
    w = [i for i in range(n) if M[i] < Hm[i]]
    if w:
        fv = set()
        for i in w: m2, h2 = M[:], Hm[:]; m2[i], h2[i] = h2[i], m2[i]; fv.add(verdict(m2, h2))
        print("one win flipped gives:", fv)
    e2 = sum((x[5][on[0]] > x[3]["R2 year ago"]) == (x[2] > x[3]["R2 year ago"]) for x in res); print("right side of a year ago:", e2, "of", n, "| average signed error of M:", f"{mean([(x[5][on[0]] / x[2] - 1) * 100 for x in res]):+.2f}%")
    (H / "data").mkdir(exist_ok=True)
    with open(H / "data" / f"scores_{name.split()[0]}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["period_end", "lead", "actual"] + on + ["miss " + k for k in on] + ["miss " + k for k in miss])
        for i, x in enumerate(res): w.writerow([x[0], x[1], x[2]] + [x[5].get(k) for k in on] + [our[k][i] for k in on] + [miss[k][i] for k in miss])
    print("quarter, M's miss, hardest rival's miss:", ", ".join(f"{str(ps[i])[:7]} {M[i]:.1f}/{Hm[i]:.1f}" for i in range(n)))
    return base

def litres(p, X, fd):
    c = company(p, fd); return noflight(X, p), c, flightform(X, p)
def service(p, X, fd):
    a = back(p, 1); fee = X[a] / L[a]; PL = {q: v for q, v in L.items() if q < p}
    riv = noflight(X, p)
    for k, v in noflight(PL, p).items(): riv[k.split(" ")[0] + "L " + k.split(" ", 1)[1] + " in litres x fee"] = v and v * fee
    ff = flightform(PL, p); ours = {"M litres forecast x last quarter's fee": ff["M year ago x weighted flights"] * fee}
    ours["S1 year-ago revenue x weighted flights"] = flightform(X, p)["M year ago x weighted flights"]
    for k, v in ff.items():
        if k[0] == "B": ours[k + " x fee"] = v * fee
    return riv, {k: v * fee for k, v in company(p, fd).items()}, ours
if __name__ == "__main__":
    run("litres (verdict)", L, litres)
    if S: run("service revenue (second figure)", S, service)
    START[0] = D("2014-03-31"); run("wider_litres with 2014, read from later reports (for information)", L, litres)
