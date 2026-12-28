"""Scores the frozen rules (frozen_choices.json). Reads counted.csv, data/reported.csv (quarter,value,...), data/fy2019.csv,
data/price.csv, data/storage.csv (month_end,avg,end,mean_avg,mean_end). Prints misses in percent, not a table of the reported figures."""
import csv, math, sys
import numpy as np
from net import DATA, HERE
Q = lambda i: "%dQ%d" % (i // 4, i % 4 + 1)
I = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
COUNTED = [I(x) for x in "2019Q3 2019Q4 2024Q1 2024Q2 2024Q3 2024Q4 2025Q1 2025Q2 2025Q3 2025Q4 2026Q1 2026Q2 2026Q3".split()]
UNPROVEN = [I(x) for x in "2024Q1 2024Q2 2024Q3 2025Q1 2026Q3".split()]
SEEN = [I(x) for x in ("2019Q3", "2024Q1")]


def load():
    C = {}
    for r in csv.DictReader(open(HERE / "counted.csv")):
        i = int(r["month"][:4]) * 4 + (int(r["month"][4:]) - 1) // 3
        d = C.setdefault(i, {"n": 0, "m": []}); d["n"] += 1
        for k in r:
            if k != "month": d[k[:-4]] = d.get(k[:-4], 0) + float(r[k])
        d["m"].append(sum(float(r[k + "_gwh"]) for k in ("hly_rank", "hly_5", "hly_6", "hly_other")))
    C = {i: d for i, d in C.items() if d["n"] == 3}
    for d in C.values():
        d["hly"] = sum(d["m"]); d["gas"] = d["gas_thrml"] + d["gas_cogen"]
        d["natA"] = d["coal"] + d["gas"] + d["diesel"]; d["natT"] = d["coal"] + d["gas_thrml"] + d["diesel"]
    R = {I(r["quarter"]): float(r["value"]) for r in csv.DictReader(open(DATA / "reported.csv", encoding="utf-8"))}
    fy = float(next(csv.DictReader(open(DATA / "fy2019.csv", encoding="utf-8")))["value"])
    ratio19 = fy / sum(C[i]["hly"] for i in range(I("2018Q3"), I("2019Q2") + 1))
    H = {i: C[i]["hly"] * ratio19 for i in C if i <= I("2019Q2")}; H.update(R)          # stand-ins, rivals' memory only
    p = {}
    for r in csv.DictReader(open(DATA / "price.csv")):
        p.setdefault(int(r["month"][:4]) * 4 + (int(r["month"][4:]) - 1) // 3, []).append(float(r["price"]))
    P = {i: sum(v) / 3 for i, v in p.items() if len(v) == 3}
    S = {}
    if (DATA / "storage.csv").exists():
        for r in csv.DictReader(open(DATA / "storage.csv")):
            S[I(r["quarter"])] = {k: float(v) for k, v in r.items() if k != "quarter" and v != ""}
    return C, R, H, ratio19, P, S


def ours(C, R, ratio19, t):
    c = C[t]["hly"]; o = {}
    def rat(js):
        return sum(R[j] for j in js) / sum(C[j]["hly"] for j in js)
    l4 = [j for j in range(t - 4, t) if j in R]
    if t - 1 in R: k = rat(l4) if R[t - 1] < 100 else rat([t - 1])
    elif t == I("2019Q3"): k = ratio19
    else: return None
    o["MAIN count x last quarter's ratio"] = c * k
    o["S1 plain count"] = c
    if l4: o["S2 ratio of last four"] = c * rat(l4)
    elif t == I("2019Q3"): o["S2 ratio of last four"] = c * ratio19
    o["S3 two months only x 3/2"] = sum(C[t]["m"][:2]) * 1.5 * k
    if t - 4 in R: o["B ratio a year ago"] = c * rat([t - 4])
    if t - 1 in R:
        L, D = R[t - 1], C[t - 1]
        o["B count + last quarter's difference"] = c + L - D["hly"]
        o["B steam units counted, rest as last"] = L + C[t]["hly_rank"] - D["hly_rank"]
        o["B Units 5 and 6 counted, rest as last"] = L + C[t]["hly_5"] + C[t]["hly_6"] - D["hly_5"] - D["hly_6"]
        if D["hly_rank"] > 0: o["B last x change in steam units"] = L * C[t]["hly_rank"] / D["hly_rank"]
    return o


def rivals(C, H, P, S, t):
    h = lambda k: H.get(t - k)
    if any(h(k) is None for k in range(1, 9)): return {}
    o = {}; av = lambda n: sum(h(k) for k in range(1, n + 1)) / n
    last, ya = h(1), h(4); avs = {n: av(n) for n in (2, 3, 4, 6, 8)}
    o["last quarter"], o["year ago"] = last, ya
    for n, v in avs.items(): o["average of last %d" % n] = v
    s2 = o["same quarter, two years"] = (ya + h(8)) / 2
    if h(12) is not None: o["same quarter, three years"] = (ya + h(8) + h(12)) / 3
    g = h(1) / h(5); o["year ago x latest growth"] = ya * g; o["year ago x half growth"] = ya * (1 + g) / 2
    o["last x last year's season"] = last * h(4) / h(5)
    for n, v in list(avs.items()) + [("last", last)]: o["half year ago, half %s" % n] = (ya + v) / 2
    for n, v in list(avs.items()) + [("two-year season", s2)]: o["half last, half %s" % n] = (last + v) / 2
    nat = {}
    for sc in ("natA", "natT"):
        N = lambda k, sc=sc: C[t - k][sc]; w = "all thermal" if sc == "natA" else "thermal without cogeneration"
        n0 = N(0); m4 = sum(N(k) for k in range(1, 5)); r4 = sum(h(k) for k in range(1, 5))
        nat[w + " x last share"] = n0 * last / N(1); nat[w + " x year-ago share"] = n0 * ya / N(4)
        nat[w + " x four-quarter share"] = n0 * r4 / m4
        nat["last + change in " + w] = last + n0 - N(1); nat["year ago + change in " + w] = ya + n0 - N(4)
        nat["average of four + change in " + w] = r4 / 4 + n0 - m4 / 4
        gk = "gas" if sc == "natA" else "gas_thrml"; G = lambda k, gk=gk: C[t - k][gk]; K = lambda k: C[t - k]["coal"]
        w2 = "coal + gas share (%s), " % ("all gas" if sc == "natA" else "without cogeneration")
        for nm, ks in (("last", [1]), ("year ago", [4]), ("four quarters", [1, 2, 3, 4])):
            nat[w2 + nm] = K(0) + G(0) * max(0, sum(h(k) - K(k) for k in ks)) / sum(G(k) for k in ks)
    for k, v in list(nat.items()):
        o["N " + k] = v
        for n, x in (("last", last), ("year ago", ya), ("average of four", avs[4])): o["N half %s, half %s" % (k, n)] = (v + x) / 2
    if t in P and t - 4 in P and t - 1 in P:
        a, b = P[t] / P[t - 1], P[t] / P[t - 4]
        o["P last x price change"], o["P last x half price change"] = last * a, last * (1 + a) / 2
        o["P year ago x price change"], o["P year ago x half price change"] = ya * b, ya * (1 + b) / 2
    def x(i, names):
        r = [1.0]
        for n in names:
            if n in ("price", "logprice"):
                if i not in P: return None
                r.append(P[i] if n == "price" else math.log(P[i]))
            elif n in ("sto_avg", "sto_end", "inflow"):
                if i not in S or (n == "inflow" and i - 1 not in S): return None
                s = S[i]
                try: r.append(s["avg"] - s["mean_avg"] if n == "sto_avg" else s["end"] - s["mean_end"] if n == "sto_end" else C[i]["hydro"] + s["end"] - S[i - 1]["end"])
                except KeyError: return None
            else: r.append(C[i][n])
        return r
    for nm, names in (("hydro output", ["hydro"]), ("hydro and total output", ["hydro", "all"]), ("price", ["price"]), ("log price", ["logprice"]),
                      ("storage average", ["sto_avg"]), ("storage at end", ["sto_end"]), ("inflows", ["inflow"]), ("storage and price", ["sto_avg", "price"]),
                      ("hydro, total output, price", ["hydro", "all", "price"]), ("all thermal", ["natA"]), ("thermal without cogeneration", ["natT"]),
                      ("coal and gas", ["coal", "gas"]), ("coal and gas without cogeneration", ["coal", "gas_thrml"])):
        x0 = x(t, names); tr = [(x(i, names), H[i]) for i in sorted(H) if i < t and i in C]; tr = [z for z in tr if z[0]]
        if x0 and len(tr) >= 12:
            b = np.linalg.lstsq(np.array([z[0] for z in tr]), np.array([z[1] for z in tr]), rcond=None)[0]
            o["L line on " + nm] = max(0.0, float(np.dot(b, x0)))
    return o


def miss(F, R, ts, how="a"):
    e = [abs(F[t] - R[t]) for t in ts]
    if how == "a": return 100 * sum(e) / sum(R[t] for t in ts)
    o = [100 * x / R[t] for x, t in zip(e, ts)]
    return float(np.mean([min(100, v) for v in o]) if how == "b" else np.mean(o) if how == "u" else np.median(o))


def wins(A, B, R, ts): return sum(abs(A[t] - R[t]) < abs(B[t] - R[t]) - 1e-9 for t in ts)


def grade(n, w, w8, n8, m, r):
    if n < 12: return "too few"
    if w >= .7 * n and w8 >= 5 * n8 / 8 and m < r: return "worth building"
    if m <= .9 * r and w >= n / 2: return "build with caution"
    return "skip"


def hardest(V, R, ts, how): return min((k for k in V if all(t in V[k] for t in ts)), key=lambda k: miss(V[k], R, ts, how))


def judge(M, V, R, ts, how, names=None):
    k = hardest(V, R, ts, how); l8 = ts[-8:]
    w, w8 = wins(M, V[k], R, ts), wins(M, V[k], R, l8); m, r = miss(M, R, ts, how), miss(V[k], R, ts, how)
    return k, w, w8, m, r, grade(len(ts), w, w8, len(l8), m, r)


def build(noise=None):
    C, R, H, ratio19, P, S = load(); O, V = {}, {}
    if noise:
        for t in C: C[t]["hly"] *= noise.get(t, 1)
    for t in sorted(R):
        if t not in C: continue
        o = ours(C, R, ratio19, t)
        if o:
            for k, v in o.items(): O.setdefault(k, {})[t] = v
        for k, v in rivals(C, H, P, S, t).items(): V.setdefault(k, {})[t] = v
    return C, R, O, V, S, ratio19


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    C, R, O, V, S, ratio19 = build(); M = O["MAIN count x last quarter's ratio"]
    ts = [t for t in COUNTED if t in R and t in M]; print("counted quarters:", len(ts), [Q(t) for t in ts]); print("rivals:", len(V), "storage quarters:", len(S))
    for how, nm in (("a", "a) share of the average quarter"), ("b", "b) share of the quarter itself, capped at 100%")):
        print("\n== MEASURE", nm)
        k, w, w8, m, r, g = judge(M, V, R, ts, how)
        print("GRADE A: %s | won %d of %d, last 8: %d | miss %.2f%% against %.2f%% | hardest: %s" % (g, w, len(ts), w8, m, r, k))
        H8 = ts[-8:]; print("  last 8: miss %.2f%% against %.2f%%" % (miss(M, R, H8, how), miss(V[k], R, H8, how)))
        bad = dict(M)
        for pct in (2, 5, 10):
            for t in UNPROVEN: bad[t] = M[t] + (1 if M[t] >= R[t] else -1) * pct / 100 * R[t]
            kk = judge(bad, V, R, ts, how); print("  replaced files moved %d%% against us: %s, won %d, last 8 %d, miss %.2f%%" % (pct, kk[5], kk[1], kk[2], kk[3]))
        pr = [t for t in ts if t not in UNPROVEN]; kk = judge(M, V, R, pr, how); print("  only quarters with proven files (%d): won %d, miss %.2f%% against %.2f%% (%s)" % (len(pr), kk[1], kk[3], kk[4], kk[0]))
        ns = [t for t in ts if t not in SEEN]; kk = judge(M, V, R, ns, how); print("  without quarters seen (%d): won %d, miss %.2f%% against %.2f%%: %s" % (len(ns), kk[1], kk[3], kk[4], kk[5]))
        print("  one win flipped:", grade(len(ts), w - 1, w8 - 1, 8, m, r))
        print("  uncapped %.2f%% against %.2f%%; middle miss %.2f%% against %.2f%%" % (miss(M, R, ts, "u"), miss(V[k], R, ts, "u"), miss(M, R, ts, "m"), miss(V[k], R, ts, "m")))
        print("  rivals, hardest first (existing for every counted quarter):")
        full = sorted((x for x in V if all(t in V[x] for t in ts)), key=lambda x: miss(V[x], R, ts, how))
        plain = ["last quarter", "year ago", "average of last 4", "average of last 8"]
        for x in full[:14] + [x for x in full[14:] if x in plain or x[0] in "PL"]: print("    %6.2f%%  we won %2d  %s" % (miss(V[x], R, ts, how), wins(M, V[x], R, ts), x))
        x = next(x for x in full if not x.startswith("N") and "thermal" not in x and "coal" not in x); print("  hardest without any output by fuel: %s %.2f%%, we won %d" % (x, miss(V[x], R, ts, how), wins(M, V[x], R, ts)))
        print("GRADE B, shorter forms of our own:")
        for x in O:
            tt = [t for t in ts if t in O[x]]
            print("    %6.2f%%  main won %2d of %d  %s" % (miss(O[x], R, tt, how), wins(M, O[x], R, tt), len(tt), x))
        fb = [x for x in O if not x.startswith("MAIN")]; full = {x: O[x] for x in fb}; kk = judge(M, full, R, [t for t in ts if t != I("2019Q3")], how)
        print("  grade B against the hardest (%s): %s, won %d of %d" % (kk[0], kk[5], kk[1], len(ts) - 1))
    ka, kb = hardest(V, R, ts, "a"), hardest(V, R, ts, "b")
    print("\nquarter: miss of main, plain count, hardest a, hardest b, in % of the quarter (positive = too high); ratio reported/counted")
    for t in sorted(M):
        pc = lambda F: "%+7.1f" % (100 * (F[t] / R[t] - 1)) if t in F else "      -"
        print(Q(t), "*" if t in ts else " ", pc(M), pc(O["S1 plain count"]), pc(V[ka]), pc(V[kb]), "  %.2f" % (R[t] / C[t]["hly"]), "files replaced later" if t in UNPROVEN else "")
    nc = [t for t in sorted(M) if t not in ts]
    if nc: print("2020 to 2023, not counted (%d): miss %.2f%% against %.2f%%, won %d" % (len(nc), miss(M, R, nc), miss(V[ka], R, nc), wins(M, V[ka], R, nc)))
    print("versions tried: 1 main, 3 side, %d other forms" % (len(O) - 4))
