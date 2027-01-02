"""Scores the frozen rule. Inputs: revenue.csv, degree_days.csv, prices.csv. Usage: score.py"""
import csv, itertools, statistics as st
rd = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
Y = {r["q"]: float(r["eur_m"]) for r in rd("revenue.csv")}
VIEW = {r["q"]: r["view"] for r in rd("revenue.csv")}
D = {(r["set"], r["q"]): (float(r["full"]), float(r["cut10"])) for r in rd("degree_days.csv")}   # degree days, whole quarter / without last 10 days
PP = {r["q"]: float(r["pellet_eur_t"]) for r in rd("prices.csv") if r["pellet_eur_t"]}
GP = {r["q"]: float(r["gas_eu"]) for r in rd("prices.csv") if r["gas_eu"]}
def sh(q, n): i = int(q[:4]) * 4 + int(q[5]) - 1 + n; return f"{i // 4}Q{i % 4 + 1}"
def dd(q, k=0, s="all"): return D[s, q][k]
def norm(q, s="all"): return st.mean(dd(sh(q, -4 * i), 0, s) for i in range(1, 6))
def wf(now, base, q, slope=.8, s="all"):
    """weather factor: degree days now against base"""
    fl = sum(norm(sh(q, -j), s) for j in range(4)) / 4
    return 1 + slope * (now - base) / max(base, fl)
def W(q, k=0, slope=.8, s="all"):
    """k = 0: whole quarter; k = 1: days up to 10 days before the end, the rest counted as no change"""
    fl = sum(norm(sh(q, -j), s) for j in range(4)) / 4
    return 1 + slope * (dd(q, k, s) - dd(sh(q, -4), k, s)) / max(dd(sh(q, -4), 0, s), fl)
def growth(q, n):
    p = [(Y[sh(q, -i)], Y[sh(q, -i - 4)]) for i in range(1, n + 1) if sh(q, -i) in Y and sh(q, -i - 4) in Y]
    return sum(a for a, b in p) / sum(b for a, b in p) if p else 1      # no pair known (only 2016Q3, wide view): no growth
STEPS = ("plain", "pellet", "pellet half", "gas 0.25", "normal weather")
def price(step, q, i):
    """change of a public price between the base quarter i back and the newest known one"""
    if step == "pellet": return PP[sh(q, -1)] / PP[sh(q, -1 - i)]
    if step == "pellet half": return (PP[sh(q, -1)] / PP[sh(q, -1 - i)]) ** .5
    if step == "gas 0.25": return (GP[q] / GP[sh(q, -i)]) ** .25
    return 1
def bases(q, step):
    def a(i):
        b = sh(q, -i)
        if b not in Y: return None
        f = wf(norm(q), dd(b), q) if step == "normal weather" and i % 4 == 0 else price(step, q, i)
        return Y[b] * f
    def av(ix): v = [a(i) for i in ix]; v = [x for x in v if x is not None]; return sum(v) / len(v)
    g1, g2, g4 = growth(q, 1), growth(q, 2), growth(q, 4); r = {}
    if step != "normal weather":
        r["last quarter"] = a(1)
        for n in (2, 3, 4, 6, 8): r[f"average of last {n}"] = av(range(1, n + 1))
    r["year ago"] = a(4); r["same quarter, 2 years"] = av((4, 8)); r["same quarter, 3 years"] = av((4, 8, 12))
    r["year ago x latest growth"] = a(4) * g1; r["year ago x half latest growth"] = a(4) * (1 + (g1 - 1) / 2)
    r["year ago x two-quarter growth"] = a(4) * g2; r["year ago x four-quarter growth"] = a(4) * g4
    return r
def rivals(q):
    o = {}
    for s in STEPS:
        b = bases(q, s)
        for k, v in b.items(): o[s, k] = v
        for (k, v), (m, w) in itertools.combinations(b.items(), 2): o[s, f"half {k} + half {m}"] = (v + w) / 2
    return o
def ours(q, k=0):
    y = Y[sh(q, -4)]; m = y * W(q, k); g1 = growth(q, 1); p = sh(q, -1)
    return {"MAIN": m, "S1 main x half latest growth": m * (1 + (g1 - 1) / 2), "S2 main x four-quarter growth": m * growth(q, 4),
            "S3 main x weather-cleaned growth": m * g1 / W(p),
            "B slope 1": y * W(q, k, slope=1), "B slope 0.4": y * W(q, k, slope=.4), "B no floor": y * (1 + .8 * (dd(q, k) - dd(sh(q, -4), k)) / dd(sh(q, -4), 0)),
            "B three stations near Mende": y * W(q, k, s="near"), "B against normal": y * wf(dd(q) if k == 0 else dd(q, 1) + dd(sh(q, -4)) - dd(sh(q, -4), 1), norm(q), q)}
def miss(F, Q, m): return 100 * (st.mean(abs(F[q] / Y[q] - 1) for q in Q) if m == "own" else sum(abs(F[q] - Y[q]) for q in Q) / sum(Y[q] for q in Q))
def wins(F, R, Q): return sum(abs(F[q] - Y[q]) < abs(R[q] - Y[q]) - 1e-9 for q in Q)
ORDER = ["skip", "build with caution", "worth building"]
def word(F, R, Q, m):
    n, w, l8 = len(Q), wins(F, R, Q), wins(F, R, Q[-8:]); a, b = miss(F, Q, m), miss(R, Q, m)
    if n < 12: return "too few quarters"
    if w >= .7 * n and l8 >= 5 and a < b: return "worth building" if (w - 1) >= .7 * n and l8 - 1 >= 5 else "build with caution"
    return "build with caution" if a <= .9 * b and w >= n / 2 else "skip"
def table(name, Q, k, full=True):
    RV = {q: rivals(q) for q in Q}; OU = {q: ours(q, k) for q in Q}
    R = {r: {q: RV[q][r] for q in Q} for r in RV[Q[0]]}; O = {o: {q: OU[q][o] for q in Q} for o in OU[Q[0]]}
    print(f"\n== {name}: {len(Q)} quarters ({Q[0]} to {Q[-1]}), cut-off {'A, whole quarter' if k == 0 else 'B, 10 days before the end'}; {len(R)} rivals")
    words = []
    for m in ("own", "pool"):
        rank = sorted(R, key=lambda r: miss(R[r], Q, m)); h = rank[0]
        one = [r for r in rank if r[0] == "plain" and not r[1].startswith("half ")]
        two = {q: (R[one[0]][q] + R[one[1]][q]) / 2 for q in Q}
        cands = [("hardest of all", h, R[h]), ("hardest plain single", one[0], R[one[0]]), ("average of two hardest plain", (one[0][1], one[1][1]), two), ("year ago", "", R["plain", "year ago"])]
        hard = min(cands, key=lambda c: miss(c[2], Q, m))
        f = O["MAIN"]; w = word(f, hard[2], Q, m); words.append(w)
        print(f" measure {m}: MAIN {miss(f, Q, m):.1f}%  -> against {hard[0]}: {w}")
        for lab, nm, r in cands: print(f"    {lab:30s} {str(nm):75s} {miss(r, Q, m):5.1f}%  main wins {wins(f, r, Q)}/{len(Q)}, last 8: {wins(f, r, Q[-8:])}")
        if full:
            for o in O:
                if o != "MAIN": print(f"      {o:36s} {miss(O[o], Q, m):5.1f}%  wins against hardest {wins(O[o], hard[2], Q)}/{len(Q)}, last 8 {wins(O[o], hard[2], Q[-8:])}, against year ago {wins(O[o], R['plain', 'year ago'], Q)}")
            for s in STEPS:
                b = min((r for r in rank if r[0] == s), key=lambda r: miss(R[r], Q, m)); print(f"      best rival, step {s:15s} {b[1]:60s} {miss(R[b], Q, m):5.1f}%")
    return words
if __name__ == "__main__":
    strict = sorted(q for q in Y if VIEW[q] == "strict"); wide = sorted(q for q in Y if VIEW[q] in ("strict", "wide")); apart = sorted(q for q in Y if VIEW[q] == "apart")
    assert len(strict) == 12 and len(wide) == 20, (len(strict), len(wide))
    V = {}
    for k in (0, 1):
        V[k] = table("STRICT", strict, k) + table("WIDE", wide, k)
    for k in (0, 1): print(f"\nVERDICT cut-off {'AB'[k]}: {min(V[k], key=ORDER.index)}   (strict own, strict pool, wide own, wide pool: {V[k]})")
    win = lambda Q: [q for q in Q if q[5] in "14"]
    for nm, Q in (("winter, strict", win(strict)), ("winter, wide", win(wide)), ("to 2019, wide", [q for q in wide if q < "2020"]), ("from 2024, wide", [q for q in wide if q > "2023Q4"]), ("2020 to 2023 apart", apart)): table(nm, Q, 0, full=False)
    print("\nBy quarter: revenue, degree days now / a year ago / normal, weather factor A, B, main forecast A, year ago")
    for q in sorted(wide + apart): print(f"  {q} {VIEW[q]:6s} {Y[q]:6.2f}  {dd(q):6.0f} {dd(sh(q, -4)):6.0f} {norm(q):6.0f}  {W(q):.3f} {W(q, 1):.3f}  {ours(q)['MAIN']:6.2f} {Y[sh(q, -4)]:6.2f}")
