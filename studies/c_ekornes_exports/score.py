"""Scores the frozen rule (frozen_choices.json). Reads, from data/ (not tracked): prints.csv (quarter, stressless, contract, standin, printed, yearago, deferred, hedge_loss, reserve, intake, orders_printed),
series.csv (name, month, value), eurofxref-hist.zip; and dates.csv (tracked: quarter, results). Prints averages and wins only; quarter by quarter goes to data/out_periods.csv. Other data folder: --data DIR."""
import csv, datetime as dt, io, pathlib, sys, zipfile
H = pathlib.Path(__file__).resolve().parent; DD = pathlib.Path(sys.argv[sys.argv.index("--data") + 1]) if "--data" in sys.argv else H / "data"
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
mean = lambda x: sum(x) / len(x)
ix = lambda s: int(s[:4]) * 4 + int(s[5]) - 1                     # '2016Q1' -> number of the quarter
nm = lambda q: f"{q // 4}Q{q % 4 + 1}"
day = dt.date.fromisoformat
num = lambda s: float(s) if s not in ("", None) else None
results = {ix(r["quarter"]): day(r["results"]) for r in rd((DD if "--data" in sys.argv else H) / "dates.csv")}
AMEND = "--as-frozen" not in sys.argv                               # frozen_amendment.json; with --as-frozen the score as first frozen
P, REV = {}, {}                                                    # first prints; restated prints (note = restated)
for r in rd(DD / "prints.csv"):
    r = {k: (v if k in ("quarter", "printed", "orders_printed", "note") else num(v)) for k, v in r.items()}
    if r.get("note"): REV.setdefault(ix(r["quarter"]), []).append((day(r["printed"]), r["stressless"]))
    else: P[ix(r["quarter"])] = r
T = {}
for r in rd(DD / "series.csv"): T.setdefault(r["name"], {})[int(r["month"][:4]) * 12 + int(r["month"][5:]) - 1] = float(r["value"])
with zipfile.ZipFile(DD / "eurofxref-hist.zip") as z:
    u = {}
    for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")):
        if r["Date"] < "2013": continue
        m = int(r["Date"][:4]) * 12 + int(r["Date"][5:7]) - 1
        for c in ("EUR", "USD", "GBP", "JPY", "AUD"): u.setdefault((c, m), []).append(float(r["NOK"]) / (1 if c == "EUR" else float(r[c])))
FX = {k: mean(v) for k, v in u.items()}
BASKET = {"EUR": .5, "USD": .3, "GBP": .1, "JPY": .05, "AUD": .05}
C18, H18 = ix("2018Q1"), ix("2018Q1")


def known(q, D):
    """everything the company had in print on day D, on the footing of quarter q: plain, corrected for deferred goods, corrected for currency losses, both; order reserve and order intake"""
    S, real = {}, set()
    for g, r in P.items():
        if g < q and day(r["printed"]) <= D:
            new = [v for d, v in sorted(REV.get(g, [])) if d <= D] if AMEND else []
            S[g] = (new[-1] if new else r["stressless"]) + ((r["contract"] or 0) if q >= C18 > g else 0)
            if not r["standin"]: real.add(g)
    L = max(real); df = lambda g: (P[g]["deferred"] or 0) if g in S else 0; hl = lambda g: (P[g]["hedge_loss"] or 0) if g in S else 0
    now = hl(L) if q <= H18 else 0
    cd = lambda g: df(g) - df(g - 1) if not AMEND or P[g]["deferred"] is not None else 0
    ch = lambda g: hl(g) - now if not AMEND or P[g]["hedge_loss"] is not None or g > H18 else 0
    V = {"as it is": S, "corrected for deferred goods": {g: v + cd(g) for g, v in S.items()}, "corrected for currency losses": {g: v + ch(g) for g, v in S.items()}}
    V["corrected for both"] = {g: V["corrected for deferred goods"][g] + ch(g) for g in S}
    R = {g: (r["reserve"], r["intake"]) for g, r in P.items() if g < q and r["reserve"] and r["orders_printed"] and day(r["orders_printed"]) <= D}
    return V, real, L, R


newest = lambda R: max(g for g in R if g - 4 in R)                 # newest order figures in print that have their year-ago figures


def bases(X, q, L, real):
    a = {"last quarter": X[L]}; old = sorted(X)
    for n in (2, 3, 4, 6, 8): a[f"average of last {n}"] = mean([X[g] for g in old[-n:]])
    ok = lambda rs: [g for g in rs if g in X and g in real] or [q - 4]
    gr = [X[g] / X[g - 4] for g in range(L, L - 9, -1) if g in X and g - 4 in X and g in real and g - 4 in real][:4] or [1]
    Y = X[q - 4]; z = [X[q - i] / X[L - i + 4] for i in (4, 8) if q - i in X and L - i + 4 in X]
    b = {"year ago": Y, "same quarter of 2 years": mean([X[g] for g in ok([q - 4, q - 8])]), "same quarter of 3 years": mean([X[g] for g in ok([q - 4, q - 8, q - 12])]),
         "year ago x latest growth": Y * gr[0], "year ago x growth of last 4": Y * mean(gr), "last x season of 2 years": X[L] * (mean(z) if z else Y / X[L])}
    return a, b


def s(name, g, off): return sum(T[name][g * 3 + i] for i in off)
def fx(c, g, off): return mean([FX[(c, g * 3 + i)] for i in off])
def basket(g, off):
    o = 1
    for c, w in BASKET.items(): o *= fx(c, g, off) ** w
    return o
def seats(g, off=(0, 1, 2), names=("SEATS_WOOD", "SEATS_METAL")): return sum(s(n, g, off) for n in names)


def rivals(q, D, off, K):
    V, real, L, R = K; X = V["as it is"]; O = {}; early = [i for i in off if i < max(off)]
    def put(mover, a, b, mix):
        for n, v in {**a, **b}.items(): O[(n, mover)] = v
        if mix:
            for i in a:
                for j in b: O[(f"half {i}, half {j}", mover)] = (a[i] + b[j]) / 2
    for n, x in V.items(): put(n, *bases(x, q, L, real), True)
    k = q - 1 - newest(R); lag = lambda f: {g: f(R[g - 1 - k]) for g in [*X, q] if g - 1 - k in R}
    M = {"order book": (lag(lambda r: r[0]), True, True), "order intake": (lag(lambda r: r[1]), False, True), "order book + intake": (lag(lambda r: r[0] + r[1]), False, True)}
    al = [*X, q]; ser = lambda f: {g: f(g) for g in al}
    for c in ("EUR", "USD"): M[c] = (ser(lambda g: fx(c, g, off)), False, False)
    M["currency basket"] = (ser(lambda g: basket(g, off)), True, True)
    for n, k2 in (("furniture industry turnover", "TURN_FURN"), ("furniture industry export turnover", "TURN_FURN_X"), ("furniture industry production", "PROD_FURN"), ("manufacturing turnover", "TURN_MANUF")):
        M[n] = (ser(lambda g: s(k2, g, early)), False, False)
    M["other furniture exports"] = (ser(lambda g: s("FURN_X", g, off) - seats(g, off)), False, False)
    M["mainland exports"] = (ser(lambda g: s("MAINLAND_X", g, off)), False, False)
    M["seat exports of the quarter before"] = (ser(lambda g: seats(g - 1)), False, False)
    for n, (m, mix, half) in M.items():
        x = {g: v for g, v in X.items() if g in m}; r2 = real & set(x)
        if L not in x or q - 4 not in x: raise SystemExit(f"{nm(q)}: {n} has no value for the year-ago or the last quarter")
        A, B = bases(x, q, L, r2), bases({g: v for g, v in m.items() if g != q}, q, L, r2)
        full = [{b: w[b] * m[q] / y[b] for b in w} for w, y in zip(A, B)]; put(n, *full, mix)
        if half: put("half " + n, *[{b: (w[b] + f[b]) / 2 for b in w} for w, f in zip(A, full)], mix)
    return O


def ours(q, D, off, K):
    V, real, L, R = K; X = V["as it is"]; Y = q - 4; G = lambda f: f(q) / f(Y); e = lambda g: seats(g, off); back = tuple(i - 1 for i in off); S = X[Y]; main = S * G(e)
    last4 = sorted(g for g in X if g <= L)[-4:]; k = q - 1 - newest(R)
    return {"OURS": main, "B1 window one month earlier": S * G(lambda g: seats(g, back)), "B2 window half a month earlier": S * G(lambda g: seats(g, off) + seats(g, back)), "B3 half of the growth": S * (1 + G(e)) / 2,
            "B4 first two months only": S * G(lambda g: seats(g, (0, 1))), "B5 last quarter x exports": X[L] * e(q) / e(L), "B6 half OURS, half B5": (main + X[L] * e(q) / e(L)) / 2,
            "B7 level: last 4 quarters' ratio": mean([X[g] for g in last4]) / mean([e(g) for g in last4]) * e(q), "B8 number of seats, no money": S * G(lambda g: s("SEATS_NUMBER", g, off)), "B9 wooden frames only": S * G(lambda g: seats(g, off, ("SEATS_WOOD",))),
            "B10 half OURS, half the half-order-book rule": (main + S * (1 + R[q - 1 - k][0] / R[Y - 1 - k][0]) / 2) / 2, "B11 year ago corrected for deferred goods": V["corrected for deferred goods"][Y] * G(e),
            "B12 two years' same quarter": (X[Y] + X[Y - 4]) / (e(Y) + e(Y - 4)) * e(q) if Y - 4 in X and Y - 4 in real else main}


def verdict(w, n, l8, mo, mr):
    if n < 12: return "too few"
    f = lambda w, l: w / n >= .7 and l >= 5 and mo < mr
    if f(w, l8): return "WORTH BUILDING" if f(w - 1, l8 - 1) else "caution (one flipped win loses the bar)"
    return "caution" if mo <= .9 * mr and w / n >= .5 else "skip"


def build():
    rows = []
    for q in range(ix("2016Q1"), ix("2026Q3") + 1):
        if q not in P or q not in results: continue
        end = dt.date(q // 4 + (q % 4 == 3), q % 4 * 3 + 4 if q % 4 < 3 else 1, 16); D, off = end, (0, 1, 2); why = []
        if (results[q] - D).days < 5: D, off = dt.date(q // 4, q % 4 * 3 + 3, 16), (0, 1); why.append("two months only")
        r, y = P[q], P.get(q - 4)
        if not y or y["standin"] or day(y["printed"]) > D: why.append("no year-ago quarter")
        if r["standin"]: why.append("no print")
        if any("no " in w for w in why): continue
        if q in (ix("2026Q1"), ix("2026Q2")): why.append("no report of its own")
        K = known(q, D); act = r["stressless"]
        if r["yearago"] and abs(r["yearago"] / K[0]["as it is"][q - 4] - 1) > .05: why.append("year-ago figure restated by more than 5%")
        rows.append(dict(q=q, act=act, lead=(results[q] - D).days, mid=2020 <= q // 4 <= 2023, why="; ".join(why), ok=not why, f=ours(q, D, off, K), r=rivals(q, D, off, K)))
    return rows


def main():
    rows = build(); C = [r for r in rows if r["ok"] and not r["mid"]]; names = list(C[0]["r"]); O = lambda r: r["f"]["OURS"]
    print("quarters worked out", len(rows), "| counted", len(C), "| shown apart outside 2020 to 2023", sum(not r["ok"] and not r["mid"] for r in rows), "| restated", sum("restated" in r["why"] for r in rows), "| lead in days, counted", sorted(r["lead"] for r in C), "| easy guesses", len(names) + 1)
    miss = lambda R, f, m: mean([abs(f(r) - r["act"]) / (r["act"] if m == 0 else 1) for r in R]) / (1 if m == 0 else mean([r["act"] for r in R]))
    hard = []
    for m in (0, 1):
        print(f"\n== measure {m + 1}: {'share of the quarter itself' if m == 0 else 'share of the average quarter'} ==")
        def hardest(pool, tag):
            rank = sorted(pool, key=lambda n: miss(C, lambda r: r["r"][n], m)); a = rank[0]; b = next(n for n in rank if n[0] != a[0]); duo = ("average of the two hardest" + tag, f"{a} + {b}")
            for r in rows: r["r"][duo] = (r["r"][a] + r["r"][b]) / 2
            return min([a, duo], key=lambda n: miss(C, lambda r: r["r"][n], m)), rank
        h, rank = hardest(names, ""); h2, rank2 = hardest([n for n in names if n[1] != "half order book"], ", no half order book"); hard += [h, h2]
        print("hardest without the signal:", h)
        for n in rank[:8]: print(f"   {100 * miss(C, lambda r: r['r'][n], m):5.2f}%  {n[0]} | {n[1]}")
        for lab, ok in (("nothing but past figures", lambda n: n[1] == "as it is"), ("with any order figure", lambda n: "order" in n[1]), ("with a currency", lambda n: n[1].split()[-1] in ("EUR", "USD", "basket")), ("with a coarser public total", lambda n: "furniture" in n[1] or "manufact" in n[1] or "mainland" in n[1])):
            x = min((n for n in names if ok(n)), key=lambda n: miss(C, lambda r: r["r"][n], m)); print(f"  hardest {lab}: {100 * miss(C, lambda r: r['r'][x], m):.2f}%  {x[0]} | {x[1]}")

        def line(tx, Q, f=O, riv=None, h=h):
            riv = riv or (lambda r: r["r"][h])
            if len(Q) < 3: return
            w = [abs(f(r) - r["act"]) < abs(riv(r) - r["act"]) for r in Q]; mo, mr = miss(Q, f, m), miss(Q, riv, m)
            print(f"  {tx:<58} {sum(w):>2} of {len(w):<2} last8 {sum(w[-8:])}  {100 * mo:5.2f}% vs {100 * mr:5.2f}%  {verdict(sum(w), len(w), sum(w[-8:]), mo, mr)}")
        line("VERDICT: ours v hardest, counted", C); line("the same without the half-order-book guess (view)", C, h=h2); print("   hardest then:", h2); print(" views")
        for tx, Q in {"before 2020": [r for r in C if r["q"] < ix("2020Q1")], "from 2024": [r for r in C if r["q"] >= ix("2024Q1")], "2020 to 2023 (not counted)": [r for r in rows if r["mid"]],
                      "counted + the 5 shown apart": [r for r in rows if not r["mid"]],
                      "every quarter worked out": rows}.items(): line(tx, Q)
        for n in (("last quarter", "as it is"), ("year ago", "as it is"), ("year ago", "order book"), ("year ago", "half order book"), ("year ago", "furniture industry turnover"), ("average of last 4", "as it is"), ("half last quarter, half year ago", "as it is")): line("ours v " + " | ".join(n), C, riv=lambda r: r["r"][n])
        lo = []
        for i in range(len(C)):
            Q = C[:i] + C[i + 1:]; lo.append((sum(abs(O(r) - r["act"]) < abs(r["r"][h] - r["act"]) for r in Q), miss(Q, O, m) / miss(Q, lambda r: r["r"][h], m)))
        print(f" leaving out any one quarter: wins {min(x[0] for x in lo)} to {max(x[0] for x in lo)} of {len(C) - 1}, our miss / rival's {min(x[1] for x in lo):.2f} to {max(x[1] for x in lo):.2f}")
        print(" grade B: each shorter form v hardest without the signal")
        for n in C[-1]["f"]: line(n, C, f=lambda r: r["f"][n])
        print(" grade B: ours v each shorter form")
        for n in C[-1]["f"]:
            if n != "OURS": line(n, C, riv=lambda r: r["f"][n])
        ya = ("year ago", "as it is"); up = lambda f: sum((f(r) > r["r"][ya]) == (r["act"] > r["r"][ya]) for r in C); print(f" up or down on a year ago: ours right {up(O)} of {len(C)}, hardest {up(lambda r: r['r'][h])}")
        print(f" ours too low in {sum(O(r) < r['act'] for r in C)} of {len(C)}; within 5% in {sum(abs(O(r) / r['act'] - 1) <= .05 for r in C)}, within 10% in {sum(abs(O(r) / r['act'] - 1) <= .1 for r in C)}")
    with open(DD / "out_periods.csv", "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g); fn = list(C[-1]["f"]); w.writerow(["quarter", "counted", "why", "lead", "actual", *fn, *["hard: " + " | ".join(x) for x in hard]])
        for r in rows: w.writerow([nm(r["q"]), r["ok"] and not r["mid"], r["why"], r["lead"], round(r["act"], 1), *[round(r["f"][n], 1) for n in fn], *[round(r["r"][x], 1) for x in hard]])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main()
