"""Scores the frozen rule. Reads documents.csv and, from data/: revenue.csv (year quarter ytd comp), tonnes.csv (year quarter + five cargoes + total, and the same with _c for the
year-ago column), fees.csv (year + service income by cargo + other), scope.csv (year quarter reason: quarters not counted), early.csv (year quarter value printed: quarters first
printed in another paper), the coal price of c_yankuang_coal. Prints averages and wins only; quarter by quarter goes to data/out_periods.csv (not tracked)."""
import csv, datetime as dt, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
rd = lambda p: list(csv.DictReader(open(H / p, encoding="utf-8")))
Q = lambda y, k: y * 4 + k - 1
mean = lambda x: sum(x) / len(x)
K = "coal ore oil container general total".split(); C5 = K[:5]
key = lambda r: Q(int(r["year"]), int(r["quarter"]))
day = {(r["kind"], key(r)): dt.date.fromisoformat(r["date"]) for r in rd("documents.csv")}
NEVER = dt.date.max
rev = {key(r): {"first": float(r["ytd"]), "comp": float(r["comp"])} for r in rd("data/revenue.csv")}
ton = {key(r): {"first": {k: float(r[k]) for k in K}, "comp": {k: float(r[k + "_c"]) for k in K}} for r in rd("data/tonnes.csv")}
fees = {int(r["year"]): {k: float(r[k]) for k in C5 + ["other"]} for r in rd("data/fees.csv")}
scope = {key(r): r["reason"] for r in rd("data/scope.csv")}
early = {key(r): (float(r["value"]), dt.date.fromisoformat(r["printed"])) for r in rd("data/early.csv")}
PO = "Qinhuangdao Caofeidian Huanghua".split()                 # frozen_amendment.json: two more shorter forms, grade B only
port = {key(r): {"first": {k: float(r[k]) for k in PO}, "comp": {k: float(r[k + "_c"]) for k in PO}} for r in rd("data/ports.csv")}
region = {int(r["year"]): (float(r["Qinhuangdao"]), float(r["others"])) for r in rd("data/regions.csv")}
px = {}
for r in rd("../c_yankuang_coal/data/prices_q.csv"):
    px[Q(int(r["quarter"][:4]), int(r["quarter"][-1]))] = (float(r["power"]) if int(r["power_months"]) >= 2 else None, float(r["wb_usd"]) * float(r["usdcny"]))


def leg(tab, kind, q, v, D):
    """year to date at q: 'first' = own paper, 'comp' = year-ago column one year later; None if not in print on day D"""
    z = q if v == "first" else q + 4
    return tab[z][v] if z in tab and day.get((kind, z), NEVER) <= D else None


def sub(a, b):
    return {k: a[k] - b[k] for k in a} if isinstance(a, dict) else a - b


def half(x):
    return {k: v / 2 for k, v in x.items()} if isinstance(x, dict) else x / 2


size = lambda x: x["total"] if isinstance(x, dict) else x


def quarter(tab, kind, q, D):
    """one past quarter as it could be worked out from papers in print on day D -> value, stand-in used?"""
    if kind == "report" and q in early and early[q][1] <= D:
        return early[q][0], False
    def q_of(v):
        a = leg(tab, kind, q, v, D)
        if a is None or q % 4 == 0: return a
        if kind == "report" and q % 4 == 1 and v == "first" and q - 1 in early and early[q - 1][1] <= D and leg(tab, kind, q - 1, v, D) is None:
            return sub(a, early[q - 1][0])
        b = leg(tab, kind, q - 1, v, D)
        return None if b is None else sub(a, b)
    f, c = q_of("first"), q_of("comp")
    if f is not None and c is not None:
        a, b = leg(tab, kind, q, "first", D), leg(tab, kind, q, "comp", D)
        return (c if abs(size(b) / size(a) - 1) > .05 else f), False
    if f is not None or c is not None:
        return (f if f is not None else c), False
    e = q // 2 * 2 + 1                     # last quarter of the half-year
    for v in ("first", "comp"):
        a = leg(tab, kind, e, v, D); b = leg(tab, kind, e - 2, v, D) if e % 4 == 3 else 0
        if a is not None and b is not None:
            return half(sub(a, b) if e % 4 == 3 else a), True
    return None, True


def last_four(tab, kind, q, D):
    """the four quarters before q"""
    p = q - 1
    if p % 4 == 3: return leg(tab, kind, p, "first", D)
    fy = leg(tab, kind, p // 4 * 4 - 1, "first", D); a = leg(tab, kind, p, "first", D); c = tab[p]["comp"] if a is not None else None
    if a is None:                          # the English papers print no January-March 2017: not needed from July-September 2017 on
        return None
    return {k: a[k] + fy[k] - c[k] for k in a} if isinstance(a, dict) else a + fy - c


def fee(D):
    y = max(y for y in fees if day.get(("report", Q(y, 4)), NEVER) <= D)
    t = ton[Q(y, 4)]["first"]
    return y, {k: fees[y][k] / t[k] if t[k] else 0 for k in C5}


def price(q, rs):
    """growth-ready coal price: the same source on both sides"""
    i = 0 if px[q][0] and all(px[r][0] for r in rs) else 1
    return {r: px[r][i] for r in [q, *rs]}


def bases(X, q):
    """every base applied to a history X (quarter -> number); what is missing is left out or falls back on last quarter"""
    L = X[q - 1]; av = lambda rs: mean([X[r] for r in rs if r in X]) if any(r in X for r in rs) else L
    ya = X.get(q - 4, L)
    a = {"last quarter": L, **{f"average of last {n}": av(range(q - n, q)) for n in (2, 3, 4, 6, 8)}}
    b = {"year ago": ya, "same quarter of 2 years": av([q - 4, q - 8]), "same quarter of 3 years": av([q - 4, q - 8, q - 12]),
         "year ago x latest growth": ya * L / X[q - 5] if q - 5 in X else ya, "last x season": L * X[q - 4] / X[q - 5] if q - 5 in X else L}
    z = [X[q - i] / X[q - i - 1] for i in (4, 8) if q - i in X and q - i - 1 in X]
    b["last x season of 2 years"] = L * mean(z) if z else L
    return a, b


def setup(q):
    D = day[("notice", q)]
    now = ton[q]["first"] if q % 4 == 0 else sub(ton[q]["first"], ton[q - 1]["first"])
    R, T, std = {}, {}, set()
    for r in range(q - 13, q):
        v, s = quarter(rev, "report", r, D); t, s2 = quarter(ton, "notice", r, D)
        if v is None or t is None: continue
        if s:                              # the same stand-in for tonnes
            e = r // 2 * 2; u = [quarter(ton, "notice", x, D)[0] for x in (e, e + 1)]
            t = {k: (u[0][k] + u[1][k]) / 2 for k in K}; std.add(r)
        R[r], T[r] = v, t
    y, f = fee(D)
    W = lambda t: sum(f[k] * t[k] for k in C5)
    return D, now, R, T, W, f, y, std


def ours(q, S):
    D, now, R, T, W, f, y, std = S
    r4, t4 = last_four(rev, "report", q, D), last_four(ton, "notice", q, D)
    g = W(now) / (W(t4) / 4); w = {r: W(t) for r, t in T.items()}
    yt = T.get(q - 4, T[q - 1]); yr = R.get(q - 4, R[q - 1])
    o = {"OURS": r4 / 4 * g, "B1 no fee weights, all tonnes": r4 * now["total"] / t4["total"], "B2 year ago x weighted tonnes": yr * W(now) / W(yt),
         "B3 year ago x all tonnes": yr * now["total"] / yt["total"], "B4 last quarter x weighted tonnes": R[q - 1] * W(now) / w[q - 1],
         "B5 last quarter x all tonnes": R[q - 1] * now["total"] / T[q - 1]["total"]}
    o["B6 half B2, half B4"] = (o["B2 year ago x weighted tonnes"] + o["B4 last quarter x weighted tonnes"]) / 2
    o["B7 coal tonnes only"] = r4 * now["coal"] / t4["coal"]
    o["B8 half of the move in tonnes"] = r4 / 4 * (1 + (g - 1) / 2)
    o["B9 last year's fees, no levelling"] = W(now) + fees[y]["other"] / 4
    pn = port[q]["first"] if q % 4 == 0 else sub(port[q]["first"], port[q - 1]["first"]); p4 = last_four(port, "notice", q, D); py = port[Q(y, 4)]["first"]
    two = lambda p: region[y][0] * p["Qinhuangdao"] / py["Qinhuangdao"] + region[y][1] * (p["Caofeidian"] + p["Huanghua"]) / (py["Caofeidian"] + py["Huanghua"])
    if y in region: o["B10 weights by port, not by cargo"] = r4 * two(pn) / two(p4)
    o["B11 tonnes without Caofeidian"] = r4 * (pn["Qinhuangdao"] + pn["Huanghua"]) / (p4["Qinhuangdao"] + p4["Huanghua"])
    return o


def rivals(q, S):
    D, now, R, T, W, f, y, std = S
    hist = {"none": None, "all tonnes": {r: t["total"] for r, t in T.items()}, "weighted tonnes": {r: W(t) for r, t in T.items()}}
    A, B = bases(R, q); out = {}
    allb = lambda a, b: {**a, **b, **{f"half {i}, half {j}": (a[i] + b[j]) / 2 for i in a for j in b}}
    V = allb(A, B)
    for n, v in V.items(): out[(n, "as it is")] = v
    for h in ("all tonnes", "weighted tonnes"):
        X = hist[h]; a, b = bases(X, q)
        new = {"of the quarter before": X[q - 1], "last year's x growth of the quarter before": X.get(q - 4, X[q - 1]) * X[q - 1] / X.get(q - 5, X[q - 1]), "average of four": mean([X[r] for r in range(q - 4, q)])}
        for m, t in new.items():
            z = {**{n: v * t / a[n] for n, v in A.items()}}, {**{n: v * t / b[n] for n, v in B.items()}}
            for n, v in allb(*z).items(): out[(n, f"{h} {m}")] = v
    P = price(q, list(R)); now_p = P.pop(q); a, b = bases(P, q)
    for m, w in (("power coal price", 1), ("half of the power coal price", .5)):
        z = {n: v * (1 + w * (now_p / a[n] - 1)) for n, v in A.items()}, {n: v * (1 + w * (now_p / b[n] - 1)) for n, v in B.items()}
        for n, v in allb(*z).items(): out[(n, m)] = v
    return out


def verdict(w, n, l8, mo, mr):
    if n < 12: return "too few"
    f = lambda w, l: w / n >= .7 and l >= 5 and mo < mr
    if f(w, l8): return "worth building" if f(w - 1, l8 - 1) else "caution (one flipped win loses the bar)"
    return "caution" if mo <= .9 * mr and w / n >= .5 else "skip"


def build():
    rows = []
    for q in range(Q(2017, 3), Q(2026, 3) + 1):
        S = setup(q); act = rev[q]["first"] if q % 4 == 0 else rev[q]["first"] - rev[q - 1]["first"]
        lead = (day[("report", q)] - day[("notice", q)]).days; y = q // 4
        why = scope.get(q, "")
        if q - 4 in rev and abs(rev[q]["comp"] / rev[q - 4]["first"] - 1) > .05: why += " restated revenue"
        if q - 4 in ton and abs(ton[q]["comp"]["total"] / ton[q - 4]["first"]["total"] - 1) > .05: why += " restated tonnes"
        if lead < 5: why += " lead"
        need = {q - i for i in (1, 2, 3, 4, 5)} & S[7]
        rows.append(dict(q=q, act=act, lead=lead, mid=2020 <= y <= 2023, why=why.strip(), ok=not why, f=ours(q, S), r=rivals(q, S), need=bool(need)))
    return rows


def main():
    rows = build(); C = [r for r in rows if r["ok"] and not r["mid"]]
    print("quarters worked out", len(rows), "| counted", len(C), "| left out outside 2020 to 2023:", sum(not r["ok"] and not r["mid"] for r in rows), "| lead", min(r["lead"] for r in C), "to", max(r["lead"] for r in C), "days",
          "| easy guesses", len(C[0]["r"]) + 1, "| counted quarters that lean on a stand-in", sum(r["need"] for r in C))
    names = list(C[0]["r"]); O = lambda r: r["f"]["OURS"]; hard = []
    miss = lambda R, f, m: mean([abs(f(r) - r["act"]) / (r["act"] if m == 0 else 1) for r in R]) / (1 if m == 0 else mean([r["act"] for r in R]))
    print(f"how much revenue moves: on last quarter {100 * mean([abs(r['r'][('last quarter', 'as it is')] / r['act'] - 1) for r in C]):.1f}%, on a year ago {100 * mean([abs(r['r'][('year ago', 'as it is')] / r['act'] - 1) for r in C]):.1f}%")
    for m in (0, 1):
        rank = sorted(names, key=lambda n: miss(C, lambda r: r["r"][n], m)); a = rank[0]; b = next(n for n in rank if n[0] != a[0])
        duo = ("average of the two hardest", f"{a} + {b}")
        for r in rows: r["r"][duo] = (r["r"][a] + r["r"][b]) / 2
        h = min([a, duo], key=lambda n: miss(C, lambda r: r["r"][n], m)); hard.append(h)
        print(f"\n== measure {m + 1}: {'share of the quarter itself' if m == 0 else 'share of the average quarter'} ==\nhardest without the notice:", h)
        for n in rank[:8]: print(f"   {100 * miss(C, lambda r: r['r'][n], m):5.2f}%  {n[0]} | {n[1]}")
        pl = sorted([n for n in names if n[1] == "as it is"], key=lambda n: miss(C, lambda r: r["r"][n], m))
        print("  hardest without any tonnes or price:", f"{100 * miss(C, lambda r: r['r'][pl[0]], m):.2f}%", pl[0][0])

        def line(t, R, f=O, riv=None):
            riv = riv or (lambda r: r["r"][h])
            if not R: return
            w = [abs(f(r) - r["act"]) < abs(riv(r) - r["act"]) for r in R]; mo, mr = miss(R, f, m), miss(R, riv, m)
            print(f"  {t:<50} {sum(w):>2} of {len(w):<2} last8 {sum(w[-8:])}  {100 * mo:5.2f}% vs {100 * mr:5.2f}%  {verdict(sum(w), len(w), sum(w[-8:]), mo, mr)}")
        line("VERDICT: ours v hardest, counted", C)
        print(" views")
        for t, R in {"last 8": C[-8:], "before 2020": [r for r in C if r["q"] < Q(2020, 1)], "from 2024": [r for r in C if r["q"] > Q(2023, 4)], "2020 to 2023 (not counted)": [r for r in rows if r["mid"]],
                     "all quarters": rows, "without quarters that lean on a stand-in": [r for r in C if not r["need"]], "with the left-out quarters put back": [r for r in rows if not r["mid"]],
                     "without April 2024 to March 2025 (tugs)": [r for r in C if not Q(2024, 2) <= r["q"] <= Q(2025, 1)], "without 2025 (yearly revenue seen)": [r for r in C if r["q"] // 4 != 2025],
                     "January-March and July-September": [r for r in C if r["q"] % 2 == 0], "April-June and October-December": [r for r in C if r["q"] % 2]}.items(): line(t, R)
        for n in (("last quarter", "as it is"), ("year ago", "as it is"), ("average of last 4", "as it is")): line("ours v " + n[0], C, riv=lambda r: r["r"][n])
        lo = []
        for i in range(len(C)):
            R = C[:i] + C[i + 1:]; w = [abs(O(r) - r["act"]) < abs(r["r"][h] - r["act"]) for r in R]; mo, mr = miss(R, O, m), miss(R, lambda r: r["r"][h], m)
            lo.append((verdict(sum(w), len(w), sum(w[-8:]), mo, mr), mo / mr))
        print(" leaving out any one quarter:", {v: sum(x[0] == v for x in lo) for v in sorted({x[0] for x in lo})}, f"our miss / rival's {min(x[1] for x in lo):.2f} to {max(x[1] for x in lo):.2f}")
        print(" grade B: each shorter form v hardest without the notice")
        for n in C[-1]["f"]: line(n, [r for r in C if n in r["f"]], f=lambda r: r["f"][n])
        print(" grade B: ours v each shorter form")
        for n in C[-1]["f"]:
            if n != "OURS": line(n, [r for r in C if n in r["f"]], riv=lambda r: r["f"][n])
        up = lambda f: sum((f(r) > r["r"][("year ago", "as it is")]) == (r["act"] > r["r"][("year ago", "as it is")]) for r in C)
        print(f" up or down on a year ago: ours right {up(O)} of {len(C)}, hardest {up(lambda r: r['r'][h])}")
    with open(H / "data/out_periods.csv", "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g); fn = list(C[-1]["f"]); w.writerow(["quarter", "counted", "why", "lead", "actual", *fn, "hard1", "hard2"])
        for r in rows: w.writerow([f"{r['q'] // 4}Q{r['q'] % 4 + 1}", r["ok"] and not r["mid"], r["why"], r["lead"], round(r["act"]), *[round(r["f"].get(n, 0)) for n in fn], *[round(r["r"][h]) for h in hard]])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main()
