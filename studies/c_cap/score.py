"""Scorer for c_cap. Rules: frozen_choices.json.  python -I -X utf8 score.py > out_first.txt
data/revenue.csv: quarter,ytd,made(YYYY-MM-DD),kind(first|yearago),seen   (million US dollars, year to date)
data/customs.csv: month(YYYY-MM),usd     data/tonnes.csv: quarter,kt     data/plan.csv: year,kt,printed
data/notice.csv: quarter,kt,printed     data/prices.csv: month,price"""
import calendar, csv, datetime as dt, pathlib
H = pathlib.Path(__file__).resolve().parent / "data"
D = dt.date.fromisoformat
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
rows = lambda f: list(csv.DictReader(open(H / f, encoding="utf8"))) if (H / f).exists() else []
qend = lambda q: dt.date(q // 4, q % 4 * 3 + 3, calendar.monthrange(q // 4, q % 4 * 3 + 3)[1])
months = lambda q: [f"{q // 4}-{q % 4 * 3 + k:02d}" for k in (1, 2, 3)]
LAG, LEAD = 14, 5

ytd, made, kind, seen = {}, {}, {}, set()
for r in rows("revenue.csv"):
    q = qi(r["quarter"]); ytd[q] = float(r["ytd"]); kind[q] = r["kind"]
    if r["made"]: made[q] = D(r["made"])
    if r["seen"]: seen.add(q)
R = {q: v if q % 4 == 0 else v - ytd[q - 1] for q, v in ytd.items() if q % 4 == 0 or q - 1 in ytd}
M = {r["month"]: float(r["usd"]) / 1e6 for r in rows("customs.csv")}
P = {r["month"]: float(r["price"]) for r in rows("prices.csv")}
C = {q: sum(M[m] for m in months(q)) for q in range(2013 * 4, 2027 * 4) if all(m in M for m in months(q))}
Pav = {q: sum(P[m] for m in months(q)) / 3 for q in range(2012 * 4, 2027 * 4) if all(m in P for m in months(q))}
Pend = {q: P[months(q)[2]] for q in Pav}
step = {q: 1 + 0.5 * (Pend[q] - Pend[q - 1]) / Pav[q] for q in Pav if q - 1 in Pend}
ONE = {q: 1.0 for q in Pav}
PX = {"": ONE, " + price": Pav, " + price and settlement": {q: Pav[q] * step[q] for q in step}}
T = {qi(r["quarter"]): float(r["kt"]) for r in rows("tonnes.csv")}
plans = [(int(r["year"]), float(r["kt"]), D(r["printed"])) for r in rows("plan.csv")]
notice = {qi(r["quarter"]): (float(r["kt"]), D(r["printed"])) for r in rows("notice.csv")}

def ours(q):
    c2 = 1.5 * sum(M[m] for m in months(q)[:2]) if all(m in M for m in months(q)[:2]) else None
    L = [q - i for i in (1, 2, 3, 4)]
    if any(x not in R or x not in C for x in L) or q not in C: return None
    k = sum(R[x] for x in L) / sum(C[x] * step[x] for x in L)
    o = {"main": C[q] * step[q] * k, "T": c2 * step[q] * k, "A": R[q - 4] * C[q] / C[q - 4], "B": R[q - 1] * C[q] / C[q - 1],
         "C": C[q] * sum(R[x] for x in L) / sum(C[x] for x in L), "customs alone": C[q]}
    o["half A, half B"] = (o["A"] + o["B"]) / 2
    return o

def rivals(q):
    s = {}
    on = made.get(q, qend(q)) - dt.timedelta(LEAD)                                  # what was in print on the forecast day
    for nm, p in PX.items():
        def av(ks): return sum(R[k] for k in ks) / sum(p[k] for k in ks) * p[q] if all(k in R for k in ks) else None
        a = {m: av([q - i for i in range(1, m + 1)]) for m in (1, 3, 4, 6)}
        ya = av([q - 4])
        s["last quarter" + nm] = a[1]; s["year ago" + nm] = ya
        s["half last, half year ago" + nm] = (a[1] + ya) / 2 if None not in (a[1], ya) else None
        z = {k: R[k] / p[k] for k in (q - 1, q - 4, q - 5) if k in R}
        s["year ago x latest growth" + nm] = z[q - 4] * z[q - 1] / z[q - 5] * p[q] if len(z) == 3 else None
        s["last quarter x season" + nm] = s["year ago x latest growth" + nm]        # same arithmetic; kept so that no name is missing
        for m in (3, 4, 6): s[f"average of last {m}" + nm] = a[m]
        s["half year ago, half last 4" + nm] = (ya + a[4]) / 2 if None not in (ya, a[4]) else None
        y, k = divmod(q, 4)
        pl = sorted((d, kt) for yy, kt, d in plans if yy == y and d <= on)
        for sp in ("even", "last year's split"):
            for bn, ks in (("last quarter", [q - 1]), ("last 4", [q - i for i in range(1, 5)])):
                v = None
                if all(x in T and x in R for x in ks):
                    per = sum(R[x] for x in ks) / sum(T[x] * p[x] for x in ks) * p[q]
                    if pl and all(y * 4 + i in T for i in range(k)):
                        left = pl[-1][1] - sum(T[y * 4 + i] for i in range(k))
                        ly = [T.get(x) for x in range((y - 1) * 4 + k, y * 4)]
                        sh = 1 / (4 - k) if sp == "even" else (ly[0] / sum(ly) if None not in ly else None)
                        if sh and left > 0: v = left * sh * per
                    if q in notice and notice[q][1] <= on: v = notice[q][0] * per
                s[f"plan or notice ({sp}, revenue per tonne of {bn})" + nm] = v or a[4]
    return s

ok, out, table = [], [], {}
for q in range(2015 * 4, 2026 * 4 + 3):
    o = ours(q) if q in R else None
    if o is None: out.append((qs(q), "input missing")); continue
    table[q] = (o, rivals(q))
    if 2020 <= q // 4 <= 2023: continue
    lead = (made[q] - qend(q)).days - LAG if q in made else None
    if kind[q] != "first" or lead is None or lead < LEAD: out.append((qs(q), f"first print or lead fails (lead {lead})")); continue
    ok.append(q)
miss = lambda q, f: abs(f / R[q] - 1)
names = [n for n in table[ok[0]][1]]
full = lambda ks: [n for n in names if all(table[q][1].get(n) is not None for q in ks)]
avg = lambda v: sum(v) / len(v)

def grade(n, w, a, b, l8):
    if n < 12: return "too few"
    if w / n >= .7 and l8 >= 5 and a < b: return "worth building"
    return "build with caution" if a <= .9 * b and w / n >= .5 else "skip"

def show(title, ks, key="main", riv=None, forms=False):
    if len(ks) < 3: print(f"{title}: only {len(ks)}"); return None
    val = (lambda q, n: table[q][0][n]) if forms else (lambda q, n: table[q][1][n])
    cand = ["customs alone", "A", "B", "C", "half A, half B"] if forms else full(ks)
    h = riv or min(cand, key=lambda n: avg([miss(q, val(q, n)) for q in ks]))
    a, b = [miss(q, table[q][0][key]) for q in ks], [miss(q, val(q, h)) for q in ks]
    w = [x < y for x, y in zip(a, b)]
    print(f"{title}: {len(ks)} quarters, won {sum(w)} ({sum(w)/len(ks):.0%}), miss {avg(a):.1%} against {avg(b):.1%} [{h}], last 8 won {sum(w[-8:])} -> {grade(len(ks), sum(w), avg(a), avg(b), sum(w[-8:]))}")
    return h, w, a, b

if __name__ == "__main__":
    print("Counted:", len(ok), " ".join(map(qs, ok))); print("Left out:", out)
    print("Lead in days (results file made, less assumed customs day):", {qs(q): (made[q] - qend(q)).days - LAG for q in ok})
    print("\nGRADE A, main formula against the hardest rival without customs data")
    h, w, a, b = show("ALL COUNTED", ok)
    if grade(len(ok), sum(w), avg(a), avg(b), sum(w[-8:])) == "worth building":
        i = max(i for i, x in enumerate(w) if x); w2 = w[:]; w2[i] = False
        print("  one win flipped:", grade(len(ok), sum(w2), avg(a), avg(b), sum(w2[-8:])))
    show("last 8, own hardest", ok[-8:]); show("last 8, same rival", ok[-8:], riv=h)
    for t, ks in (("2015-2019", [q for q in ok if q // 4 < 2020]), ("2024-2026", [q for q in ok if q // 4 > 2023]),
                  ("monthly publication announced (2016Q3 on)", [q for q in ok if q >= 2016 * 4 + 2]), ("page known to exist (2018Q4 on)", [q for q in ok if q >= 2018 * 4 + 3]), ("without quarters seen", [q for q in ok if q not in seen])):
        show(t + ", own hardest", ks); show(t + ", same rival", ks, riv=h)
    show("TIMING CHECK, two months only", ok, key="T"); show("  the same, 2015-2019", [q for q in ok if q // 4 < 2020], key="T")
    print("\nSide versions and shorter forms against the hardest rival")
    for k in ("A", "B", "C", "customs alone", "half A, half B"): show(k, ok, key=k)
    print("\nGRADE B, main formula against its own shorter forms"); show("all counted", ok, forms=True); show("last 8", ok[-8:], forms=True)
    print("\nEach quarter removed (hardest chosen again)")
    res = []
    for x in ok:
        ks = [q for q in ok if q != x]; hh = min(full(ks), key=lambda n: avg([miss(q, table[q][1][n]) for q in ks]))
        aa, bb = [miss(q, table[q][0]["main"]) for q in ks], [miss(q, table[q][1][hh]) for q in ks]; ww = [i < j for i, j in zip(aa, bb)]
        res.append((qs(x), sum(ww), round(avg(aa), 4), round(avg(bb), 4), grade(len(ks), sum(ww), avg(aa), avg(bb), sum(ww[-8:]))))
    for r in res: print("  without", *r)
    big = sorted((q for q in ok if q - 1 in R), key=lambda q: -abs(R[q] / R[q - 1] - 1))[:len(ok) // 3]
    print(); show("Biggest third of moves from the last quarter", sorted(big), riv=h)
    show("2020-2023, information only", [q for q in table if 2020 <= q // 4 <= 2023])
    print("\nAll rivals, average miss on the counted quarters")
    for n in sorted(full(ok), key=lambda n: avg([miss(q, table[q][1][n]) for q in ok])): print(f"  {avg([miss(q, table[q][1][n]) for q in ok]):6.1%}  {n}")
    print("  not available for every counted quarter:", [n for n in names if n not in full(ok)])
    print("\nPer quarter (miss of ours, miss of the hardest, won)")
    for q, x, y, z in zip(ok, a, b, w): print(f"  {qs(q)}  {x:6.1%} {y:6.1%}  {'won' if z else 'lost'}")
