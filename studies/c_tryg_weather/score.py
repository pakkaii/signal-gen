"""score.py [claims.csv index.csv normals.csv shares.csv notices.csv]: scores the frozen formula. Rules: frozen_choices.json.
claims: period,value,premium_m,... ; normals: print_date,yearly_m,q1..q4 (shares of the year, empty if not printed);
shares: when,danish_share (before / after); notices: print_date,period,cost_m."""
import csv, sys, pathlib
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
A = sys.argv[1:6] if len(sys.argv) >= 6 else ["claims.csv", "../c_alm_brand/index.csv", "normals.csv", "shares.csv", "notices.csv"]
rd = lambda p: list(csv.DictReader(open(H / p, encoding="utf-8"))) if (H / p).exists() else []
num = lambda p: int(p[:4]) * 4 + int(p[5]) - 1
name = lambda n: f"{n // 4}Q{n % 4 + 1}"
BREAK = num("2022Q2")
COUNT = lambda p: "2016Q1" <= p <= "2019Q4" or "2024Q1" <= p <= "2026Q3"


def fdate(p):
    y, q = int(p[:4]), int(p[5])
    return f"{y + (q == 4)}-{['04', '07', '10', '01'][q - 1]}-03"


def load():
    cl = {r["period"]: float(r["value"]) for r in rd(A[0]) if r["value"] != ""}
    pm = {r["period"]: float(r["premium_m"]) for r in rd(A[0]) if r.get("premium_m")}
    sh = {r["when"]: float(r["danish_share"]) for r in rd(A[3])}
    fac = sh["after"] / sh["before"] if len(sh) == 2 else 1.0
    ix = {}
    for r in rd(A[1]):
        if float(r["days_share"]) >= .9:
            k = fac if num(r["period"]) >= BREAK else 1
            ix[r["period"]] = dict(S=float(r["S"]) * k, R=float(r["R"]) * k, C=float(r["C"]) * k, S0=float(r["S"]), R0=float(r["R"]))
    return cl, pm, ix, sorted(rd(A[2]), key=lambda r: r["print_date"]), rd(A[4]), fac


def slopes(cl, ix, past, keys):
    keys = list(keys)
    while keys:
        X = np.array([[1] + [ix[p][k] for k in keys] for p in past]); y = np.array([cl[p] for p in past])
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        if min(b[1:]) >= 0:
            return b[0], dict(zip(keys, b[1:]))
        keys.pop(int(np.argmin(b[1:])))
    return float(np.mean([cl[p] for p in past])), {}


def ours(cl, ix, past, p, keys, level8=True):
    a, b = slopes(cl, ix, past, keys)
    if not level8:
        return max(0, a + sum(b[k] * ix[p][k] for k in b))
    l8 = past[-8:]
    return max(0, np.mean([cl[q] for q in l8]) + sum(b[k] * (ix[p][k] - np.mean([ix[q][k] for q in l8])) for k in b))


def rivals(cl, pm, nm, nt, past, p):
    v = [cl[q] for q in past]; n = num(p); f = {}; m = lambda x: float(np.mean(x)) if len(x) else None
    g = lambda k: cl.get(name(k)) if k < n else None
    same = [q for q in past if q[5] == p[5]]; sv = [cl[q] for q in same]
    f["last"], f["yago"] = g(n - 1), g(n - 4)
    for k in (2, 3, 4, 6, 8): f[f"avg{k}"] = m(v[-k:])
    f["avgall"] = m(v); f["avg_post"] = m([cl[q] for q in past if num(q) >= BREAK]) or f["avgall"]
    f["same2"], f["same3"], f["sameall"] = m(sv[-2:]), m(sv[-3:]), m(sv)
    top = max(past, key=lambda q: cl[q]); f["sameall_less_dearest"] = m([cl[q] for q in same if q != top])
    f["same_post"] = m([cl[q] for q in same if num(q) >= BREAK]) or f["sameall"]
    f["season8"] = max(0, f["avg8"] + f["sameall"] - f["avgall"]) if sv else None
    g5 = g(n - 5); f["growth"] = min(10, f["yago"] * f["last"] / g5) if None not in (f["yago"], f["last"], g5) and g5 > 0 else None
    pr = [r for r in nm if r["print_date"] < fdate(p)]; lp = [pm[q] for q in past if q in pm]
    f["normal"] = f["normal_season"] = None
    if pr and lp:
        r = pr[-1]; f["normal"] = float(r["yearly_m"]) / 4 / lp[-1] * 100
        sp = r.get("q" + p[5])
        f["normal_season"] = f["normal"] * (4 * float(sp) if sp else (f["sameall"] / f["avgall"] if sv and f["avgall"] else 1))
    got = [r for r in nt if r["period"] == p and r["print_date"] < fdate(p)]
    f["notice"] = float(got[-1]["cost_m"]) / lp[-1] * 100 if got and lp else None
    f = {k: f["avg8"] if x is None else x for k, x in f.items()}
    h = lambda a, b: (f[a] + f[b]) / 2
    for a, bs in {"yago": "last avg3 avg4 avg6 avg8", "sameall": "avg3 avg4 avg6 avg8 avgall yago", "normal": "avg3 avg4 avg6 avg8 yago same3 sameall",
                  "normal_season": "avg3 avg4 avg6 avg8 yago same3 sameall"}.items():
        for b in bs.split(): f[f"half_{a}_{b}"] = h(a, b)
    return f


def table(cl, pm, ix, nm, nt):
    out = []; ps = sorted(set(cl) & set(ix), key=num)
    for i, p in enumerate(ps):
        past = ps[:i]
        if len(past) < 8: continue
        o = lambda keys, l=True: ours(cl, ix, past, p, keys, l)
        out.append(dict(p=p, y=cl[p], main=o(["S", "R"]), A=rivals(cl, pm, nm, nt, past, p), S=ix[p]["S"], R=ix[p]["R"], b=slopes(cl, ix, past, ["S", "R"])[1],
                        B=dict(storm_only=o(["S"]), rain_only=o(["R"]), plain_fit=o(["S", "R"], False), cube=o(["C", "R"]), no_factor=o(["S0", "R0"]))))
    return out


def verdict(n, w, w8, m, r):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and m < r: return "worth building"
    if m <= .9 * r and w / n >= .5: return "build with caution"
    return "skip"


def grade(rows, which="A", own=0, show=True, get=None, label=""):
    """own=0: points; own=x: share of the own figure, quarters of at least x"""
    get = get or (lambda r: r["main"]); rs = [r for r in rows if r["y"] >= own]; d = lambda r: r["y"] if own else 1
    if not rs: return None
    F = {k: [r[which][k] for r in rs] for k in rs[0][which]}
    mi = lambda fc: float(np.mean([abs(x - r["y"]) / d(r) for x, r in zip(fc, rs)]))
    ms = {k: mi(x) for k, x in F.items()}
    if which == "A":
        a, b = sorted(ms, key=ms.get)[:2]; F["two_hardest"] = [(x + y) / 2 for x, y in zip(F[a], F[b])]; ms["two_hardest"] = mi(F["two_hardest"])
    h = min(ms, key=ms.get); G = [get(r) for r in rs]; m = mi(G)
    win = [abs(x - r["y"]) < abs(z - r["y"]) - 1e-12 for x, z, r in zip(G, F[h], rs)]
    v = verdict(len(rs), sum(win), sum(win[-8:]), m, ms[h])
    if v == "worth building" and verdict(len(rs), sum(win) - 1, sum(win[-8:]), m, ms[h]) != v: v = "build with caution"   # one win flipped
    if show:
        u = 100 if own else 1; av = np.mean([r["y"] for r in rs])
        e = lambda fc: np.mean([abs(x - r["y"]) / d(r) for x, r in list(zip(fc, rs))[-8:]]) * u
        print(f"{label}grade {which}, {'% of own figure, from ' + str(own) if own else 'points'}: n={len(rs)} won {sum(win)}, last 8: {sum(win[-8:])}, miss {m*u:.2f} against {h} {ms[h]*u:.2f}"
              f" ({(1 - m / ms[h]) * 100:+.0f}% smaller) -> {v}; last 8 miss {e(G):.2f} against {e(F[h]):.2f}" + ("" if own else f"; share of average level {av:.2f}: {m/av*100:.0f}% against {ms[h]/av*100:.0f}%"))
        print("   ", ", ".join(f"{k} {x*u:.2f}" for k, x in sorted(ms.items(), key=lambda t: t[1])))
    return dict(n=len(rs), w=sum(win), w8=sum(win[-8:]), m=m, r=ms[h], h=h, v=v, win=win)


if __name__ == "__main__":
    cl, pm, ix, nm, nt, fac = load(); rows = table(cl, pm, ix, nm, nt); c = [r for r in rows if COUNT(r["p"])]
    print(f"mix factor from April 2022: {fac:.3f}\nquarter  reported  ours  last8  year ago  same quarter all years  normal_season | S R | slopes")
    for r in rows:
        a = r["A"]; print(r["p"], " " if COUNT(r["p"]) else "x", " ".join(f"{x:5.2f}" for x in (r["y"], r["main"], a["avg8"], a["yago"], a["sameall"], a["normal_season"])), f"| {r['S']:.2f} {r['R']:.2f} |", " ".join(f"{k}={v:.3f}" for k, v in r["b"].items()))
    print("x = not counted\n\nCOUNTED"); g1 = grade(c); g2 = grade(c, own=1.0); g3 = grade(c, own=.5)
    if g2 is None or g2["n"] < 12: g2 = g3
    print(); grade(c, "B"); grade(c, "B", own=1.0)
    print("\n2020 to 2023, for information"); grade([r for r in rows if "2020" <= r["p"][:4] <= "2023"])
    order = ["skip", "too few", "build with caution", "worth building"]
    print("\nVERDICT (lower of the two measures):", min(g1["v"], g2["v"], key=order.index))
