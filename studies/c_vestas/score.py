"""Scores the frozen forecasts. Inputs: figures.csv, orders.csv, backlog.csv, guidance.csv, steel.csv, eurusd.csv.
Run: python -I -X utf8 score.py"""
import csv, math, os, statistics as st
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda n: list(csv.DictReader(open(os.path.join(H, n), encoding="utf8")))
def key(p): y, q = p.split("Q"); return int(y) * 4 + int(q) - 1
def per(k): return f"{k//4}Q{k%4+1}"
num = lambda x: float(x) if x not in ("", None) else None

STEEL = {key(r["period"]): float(r["index"]) for r in rd("steel.csv")}
FX = {key(r["period"]): float(r["eurusd"]) for r in rd("eurusd.csv")}


def load(co):
    F = {key(r["period"]): dict(rev=num(r["revenue"]), srv=num(r["service_revenue"]), gm=num(r["gross_margin"]),
         gp=num(r["gross_profit"]), ebit=num(r["ebit_bsi"]), rel=r["release_date"]) for r in rd("figures.csv") if r["company"] == co}
    for f in F.values():          # full precision where both lines are printed
        if f["gp"] is not None and f["rev"]: f["gm"] = f["gp"] / f["rev"]
        elif f["gm"] is not None: f["gm"] /= 100
    O = {key(r["period"]): dict(mw=float(r["mw"]), asp=float(r["asp"]), am=num(r["americas_share"]) or 0.0) for r in rd("orders.csv") if r["company"] == co}
    B = {key(r["period"]): float(r["turbine_backlog_meur"]) for r in rd("backlog.csv") if r["company"] == co}
    if co == "vestas":
        for i in range(12):
            k = key("2020Q4") + i
            if k in B: B[k] -= 3900 * (12 - i) / 12
    G = [r for r in rd("guidance.csv")] if co == "vestas" else []
    return F, O, B, G


def vintage(k, F, O, B, detail=False):
    """price per MW, constant currency, of the slice leaving the backlog in quarter k; uses data to k-1"""
    e = k - 1
    if e not in B or any((e - i) not in F or F[e - i]["rev"] is None or F[e - i]["srv"] is None for i in range(4)): return None
    half = sum(F[e - i]["rev"] - F[e - i]["srv"] for i in range(4)) / 2
    hi = B[e]; lo = max(0.0, hi - half); depth = 0.0; eur = mw = cc = 0.0; lag = 0.0
    j = e
    while depth < hi - 1e-9:
        if j not in O: return None
        v = O[j]["mw"] * O[j]["asp"]
        a, b = max(depth, lo), min(depth + v, hi)
        if b > a:
            w = (b - a) / v
            eur += b - a; mw += w * O[j]["mw"]; cc += (b - a) * (1 + O[j]["am"] * (FX[j] / 1.20 - 1)); lag += (b - a) * (k - j)
        depth += v; j -= 1
    return (cc / mw, lag / eur) if detail else cc / mw


def guidance_forecast(k, F, G):
    y, q = divmod(k, 4)
    m = [3, 6, 9, 12][q]; fd = f"{y + (m == 12)}-{m % 12 + 1:02d}-01"
    g = [r for r in G if int(r["year"]) == y and r["in_force_from"] < fd]
    if not g: return None
    g = max(g, key=lambda r: r["in_force_from"])
    mid = lambda a, b: (float(a) + float(b or a)) / 2
    R, M = mid(g["rev_low"], g["rev_high"]), mid(g["ebit_low"], g["ebit_high"]) / 100
    past, rem = range(y * 4, k), [i - 4 for i in range(k, y * 4 + 4)]
    if any(F[i]["ebit"] is None or F[i]["gp"] is None for i in list(past) + rem if i in F) or any(i not in F for i in list(past) + rem): return None
    fixed = sum(F[i]["gp"] - F[i]["ebit"] for i in rem)
    rl = R - sum(F[i]["rev"] for i in past)
    if rl <= 0: return None
    gm = (M * R - sum(F[i]["ebit"] for i in past) + fixed) / rl
    if len(rem) > 1: gm += F[k - 4]["gm"] - sum(F[i]["gp"] for i in rem) / sum(F[i]["rev"] for i in rem)
    return gm


def X(k, lag, F, O, B, steel=True):
    p, p0 = vintage(k, F, O, B), vintage(k - lag, F, O, B)
    b = F.get(k - lag)
    if p is None or p0 is None or not b or b["gm"] is None: return None
    c = 0.5 if k >= key("2023Q3") else 1.0
    s = 0.15 * c * math.log(STEEL[k - 2] / STEEL[k - 2 - lag]) if steel else 0.0
    return (1 - b["srv"] / b["rev"]) * (1 - b["gm"]) * (math.log(p / p0) - s)


def slope(k, lag, F, O, B, steel=True):
    pts = [(X(j, lag, F, O, B, steel), F[j]["gm"] - F[j - lag]["gm"]) for j in sorted(F) if j < k and j - lag in F and F[j]["gm"] is not None and F[j - lag]["gm"] is not None]
    pts = [p for p in pts if p[0] is not None]
    if len(pts) < 8: return 0.5, len(pts)
    return min(1.0, max(0.0, sum(a * b for a, b in pts) / sum(a * a for a, b in pts))), len(pts)


def forecasts(k, F, O, B, G):
    g = lambda i: F[i]["gm"] if i in F else None
    if any(g(k - i) is None for i in (1, 2, 4)): return None
    x4, x1, xn = X(k, 4, F, O, B), X(k, 1, F, O, B), X(k, 4, F, O, B, False)
    if x4 is None or x1 is None: return None
    b4, n = slope(k, 4, F, O, B); b1, _ = slope(k, 1, F, O, B); bn, _ = slope(k, 4, F, O, B, False)
    l = F[k - 1]
    f = {"main": g(k - 4) + b4 * x4, "S1_last_quarter_base": g(k - 1) + b1 * x1, "S2_no_fit": g(k - 4) + x4, "S3_no_steel": g(k - 4) + bn * xn,
         "last": g(k - 1), "year_ago": g(k - 4), "last_plus_change": 2 * g(k - 1) - g(k - 2),
         "obvious": g(k - 1) + (1 - l["srv"] / l["rev"]) * (1 - l["gm"]) * math.log(O[k - 1]["asp"] / O[k - 2]["asp"])}
    gd = guidance_forecast(k, F, G) if G else None
    if gd is not None: f["guidance"] = gd
    p, lg = vintage(k, F, O, B, True)
    return f, dict(b=b4, n=n, x=x4, p=p, lag=lg)


OURS = ["main", "S1_last_quarter_base", "S2_no_fit", "S3_no_steel"]
SIMPLE = ["last", "year_ago", "last_plus_change", "obvious", "guidance"]


def table(rows, title, rival=None):
    if not rows: return None
    miss = lambda n, R: st.mean(abs(r["f"][n] - r["a"]) * 100 for r in R)
    have = lambda n: [r for r in rows if n in r["f"]]
    if rival is None:
        c = [n for n in SIMPLE if len(have(n)) >= 0.8 * len(rows)]
        rival = min(c, key=lambda n: miss(n, have(n)))
    print(f"\n{title}: {len(rows)} quarters; rival {rival}")
    for n in OURS + SIMPLE:
        R = have(n)
        if not R: continue
        C = [r for r in R if rival in r["f"]]
        won = sum(abs(r["f"][n] - r["a"]) < abs(r["f"][rival] - r["a"]) for r in C)
        d = sum((r["f"][n] - r["l"]) * (r["a"] - r["l"]) > 0 for r in R)
        ms = f"{miss(n, C):5.2f} v {miss(rival, C):5.2f}" if C else ""
        print(f"  {n:21s} miss {miss(n, R):5.2f} (n {len(R):2d})  against rival {ms}, won {won:2d}/{len(C)}  direction {d:2d}/{len(R)}")
    return rival


def run(co):
    F, O, B, G = load(co); rows = []
    print(f"\n######## {co}")
    for k in sorted(F):
        if k < key("2014Q1") or F[k]["gm"] is None: continue
        r = forecasts(k, F, O, B, G)
        if r is None: print("no forecast", per(k)); continue
        f, d = r; rows.append(dict(k=k, p=per(k), a=F[k]["gm"], l=F[k - 1]["gm"], f=f, d=d))
        print(per(k), f"actual {100*F[k]['gm']:5.1f}", " ".join(f"{n[:9]} {100*v:5.1f}" for n, v in f.items()), f"| b {d['b']:.2f} (n {d['n']}) x {100*d['x']:5.1f} price {d['p']:.3f} age {d['lag']:.1f}")
    cnt = [r for r in rows if not key("2020Q1") <= r["k"] <= key("2023Q4")]
    h = table(cnt, "COUNTED (outside 2020 to 2023)")
    if not cnt: return rows
    table(cnt[-8:], "last 8 counted", h)
    table([r for r in cnt if r["k"] < key("2020Q1")], "to 2019", h)
    table([r for r in cnt if r["k"] > key("2023Q4")], "2024 on", h)
    seen = {"2026Q3"} if co == "vestas" else set()
    table([r for r in cnt if r["p"] not in seen and not (r["k"] >= key("2024Q1") and round(100 * r["a"], 1) in (4.7, 18.1))], "without seen quarters", h)
    table([r for r in cnt if r["k"] % 4 == 3], "fourth quarters", h)
    table([r for r in cnt if r["k"] % 4 == 3 and "guidance" in r["f"]], "fourth quarters against guidance", "guidance") if G else None
    table([r for r in rows if r not in cnt], "2020 to 2023 (information only)", h)
    m = lambda n, R: st.mean(abs(r["f"][n] - r["a"]) * 100 for r in R if n in r["f"])
    lo = [(m("main", [x for x in cnt if x is not r]), m(h, [x for x in cnt if x is not r]), r["p"]) for r in cnt]
    print("leave one out: main", min(lo)[0].__round__(2), "to", max(lo)[0].__round__(2), "; rival", round(min(x[1] for x in lo), 2), "to", round(max(x[1] for x in lo), 2), "; largest gap change", max(lo, key=lambda x: x[0] - x[1])[2], min(lo, key=lambda x: x[0] - x[1])[2])
    return rows


if __name__ == "__main__":
    run("vestas"); run("nordex")
