"""Scores the frozen forecasts. Inputs: data/by_country.csv (make_signal.py), figures.csv, rod_share.csv, print_dates.csv.
Run: python -I -X utf8 score.py"""
import csv, math, statistics as st, sys
sys.path[:0] = []


def month_rate(c, y, m):      # same table as make_signal.py, loaded by path (isolated mode)
    return MS.month_rate(c, y, m)


import importlib.util, os
_s = importlib.util.spec_from_file_location("ms", os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_signal.py"))
MS = importlib.util.module_from_spec(_s); _s.loader.exec_module(MS)

SIG = {}
for r in csv.DictReader(open("data/by_country.csv", encoding="utf8")):
    y, m = int(r["year"]), int(r["month"])
    v = float(r["value"]) * (1 + month_rate(r["country"], y, m))
    d = SIG.setdefault((r["product"], r["vintage"], y * 12 + m - 1), {})
    a = d.setdefault(r["country"], [0, 0]); a[0] += v; a[1] += float(r["tonnes"])


def group(prod, weights, inprint):
    """weights: {month index: weight}. inprint: function month -> vintage or None. Returns {country: [value, tonnes]}"""
    out = {}
    for mi, w in weights.items():
        while inprint(mi) is None: mi -= 1
        for c, (v, t) in SIG[(prod, inprint(mi), mi)].items():
            a = out.setdefault(c, [0, 0]); a[0] += w * v; a[1] += w * t
    return out


def pooled(g):
    return {"ALL": [sum(x[0] for x in g.values()), sum(x[1] for x in g.values())]}


def index(prod, new, old, inprint):
    a, b = group(prod, new, inprint), group(prod, old, inprint)
    if "ALL" in a or "ALL" in b: a, b = pooled(a), pooled(b)      # amendment 1: a month without country table
    C = [c for c in a if c in b and a[c][1] >= 500 and b[c][1] >= 500]
    va, vb = sum(a[c][0] for c in C), sum(b[c][0] for c in C)
    s = sum((a[c][0] / va + b[c][0] / vb) / 2 * math.log((a[c][0] / a[c][1]) / (b[c][0] / b[c][1])) for c in C)
    return math.exp(s)


def bought(first, S):
    """months in which rod used in months first..first+2 was bought, with a stock of S months"""
    w = {}
    for j in range(3):
        x = first + j - S; lo = math.floor(x); f = x - lo
        w[lo] = w.get(lo, 0) + 1 - f
        if f > 0: w[lo + 1] = w.get(lo + 1, 0) + f
    return w


def load():
    F = {}
    for r in csv.DictReader(open("figures.csv", encoding="utf8")):
        y, q = map(int, r["period"].split("Q"))
        F[y * 4 + q - 1] = dict(period=r["period"], sales=float(r["net_sales"]), gp=float(r["gross_profit"]), stock=float(r["inventory"]), release=r["release_date"])
    R = [(r["filed"], 10 * float(r["effect_of_10pct_musd"]) / (float(r["cost_of_sales_musd"]))) for r in csv.DictReader(open("rod_share.csv", encoding="utf8"))]
    PD = {int(r["month"][:4]) * 12 + int(r["month"][5:]) - 1: r["prelim_release"] for r in csv.DictReader(open("print_dates.csv", encoding="utf8"))}
    for k, f in F.items():
        f["m"] = f["gp"] / f["sales"]; f["cogs"] = f["sales"] - f["gp"]
    return F, sorted(R), PD


def forecasts(k, F, R, PD, lag=None, use_drawn=True):
    """k = calendar year*4 + quarter-1. Everything used here was in print on the last day of quarter k."""
    y, q = divmod(k, 4); first = y * 12 + q * 3; end = f"{y}-{q*3+3:02d}-{[31,30,30,31][q]}"
    mid = first + 1
    mid_ok = PD.get(mid, "") != "" and PD[mid] <= end
    late1 = PD.get(first, "")          # filled only where the final of month 1 is known to be late
    def inprint(mi):
        if mi > mid: return None
        if mi == mid: return "prelim" if mid_ok else None
        if mi == first and late1.startswith("late"): return None
        return "final"
    share = [s for d, s in R if d <= end]
    info = not share
    rho = share[-1] if share else R[0][1]
    S = lambda e: F[e]["stock"] / (F[e]["cogs"] / 3)      # months of stock at the end of quarter e
    now = {first: 1, mid: 1} if mid_ok else {first: 1}
    def base(b, delay=True):
        m0 = F[b]["m"]; rod = rho * (1 - m0); oth = (1 - rho) * (1 - m0)
        by, bq = divmod(b, 4); bf = by * 12 + bq * 3
        old = {bf: 1, bf + 1: 1, bf + 2: 1}
        g = index("rod", now, old, inprint)
        sa, sb = (S(k - 1), S(b - 1)) if delay else (0, 0)
        if lag is not None and delay: sa, sb = max(0, sa - lag), max(0, sb - lag)
        kc = index("rod", bought(first, sa), bought(bf, sb), inprint)
        w = index("wire", now, old, inprint)
        return m0, rod, oth, g, kc, w, sa
    m0, rod, oth, g, kc, w, s = base(k - 1)
    f = {"main": 1 - (rod * kc + oth) / (1 + rod * (g - 1)),
         "S1_price_held": 1 - (rod * kc + oth),
         "S2_drawn_wire": 1 - (rod * kc + oth) / w}
    if k - 5 in F:
        a = base(k - 4); f["S3_year_ago_base"] = 1 - (a[1] * a[4] + a[2]) / (1 + a[1] * (a[3] - 1))
    z = base(k - 1, False)
    f["main_no_delay"] = 1 - (rod * z[4] + oth) / (1 + rod * (g - 1))
    f["last"] = m0
    if k - 4 in F: f["year_ago"] = F[k - 4]["m"]
    f["last_plus_change"] = 2 * m0 - F[k - 2]["m"]
    if k - 8 in F: f["avg_two_years"] = (F[k - 4]["m"] + F[k - 8]["m"]) / 2
    f["obvious_cost_now"] = 1 - (rod * g + oth)
    f["obvious_price_now"] = 1 - (1 - m0) / (1 + rod * (g - 1))
    return f, dict(rho=rho, S=s, rod_now=g, rod_bought=kc, wire=w, info=info, mid_ok=mid_ok)


SIMPLE = ["last", "year_ago", "last_plus_change", "avg_two_years", "obvious_cost_now", "obvious_price_now"]
OURS = ["main", "S1_price_held", "S2_drawn_wire", "S3_year_ago_base", "main_no_delay"]


def table(rows, title, rival=None):
    if not rows: return
    miss = lambda n: st.mean(abs(r["f"][n] - r["a"]) * 100 for r in rows)
    h = rival or min(SIMPLE, key=miss)
    print(f"\n{title}: {len(rows)} quarters; hardest simple forecast: {h} ({miss(h):.2f} points)")
    for n in OURS + SIMPLE:
        won = sum(abs(r["f"][n] - r["a"]) < abs(r["f"][h] - r["a"]) for r in rows)
        d = sum((r["f"][n] - r["l"]) * (r["a"] - r["l"]) > 0 for r in rows)
        print(f"  {n:18s} miss {miss(n):5.2f}  won {won:2d}/{len(rows)}  direction right {d:2d}/{len(rows)}")
    return h


def main():
    F, R, PD = load(); rows = []
    for k in sorted(F):
        if k - 2 not in F: continue
        try: f, i = forecasts(k, F, R, PD)
        except KeyError as e: print("no signal for", F[k]["period"], e); continue
        if any(n not in f for n in SIMPLE + OURS): continue
        rows.append(dict(p=F[k]["period"], k=k, f=f, i=i, a=F[k]["m"], l=F[k - 1]["m"]))
    print("period  actual | main  S1  S2  S3 nodelay | last yr_ago last+ch avg2 cost_now price_now | rodshare stock rod_now rod_bought wire mid")
    for r in rows:
        i = r["i"]
        print(r["p"], f"{r['a']*100:5.1f} |", " ".join(f"{r['f'][n]*100:5.1f}" for n in OURS), "|", " ".join(f"{r['f'][n]*100:5.1f}" for n in SIMPLE),
              f"| {i['rho']:.2f} {i['S']:.1f} {i['rod_now']:.3f} {i['rod_bought']:.3f} {i['wire']:.3f} {'y' if i['mid_ok'] else 'n'}{' info' if i['info'] else ''}")
    crisis = lambda r: 2020 <= r["k"] // 4 <= 2023
    seen = {"2024Q4", "2025Q1", "2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2"}
    main_set = [r for r in rows if not r["i"]["info"]]
    C = [r for r in main_set if not crisis(r)]
    h = table(C, "COUNTED (outside 2020-2023)")
    table(C[-8:], "Last 8 counted", h); table(C[-8:], "Last 8 counted, own hardest")
    table(main_set, "All, 2020-2023 included", h)
    table([r for r in main_set if crisis(r)], "2020-2023 only", h)
    table([r for r in C if r["k"] // 4 < 2020], "To 2019", h); table([r for r in C if r["k"] // 4 > 2023], "2024 on", h)
    table([r for r in C if r["p"] not in seen], "Without the seven seen quarters", h)
    table([r for r in C if r["p"] != "2024Q4"], "Without Oct-Dec 2024 (purchases)", h)
    table([r for r in rows if r["i"]["info"]], "INFORMATION ONLY: before Oct 2015, rod share with hindsight")


if __name__ == "__main__":
    main()
