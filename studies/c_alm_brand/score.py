"""score.py [claims.csv index.csv normals.csv]: scores the frozen formula once. Rules: frozen_choices.json."""
import csv, sys, pathlib
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
A = sys.argv[1:4] if len(sys.argv) >= 4 else ["claims.csv", "index.csv", "normals.csv"]
rd = lambda p: list(csv.DictReader(open(H / p, encoding="utf-8")))


def load():
    """periods like 2016Q1. claims: period,value. index: period,days_share,S,R,C. normals: print_date,low,high,q1,q2,q3,q4 (q empty when the split is not printed)"""
    cl = {r["period"]: float(r["value"]) for r in rd(A[0]) if r["value"] != ""}
    ix = {r["period"]: {k: float(r[k]) for k in ("S", "R", "C")} for r in rd(A[1]) if float(r["days_share"]) >= .9}
    return cl, ix, sorted(rd(A[2]), key=lambda r: r["print_date"])


num = lambda p: int(p[:4]) * 4 + int(p[5]) - 1
name = lambda n: f"{n // 4}Q{n % 4 + 1}"


def fdate(p):
    y, q = int(p[:4]), int(p[5])
    return f"{y + (q == 4)}-{['04', '07', '10', '01'][q - 1]}-03"


def slopes(cl, ix, past, keys):
    """least squares with a constant; a negative slope is set to zero and the rest fitted again"""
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


def rivals(cl, nm, past, p):
    v = [cl[q] for q in past]; n = num(p); f = {}
    g = lambda k: cl.get(name(k)) if k < n else None
    f["last"], f["yago"] = g(n - 1), g(n - 4)
    for k in (3, 4, 6, 8):
        f[f"avg{k}"] = np.mean(v[-k:])
    f["avgall"] = np.mean(v)
    same = [cl[q] for q in past if q[5] == p[5]]
    f["same2"] = np.mean(same[-2:]) if same else None
    f["same3"] = np.mean(same[-3:]) if same else None
    f["sameall"] = np.mean(same) if same else None
    f["season8"] = max(0, f["avg8"] + np.mean(same) - np.mean(v)) if same else None
    half = lambda a, b: None if a is None or b is None else (a + b) / 2
    f["half_yago_last"] = half(f["yago"], f["last"])
    g5 = g(n - 5)
    f["growth"] = min(10, f["yago"] * f["last"] / g5) if f["yago"] is not None and f["last"] is not None and g5 else None
    pr = [r for r in nm if r["print_date"] < fdate(p)]
    if pr:
        r = pr[-1]; q = r["q" + p[5]]
        f["normal"] = float(q) if q else (float(r["low"]) + float(r["high"])) / 2
        info = (float(r["low"]) + float(r["high"])) / 2 * 4 * [.35, .10, .25, .30][int(p[5]) - 1]
    else:
        f["normal"] = info = None
    for k in (3, 4, 6, 8):
        f[f"half_yago_avg{k}"] = half(f["yago"], f[f"avg{k}"])
        f[f"half_normal_avg{k}"] = half(f["normal"], f[f"avg{k}"])
    nt = H / "notices.csv"      # only if a company notice before the forecast date pins the figure: print_date,period,value
    got = [r for r in csv.DictReader(open(nt, encoding="utf-8")) if r["period"] == p and r["print_date"] < fdate(p)] if nt.exists() else []
    f["notice"] = float(got[-1]["value"]) if got else f["avg8"]
    f["half_normal_yago"] = half(f["normal"], f["yago"]); f["half_normal_same3"] = half(f["normal"], f["same3"])
    return {k: f["avg8"] if x is None and k != "normal" and not (k.startswith("half_normal") and f["normal"] is None) else x for k, x in f.items()}, info


def table(cl, ix, nm):
    out = []
    ps = sorted(set(cl) & set(ix), key=num)
    for i, p in enumerate(ps):
        past = ps[:i]
        if len(past) < 8:
            continue
        f, info = rivals(cl, nm, past, p)
        out.append(dict(p=p, y=cl[p], main=ours(cl, ix, past, p, "SR"), A=f, info=info, S=ix[p]["S"], R=ix[p]["R"],
                        b=slopes(cl, ix, past, "SR")[1],
                        B=dict(storm_only=ours(cl, ix, past, p, "S"), rain_only=ours(cl, ix, past, p, "R"),
                               plain_fit=ours(cl, ix, past, p, "SR", False), cube=ours(cl, ix, past, p, "CR"))))
    return out


def verdict(n, w, w8, m, r):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and m < r: return "worth building"
    if m <= .9 * r and w / n >= .5: return "build with caution"
    return "skip"


def grade(rows, which="A", own=False, show=True, get=None):
    """own=False: misses in points; own=True: share of the quarter's own figure, quarters of at least 1.0 only"""
    get = get or (lambda r: r["main"])
    rs = [r for r in rows if not own or r["y"] >= 1.0]
    d = lambda r: r["y"] if own else 1
    names = [k for k in rs[0][which] if all(r[which][k] is not None for r in rs)]
    gaps = [k for k in rs[0][which] if k not in names]
    ms = {k: np.mean([abs(r[which][k] - r["y"]) / d(r) for r in rs]) for k in names}
    h = min(ms, key=ms.get); m = np.mean([abs(get(r) - r["y"]) / d(r) for r in rs])
    win = [abs(get(r) - r["y"]) < abs(r[which][h] - r["y"]) - 1e-12 for r in rs]
    v = verdict(len(rs), sum(win), sum(win[-8:]), m, ms[h])
    if show:
        u = 100 if own else 1; t = "% of own figure" if own else "points"
        print(f"grade {which}, {t}: n={len(rs)} won {sum(win)}, last 8: {sum(win[-8:])}, miss {m*u:.2f} against {h} {ms[h]*u:.2f}"
              f" ({(1 - m / ms[h]) * 100:+.0f}% smaller) -> {v}")
        if not own: print(f"   as share of average level {np.mean([r['y'] for r in rs]):.2f}: {m / np.mean([r['y'] for r in rs]) * 100:.0f}% against {ms[h] / np.mean([r['y'] for r in rs]) * 100:.0f}%")
        l8 = rs[-8:]; print(f"   last 8 miss {np.mean([abs(get(r) - r['y']) / d(r) for r in l8])*u:.2f} against {np.mean([abs(r[which][h] - r['y']) / d(r) for r in l8])*u:.2f}")
        print("   all:", ", ".join(f"{k} {x*u:.2f}" for k, x in sorted(ms.items(), key=lambda t: t[1])))
        if gaps: print("   not available for every quarter, so not ranked:", ", ".join(
            f"{k} {np.mean([abs(r[which][k]-r['y'])/d(r) for r in rs if r[which][k] is not None])*u:.2f} (ours {np.mean([abs(get(r)-r['y'])/d(r) for r in rs if r[which][k] is not None])*u:.2f}, n={sum(r[which][k] is not None for r in rs)})"
            for k in gaps if any(r[which][k] is not None for r in rs)))
    return dict(n=len(rs), w=sum(win), w8=sum(win[-8:]), m=m, r=ms[h], h=h, v=v, win=win)


counted = lambda rows: [r for r in rows if not 2020 <= int(r["p"][:4]) <= 2023]
if __name__ == "__main__":
    cl, ix, nm = load(); rows = table(cl, ix, nm); c = counted(rows)
    print("quarter  reported  ours  avg8  year ago  normal | storm index  rain index | slopes")
    f2 = lambda x: "  -  " if x is None else f"{x:5.2f}"
    for r in rows:
        print(r["p"], "" if r in c else "(not counted)", f2(r["y"]), f2(r["main"]), f2(r["A"]["avg8"]), f2(r["A"]["yago"]), f2(r["A"]["normal"]), "|",
              f"{r['S']:.3f} {r['R']:.3f} |", " ".join(f"{k}={v:.3f}" for k, v in r["b"].items()))
    print("\nCOUNTED quarters"); g1 = grade(c); g2 = grade(c, own=True); print()
    grade(c, "B"); grade(c, "B", own=True)
    hi = [r for r in c if r["info"] is not None]
    print(f"\ninformation only, yearly normal with the 35/10/25/30 split known in hindsight: miss {np.mean([abs(r['info']-r['y']) for r in hi]):.2f}, ours {np.mean([abs(r['main']-r['y']) for r in hi]):.2f}, n={len(hi)}")
    print("\nALL quarters, 2020 to 2023 included, for information"); grade(rows)
    order = ["skip", "too few", "build with caution", "worth building"]
    print("\nVERDICT (lower of the two measures, before the cap):", min(g1["v"], g2["v"], key=order.index))
