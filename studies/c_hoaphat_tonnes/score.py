"""Scores the frozen rule. Reads data/revenue.csv (q,rev,first_print), data/tonnes.csv (q,notice,t,t_prev,yoy), data/target.csv
(year,target,printed), data/prices_q.csv (q,steel,steel_early,iron,iron_early). Prints averages and wins only."""
import csv, datetime as dt, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
COUNT = "2017Q2 2017Q3 2017Q4 2018Q1 2018Q2 2018Q3 2019Q2 2019Q3 2019Q4 2025Q2 2025Q3 2025Q4 2026Q2 2026Q3".split()
rd = lambda n: list(csv.DictReader(open(H / "data" / n, encoding="utf-8")))
day = lambda s: dt.date.fromisoformat(s)
REV = {r["q"]: (float(r["rev"]), day(r["first_print"])) for r in rd("revenue.csv")}
TON = {r["q"]: r for r in rd("tonnes.csv")}
TAR = [(int(r["year"]), float(r["target"]), day(r["printed"])) for r in rd("target.csv")]
PRI = {r["q"]: {k: float(v) for k, v in r.items() if k != "q" and v} for r in rd("prices_q.csv")}


def back(q, n):
    i = int(q[:4]) * 4 + int(q[5]) - 1 - n
    return f"{i // 4}Q{i % 4 + 1}"


def simple(q, D):
    """All forecasts without tonnes: name -> value."""
    v = lambda x: REV[x][0] if x in REV and REV[x][1] <= D else None
    L = back(q, 1); last = v(L)
    B = {"last quarter": (last, [L])}
    av = lambda qs: (lambda g: (sum(v(x) for x in g) / len(g), g) if len(g) >= 2 else (last, [L]))([x for x in qs if v(x) is not None])
    y4, y5 = back(q, 4), back(q, 5)
    B["year ago"] = (v(y4), [y4]) if v(y4) else (last, [L])
    B["year ago x latest growth"] = (v(y4) * last / v(y5), [L]) if v(y4) and v(y5) else (last, [L])
    B["last quarter x last year's step"] = (last * v(y4) / v(y5), [L]) if v(y4) and v(y5) else (last, [L])
    A = {f"average {k}": av([back(q, i) for i in range(1, k + 1)]) for k in (2, 3, 4, 6, 8)}
    B |= A
    B["same quarter, 2 years"] = av([y4, back(q, 8)]) if v(back(q, 8)) else B["year ago"]
    B["same quarter, 3 years"] = av([y4, back(q, 8), back(q, 12)]) if v(back(q, 8)) else B["year ago"]
    y, n = int(q[:4]), int(q[5])
    t = [x for x in TAR if x[0] == y and x[2] <= D]
    done = [v(f"{y}Q{i}") for i in range(1, n)]; prev = [v(f"{y - 1}Q{i}") for i in range(1, 5)]
    G = {}
    if t and None not in done:
        G["guidance A"] = ((t[-1][1] - sum(done)) / (5 - n), None)
    else:
        G["guidance A"] = (last, [L])
    G["guidance B"] = (t[-1][1] * prev[n - 1] / sum(prev), None) if t and None not in prev else (last, [L])
    steps = {"": None, " x steel": ("steel", 1), " x half steel": ("steel", .5), " x iron ore": ("iron", 1), " x half iron ore": ("iron", .5)}
    out = {}

    def moved(b, st):
        val, base = b
        if st is None or base is None:
            return val
        k, w = st
        p = [PRI[x][k] for x in base if x in PRI and k in PRI[x]]; now = PRI.get(q, {}).get(k + "_early")
        return val if not p or not now else val * (1 + w * (now / (sum(p) / len(p)) - 1))
    for s, st in steps.items():
        m = {k: moved(b, st) for k, b in (B | G).items()}
        o = dict(m)
        for a in ["last quarter"] + list(A):
            o[f"half year ago, half {a}"] = (m["year ago"] + m[a]) / 2
        for a in A:
            o[f"half last quarter, half {a}"] = (m["last quarter"] + m[a]) / 2
        for g in G:
            for a in ["last quarter", "year ago"] + list(A):
                o[f"half {g}, half {a}"] = (m[g] + m[a]) / 2
        out |= {k + s: x for k, x in o.items()}
    return out


def ours(q):
    t = TON[q]; D = day(t["notice"]); L = back(q, 1)
    assert REV[L][1] <= D and (REV[q][1] - D).days >= 5, q
    m = REV[L][0] * float(t["t"]) / float(t["t_prev"])
    r = PRI[q]["steel_early"] / PRI[L]["steel"]
    y = REV[back(q, 4)][0] * (1 + float(t["yoy"])) if t["yoy"] and back(q, 4) in REV else m
    return {"main": m, "S1 half steel": m * (1 + .5 * (r - 1)), "S2 full steel": m * r, "S3 year ago x growth": y}


def table(qs):
    act = {q: REV[q][0] for q in qs}
    F = {q: simple(q, day(TON[q]["notice"])) for q in qs}; O = {q: ours(q) for q in qs}
    return act, F, O


def miss(act, f, own):
    """list of misses in the chosen measure"""
    m = sum(act.values()) / len(act)
    return [abs(f[q] - act[q]) / (act[q] if own else m) for q in act]


def judge(act, F, mine, own, show=3, rivals=None):
    R = {k: {q: F[q][k] for q in act} for k in F[next(iter(act))]}
    if rivals:
        R |= rivals
    avg = lambda x: sum(x) / len(x)
    S = sorted(R, key=lambda k: avg(miss(act, R[k], own)))
    a = S[0]; b = next(k for k in S[1:] if k.split(" x ")[0] != a.split(" x ")[0])
    R["average of the two hardest"] = {q: (R[a][q] + R[b][q]) / 2 for q in act}
    S = sorted(R, key=lambda k: avg(miss(act, R[k], own)))
    me = miss(act, mine, own); h = miss(act, R[S[0]], own)
    w = [x < y for x, y in zip(me, h)]; n = len(w)
    return dict(n=n, me=avg(me), hard=S[0], hm=avg(h), wins=sum(w), last8=sum(w[-8:]), top=[(k, avg(miss(act, R[k], own))) for k in S[:show]], R=R, S=S)


def word(n, w, l8, me, hm):
    if n < 12: return "too few quarters"
    if w / n >= .7 and l8 >= 5 and me < hm:
        return "worth building" if (w - 1) / n >= .7 and l8 - 1 >= 5 else "build with caution (one flipped win loses the pass)"
    return "build with caution" if me <= .9 * hm and w / n >= .5 else "skip"


def line(tag, r):
    print(f"  {tag}: n {r['n']}, our miss {r['me']:.1%}, hardest '{r['hard']}' {r['hm']:.1%}, won {r['wins']} of {r['n']}, last 8: {r['last8']}  -> {word(r['n'], r['wins'], r['last8'], r['me'], r['hm'])}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    act, F, O = table(COUNT)
    print("forecasts without tonnes:", len(F[COUNT[0]]) + 1)
    lead = [(REV[q][1] - day(TON[q]["notice"])).days for q in COUNT]
    print("lead in days: lowest", min(lead), "middle", sorted(lead)[len(lead) // 2], "highest", max(lead))
    for own, nm in ((False, "share of the average quarter"), (True, "share of the quarter itself")):
        print(nm)
        r = judge(act, F, {q: O[q]["main"] for q in COUNT}, own, 6); line("MAIN", r)
        print("    hardest six:", "; ".join(f"{k} {x:.1%}" for k, x in r["top"]))
        L = miss(act, {q: F[q]["last quarter"] for q in COUNT}, own); print(f"    last quarter repeated: {sum(L) / len(L):.1%}; main wins {sum(a < b for a, b in zip(miss(act, {q: O[q]['main'] for q in COUNT}, own), L))}")
        for s in ("S1 half steel", "S2 full steel", "S3 year ago x growth"):
            line(s, judge(act, F, {q: O[q][s] for q in COUNT}, own))
            a = miss(act, {q: O[q]["main"] for q in COUNT}, own); b = miss(act, {q: O[q][s] for q in COUNT}, own)
            print(f"    grade B, main against this: main wins {sum(x < y for x, y in zip(a, b))} of {len(a)}")
        for nm2, qs in (("2017 to 2019", [q for q in COUNT if q < "2020"]), ("2025 on", [q for q in COUNT if q > "2024"]), ("not seen on both sides", [q for q in COUNT if q not in ("2018Q1", "2018Q2", "2025Q2", "2025Q3", "2026Q2", "2026Q3")])):
            a2 = {q: act[q] for q in qs}; line(nm2, judge(a2, F, {q: O[q]["main"] for q in qs}, own))
        V = [judge({q: act[q] for q in COUNT if q != d}, F, {q: O[q]["main"] for q in COUNT}, own) for d in COUNT]
        print("  one quarter left out, words:", sorted({word(x["n"], x["wins"], x["last8"], x["me"], x["hm"]) for x in V}), f"our miss {min(x['me'] for x in V):.1%} to {max(x['me'] for x in V):.1%}")
