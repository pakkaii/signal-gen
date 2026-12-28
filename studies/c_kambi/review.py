"""Independent rebuild from frozen_choices.json. Own code; imports nothing from build_signal.py or score.py. Prints no margins."""
import csv, itertools, json, pathlib
from datetime import date, timedelta
from statistics import mean
H = pathlib.Path(__file__).resolve().parent
LG = ("en", "es", "de", "it", "fr")
AL = json.loads((H / "aliases.json").read_text(encoding="utf-8"))
rows = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf-8")))
MM = {r["quarter"]: r for r in rows("margins.csv")}
Q = sorted(MM)
M = [float(MM[q]["margin"]) for q in Q]
N = {q: i for i, q in enumerate(Q)}
assert Q == [f"{y}Q{k}" for y in range(2014, 2027) for k in (1, 2, 3, 4)][:len(Q)]
qof = lambda d: f"{d.year}Q{(d.month + 2) // 3}"


def cutoff(q):
    y, k = int(q[:4]), int(q[5])
    return (date(y + 1, 1, 1) if k == 4 else date(y, 3 * k + 1, 1)) + timedelta(4)


FILES = {}
for lg in LG:
    for y in range(2014, 2027):
        d = json.loads((H / "data" / "of" / f"{y}-{(y + 1) % 100:02d}_{lg}.1.json").read_text(encoding="utf-8"))
        L = []
        for m in d["matches"]:
            s = m.get("score")
            s = s.get("ft") if isinstance(s, dict) else s
            if s:
                L.append((date.fromisoformat(m["date"]), AL.get(lg, {}).get(m["team1"], m["team1"]), AL.get(lg, {}).get(m["team2"], m["team2"]), *s))
        FILES[lg, y] = L


def signal(K=20, home=65, nu=.75, warm=10, seasons=range(2014, 2027), reset=False):
    P = {}
    for lg in LG:
        r, n = {}, {}
        for y in seasons:
            L = FILES[lg, y]
            clubs = {c for m in L for c in m[1:3]}
            left = [v for c, v in r.items() if c not in clubs]
            entry = mean(left) if left else 1500.
            r = {c: r.get(c, entry) for c in clubs}
            n = {c: n.get(c, 0) for c in clubs}
            for d, G in itertools.groupby(sorted(L, key=lambda m: m[0]), key=lambda m: m[0]):
                eve = dict(r)
                todo = []
                for _, h, a, x, z in G:
                    gap = eve[h] + home - eve[a]
                    odds = 10 ** (gap / 400)
                    den = odds ** .5 + odds ** -.5 + nu
                    ph, pa = odds ** .5 / den, odds ** -.5 / den
                    if n[h] >= warm and n[a] >= warm:
                        P.setdefault(qof(d), []).append((ph - (x > z)) if ph >= pa else (pa - (z > x)))
                    u = K * ((1 if x > z else .5 if x == z else 0) - odds / (1 + odds))
                    todo += [(h, u), (a, -u)]
                for c, u in todo:
                    r[c] += u
                    n[c] += 1
    return {q: 100 * mean(v) for q, v in P.items() if len(v) >= 100}, {q: len(v) for q, v in P.items()}


def main(F, i, full=False, cap=1., fixed=None, sign=1):
    """forecast for quarter i; only quarters before i are used for the slope"""
    def pair(j):
        b = [F[Q[k]] for k in range(max(0, j - 4), j) if Q[k] in F]
        if j < 4 or Q[j] not in F or not b or (full and len(b) < 4):
            return None
        return sign * (F[Q[j]] - mean(b)), mean(M[j - 4:j])
    past = [(p[0], M[j] - p[1]) for j in range(i) if (p := pair(j))]
    k = fixed if fixed is not None else 0. if len(past) < 3 else min(cap, max(0., sum(a * b for a, b in past) / sum(a * a for a, _ in past)))
    p = pair(i)
    return p[1] + k * p[0], k, p[0]


RG = [(date.fromisoformat(r["printed"]), (float(r["low"]) + float(r["high"])) / 2) for r in rows("ranges.csv")]
PRE = {r["quarter"]: (date.fromisoformat(r["printed"]), float(r["value"])) for r in rows("pre.csv")}


def rivals(i):
    p, q = M[:i], Q[i]
    for j in range(i):
        assert date.fromisoformat(MM[Q[j]]["release_date"]) <= cutoff(q), (Q[j], q)
    f = {"last": p[-1], "year ago": p[-4], "all past": mean(p), "same quarter": mean(p[i % 4::4])}
    A = {f"avg{n}": mean(p[-n:]) for n in (3, 4, 6, 8)}
    r = [v for d, v in sorted(RG) if d <= cutoff(q)]
    f["range"] = r[-1] if r else A["avg4"]
    if q in PRE and PRE[q][0] <= cutoff(q):
        f["range"] = PRE[q][1]
    o = dict(f, **A)
    c = i % 4
    o["range less done"] = (4 * f["range"] - sum(p[i - c:])) / (4 - c)
    o["last + step"] = p[-1] + mean(M[j] - M[j - 1] for j in range(i % 4, i, 4) if j)
    g = [M[j] - mean(M[j - 4:j]) for j in range(i % 4, i, 4) if j >= 4]
    o["avg4 + season"] = A["avg4"] + mean(g)
    o["year ago x growth"] = p[-4] * p[-1] / p[-5]
    o["avg4 + drift"] = A["avg4"] + .625 * (A["avg4"] - mean(p[-8:-4]))
    for a, b in list(itertools.product(f, A)) + list(itertools.combinations(f, 2)):
        o[f"{a} & {b}"] = (o[a] + o[b]) / 2
    return o


C = [N[q] for q in Q if "2017" <= q[:4] <= "2019" or q[:4] >= "2024"]
RV = {i: rivals(i) for i in C}


def grade(us, C=C, extra=None):
    out = []
    lvl = mean(M[i] for i in C)
    for own in (0, 1):
        miss = lambda g: 100 * mean(abs(g(i) - M[i]) / (M[i] if own else lvl) for i in C)
        t = {k: miss(lambda i: RV[i][k]) for k in RV[C[0]]}
        h = min(t, key=t.get)
        w = [abs(us[i] - M[i]) < abs(RV[i][h] - M[i]) - 1e-9 for i in C]
        a, n, s = miss(lambda i: us[i]), len(C), sum(w)
        v = "worth" if s >= .7 * n and sum(w[-8:]) >= 5 and a < t[h] else "caution" if a <= .9 * t[h] and s >= .5 * n else "skip"
        out.append((round(a, 2), h, round(t[h], 2), s, sum(w[-8:]), v))
    return out


if __name__ == "__main__":
    F, n = signal()
    old = {r["quarter"]: r for r in rows("signal.csv")}
    print("1. SIGNAL. quarters", len(F), "of", len(old), "| largest difference", f"{max(abs(F[q] - float(old[q]['F'])) for q in F):.6f}", "| match counts equal:", all(n[q] == int(old[q]["n"]) for q in F))
    for q in ("2017Q1", "2019Q2", "2024Q1", "2026Q2", "2026Q3"):
        print("  ", q, n[q], round(F[q], 3), "saved", old[q]["n"], old[q]["F"])
    res = {i: main(F, i) for i in C}
    us = {i: r[0] for i, r in res.items()}
    print("2. FORECASTS", len(C), "| rivals", len(RV[C[0]]), "| slopes", " ".join(f"{Q[i]}:{r[1]:.2f}" for i, r in res.items()))
    for r in grade(us):
        print("   ", r)
    t = sorted((100 * mean(abs(RV[i][k] - M[i]) for i in C) / mean(M[i] for i in C), 100 * mean(abs(RV[i][k] - M[i]) / M[i] for i in C), k) for k in RV[C[0]])
    print("   five hardest:", "; ".join(f"{k} {a:.2f}/{b:.2f}" for a, b, k in t[:5]))
    print("   needed for caution: miss at most", round(.9 * t[0][0], 2), "and", round(.9 * min(x[1] for x in t), 2))
    print("   every earlier margin in print at each cut-off: yes (asserted). Days from quarter end to report, counted:", sorted((date.fromisoformat(MM[Q[i]]["release_date"]) - cutoff(Q[i])).days + 5 for i in C))
    print("3. SIGN. fewer favourites winning should lift the margin; surprise change v margin less average, same sign in", sum((res[i][2] > 0) == (M[i] > mean(M[i - 4:i])) for i in C), "of", len(C), "| slope learned if the sign is turned round:", sorted({round(main(F, i, sign=-1)[1], 2) for i in C}), "(0 = switched off)")
    z = list(M)
    for i in C:                                       # a forecast must not move when later margins are changed
        M[i:] = [99.] * (len(M) - i)
        assert abs(main(F, i)[0] - us[i]) < 1e-9
        M[:] = z
    print("   forecast unchanged when its own and all later margins are overwritten: yes")
    print("4. ROBUST?")
    V = {}
    V["strict: four full quarters of F needed"] = {i: main(F, i, full=True)[0] for i in C}
    for K, h, nu, w in itertools.product((10, 15, 20, 25, 30, 40), (45, 55, 65, 75, 85, 100), (.6, .75, .9), (5, 10, 19)):
        f = signal(K, h, nu, w)[0]
        V[f"K{K} home{h} draw{nu} warm{w}"] = {i: main(f, i)[0] for i in C}
    G = {k: grade(v) for k, v in V.items()}
    print("   strict reading:", G["strict: four full quarters of F needed"])
    best = min(G, key=lambda k: G[k][0][0])
    print("   other settings tried:", len(G) - 1, "| words:", {w: sum(w in (g[0][5], g[1][5]) for g in G.values()) for w in ("worth", "caution", "skip")}, "| smallest miss:", best, G[best])
    S = {k / 100: grade({i: main(F, i, fixed=k / 100)[0] for i in C}) for k in range(0, 101)}
    b = min(S, key=lambda k: S[k][0][0])
    print("   slope picked afterwards, 0 to 1: best", b, S[b], "| any above skip:", any(r[5] != "skip" for g in S.values() for r in g))
    print("   leave one out:", {tuple(x[5] for x in grade(us, [j for j in C if j != i])) for i in C}, "| leave two out, share not skip:", round(mean(any(x[5] != "skip" for x in grade(us, [j for j in C if j not in p])) for p in itertools.combinations(C, 2)), 3))
    print("   smallest rival miss without avg4 and its mixes:", next((round(a, 2), k) for a, _, k in t if "avg4" not in k))
    print("5. CLUB NAMES. new clubs per season, most:", {lg: max(len({c for m in FILES[lg, y] for c in m[1:3]} - {c for m in FILES[lg, y - 1] for c in m[1:3]}) for y in range(2015, 2027)) for lg in LG})
    print("6. DEFINITION. 2016 lifted to the margin before marketing costs (first, second, fourth quarter by 0.2, 0.4, 0.4 as printed later; third by 0 or, as its chart suggests, 0.4)")
    keep = list(M)
    for third in (0, .4):
        for q, up in (("2016Q1", .2), ("2016Q2", .4), ("2016Q3", third), ("2016Q4", .4)):
            M[N[q]] = keep[N[q]] + up
        print("   third", third, "| last-4 average too low by", {Q[i]: round(mean(M[i - 4:i]) - mean(keep[i - 4:i]), 2) for i in C[:4]})
        RV.update({i: rivals(i) for i in C})
        print("     ", grade({i: main(F, i)[0] for i in C}))
        M[:] = keep
    RV.update({i: rivals(i) for i in C})
