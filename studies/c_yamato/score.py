"""Scores the frozen forecast of Yamato's quarterly parcel delivery revenue. Nothing is fitted.
Local inputs (not published): data/counts.csv (month,product,count,notice_date), data/supplement.csv (one row per results
supplement and product). Quarters are calendar quarters; Yamato's year starts in April."""
import csv, datetime as dt, random, statistics as st, sys

def rd(f): return list(csv.DictReader(open(f, encoding="utf-8")))
D = dt.date.fromisoformat
def back(p, n): i = int(p[:4]) * 4 + int(p[5]) - 1 - n; return f"{i // 4}Q{i % 4 + 1}"
def fy(p): return int(p[:4]) + (p[5] != "1")                 # year ending March
def fq(p): return (int(p[5]) - 2) % 4 + 1                    # 1 = April to June
def fyq(y, k): return f"{y - 1}Q{k + 1}" if k < 4 else f"{y}Q1"
FAM, BOX, TOT = "family", "mailbox", "total"

# monthly counts
cnt, notice = {}, {}
for r in rd("data/counts.csv"):
    cnt[r["month"], r["product"]] = float(r["count"]); notice[r["month"]] = D(r["notice_date"])
def months(p): y, k = int(p[:4]), int(p[5]); return [f"{y}-{3 * k - 2 + i:02d}" for i in range(3)]
def V(p, g, n=3):
    m = months(p)[:n]
    if g == TOT: return sum(V(p, x, n) for x in (FAM, BOX)) if (m[0], BOX) in cnt else _s(m, TOT)
    return _s(m, g)
def _s(m, g): return sum(cnt[x, g] for x in m) if all((x, g) in cnt for x in m) else None
def fdate(p): return notice[months(p)[2]] + dt.timedelta(days=1)

# supplements: volume (thousand) and unit price, year to date, and the yearly forecast
S, rel, line = {}, {}, {}
for r in rd("data/supplement.csv"):
    S[r["period"], r["product"]] = r; rel[r["period"]] = D(r["release_date"])
    if r["yen_line_ytd"]: line[r["period"]] = float(r["yen_line_ytd"]) / 1000
STEP = {r["quarter"]: r for r in rd("steps.csv")}

def build(jitter=None):
    """quarter revenue (JPY bn) and price (yen) per product, from first-printed year-to-date volume x price"""
    ytd = {}
    for (p, g), r in S.items():
        if r["vol_ytd"] and r["price_ytd"]:
            u = float(r["price_ytd"]) + (jitter.uniform(-.5, .5) if jitter else 0)
            ytd[p, g] = (float(r["vol_ytd"]), float(r["vol_ytd"]) * u / 1e6)
    for p in {k[0] for k in ytd}:                            # total = sum of the two products where both are printed
        if (p, FAM) in ytd and (p, BOX) in ytd: ytd[p, TOT] = tuple(a + b for a, b in zip(ytd[p, FAM], ytd[p, BOX]))
    R, P = {}, {}
    for (p, g), (v, y) in ytd.items():
        if fq(p) > 1:
            b = ytd.get((back(p, 1), g))
            if not b: continue
            v, y = v - b[0], y - b[1]
        R[p, g] = y; P[p, g] = y * 1e6 / v
    return R, P, ytd

def L(p, base):
    x = 1.0
    for q, r in STEP.items():
        if p >= q: x *= 1 + .10 * (float(r["yen"]) / base if r["yen"] else float(r["percent"]) / 100)
    return x

def company(p, last, g, ytd):
    """(revenue growth, price growth) the company's yearly forecast implies for the quarters not yet reported"""
    r = S.get((last, g)); Y = fy(p)
    if not r or not r["fc_vol"] or not r["fc_price"]: return None
    prev = ytd.get((fyq(Y - 1, 4), g))
    if not prev: return None
    fv, fr = float(r["fc_vol"]), float(r["fc_vol"]) * float(r["fc_price"]) / 1e6
    if fq(p) == 1: a, b = (0, 0), (0, 0)
    else: a, b = ytd.get((last, g)), ytd.get((back(last, 4), g))
    if not a or not b: return None
    v1, r1, v0, r0 = fv - a[0], fr - a[1], prev[0] - b[0], prev[1] - b[1]
    return r1 / r0, (r1 / v1) / (r0 / v0)

def forecasts(p, R, P, ytd):
    if any(m not in notice for m in months(p)): return None
    fd = fdate(p); t1, t4, t5 = back(p, 1), back(p, 4), back(p, 5)
    if not all((x, TOT) in R for x in (t1, t4, t5)) or V(p, TOT) is None: return None
    if not rel[t1] < fd: return None
    two = all((x, g) in P for x in (t1, t4, t5) for g in (FAM, BOX)) and V(p, BOX) is not None
    G = [FAM, BOX] if two else [TOT]
    def step(g):
        if g == BOX: return 1.0
        b = P[t1, g]; return L(p, b) * L(t5, b) / (L(t4, b) * L(t1, b))
    def v2(g): return V(t4, g) * V(p, g, 2) / V(t4, g, 2) if V(t4, g) else None
    f = {}
    f["MAIN"] = sum(V(p, g) * P[t4, g] * P[t1, g] / P[t5, g] * step(g) for g in G) / 1e9
    f["S1"] = sum(V(p, g) * P[t4, g] * P[t1, g] / P[t5, g] for g in G) / 1e9
    if all(v2(g) for g in G): f["S2"] = sum(v2(g) * P[t4, g] * P[t1, g] / P[t5, g] * step(g) for g in G) / 1e9
    f["S3"] = V(p, TOT) * P[t4, TOT] * P[t1, TOT] / P[t5, TOT] * step(TOT) / 1e9
    f["last_quarter"] = R[t1, TOT]; f["year_ago"] = R[t4, TOT]
    f["year_ago_x_growth"] = R[t4, TOT] * R[t1, TOT] / R[t5, TOT]
    if (back(p, 8), TOT) in R: f["avg_two_years"] = (R[t4, TOT] + R[back(p, 8), TOT]) / 2
    f["year_ago_x_parcels"] = V(p, TOT) * P[t4, TOT] / 1e9
    f["counts_x_year_ago_price"] = sum(V(p, g) * P[t4, g] for g in G) / 1e9
    f["counts_x_last_price"] = sum(V(p, g) * P[t1, g] for g in G) / 1e9
    c = {g: company(p, t1, g, ytd) for g in (FAM, BOX, TOT)}
    if two and c[FAM] and c[BOX]:
        f["company_rest_of_year"] = sum(R[t4, g] * c[g][0] for g in (FAM, BOX))
        f["counts_x_company_price"] = sum(V(p, g) * P[t4, g] * c[g][1] for g in (FAM, BOX)) / 1e9
    elif c[TOT]:
        f["company_rest_of_year"] = R[t4, TOT] * c[TOT][0]
        f["counts_x_company_price"] = V(p, TOT) * P[t4, TOT] * c[TOT][1] / 1e9
    f["products"] = len(G)
    return f

VER = ["MAIN", "S1", "S2", "S3"]
RIV = ["last_quarter", "year_ago", "year_ago_x_growth", "avg_two_years", "year_ago_x_parcels", "counts_x_year_ago_price",
       "counts_x_last_price", "company_rest_of_year", "counts_x_company_price"]
def pand(p): return "2020" <= p[:4] <= "2023"

def run(jitter=None):
    R, P, ytd = build(jitter)
    F = {p: forecasts(p, R, P, ytd) for p in sorted({k[0] for k in R if k[1] == TOT})}
    return R, {p: f for p, f in F.items() if f}

def main():
    R, F = run()
    def miss(p, n, act=None): return abs(F[p][n] / (act or R[p, TOT]) - 1) * 100 if n in F[p] else None
    def avg(ps, n):
        v = [miss(p, n) for p in ps]; return sum(v) / len(v) if v and None not in v else None
    counted = [p for p in F if not pand(p)]
    hard = min((n for n in RIV if avg(counted, n) is not None), key=lambda n: avg(counted, n))
    print("counted quarters:", len(counted), " hardest simple forecast on them:", hard)
    print("rivals missing in some counted quarters:", {n: [p for p in counted if n not in F[p]] for n in RIV if avg(counted, n) is None})
    print("\nquarter reported(bn) products lead(days) | miss of", *VER, *RIV)
    with open("periods.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["period", "reported_jpy_bn", "count_notice", "results_date", "lead_days"] + VER + RIV)
        for p, f in F.items():
            ld = (rel[p] - notice[months(p)[2]]).days
            print(p, f"{R[p, TOT]:7.1f}", f["products"], ld, "|", *[f"{(f[n] / R[p, TOT] - 1) * 100:+6.2f}" if n in f else "     ." for n in VER + RIV])
            w.writerow([p, round(R[p, TOT], 1), notice[months(p)[2]], rel[p], ld] + [round(f[n], 1) if n in f else "" for n in VER + RIV])
    def table(name, ps):
        if not ps: return
        print(f"\n== {name}: {len(ps)} quarters, {ps[0]} to {ps[-1]}")
        for n in VER + RIV:
            ok = [p for p in ps if n in F[p]]
            if ok: print(f"  {n:26s} n={len(ok):2d} average miss {avg(ok, n):5.2f}%   MAIN there {avg(ok, 'MAIN'):5.2f}%, wins {sum(miss(p, 'MAIN') < miss(p, n) for p in ok)} of {len(ok)}")
        hs = [p for p in ps if hard in F[p]]
        for v in VER:
            vs = [p for p in hs if v in F[p]]
            if vs: print(f"  {v} against {hard}: won {sum(miss(p, v) < miss(p, hard) for p in vs)} of {len(vs)}, {avg(vs, v):.2f}% v {avg(vs, hard):.2f}%")
        best = min((n for n in RIV if avg(ps, n) is not None), key=lambda n: avg(ps, n))
        print(f"  smallest miss among rivals in this table: {best} {avg(ps, best):.2f}%, MAIN won {sum(miss(p, 'MAIN') < miss(p, best) for p in ps)} of {len(ps)}")
    table("ALL", list(F)); table("COUNTED (outside 2020 to 2023)", counted); table("last 8", counted[-8:])
    table("2014 to 2019", [p for p in counted if p < "2020"]); table("2024 on", [p for p in counted if p > "2023Q4"])
    table("2020 to 2023, not counted", [p for p in F if pand(p)])
    table("counted without 2026Q2 and 2026Q3 (partly seen)", [p for p in counted if p < "2026Q2"])
    for k in "1234": table(f"calendar quarter {k}", [p for p in counted if p[5] == k])
    print("\nleave one out: MAIN's miss / the hardest's, wins")
    for x in counted:
        ps = [p for p in counted if p != x]; print("  without", x, round(avg(ps, "MAIN") / avg(ps, hard), 2), sum(miss(p, "MAIN") < miss(p, hard) for p in ps), "of", len(ps))
    print("\nprinted yen line 'TA-Q-BIN' against volume x price (year to date, %):")
    _, _, ytd = build(); dev = {p: (v / ytd[p, TOT][1] - 1) * 100 for p, v in line.items() if (p, TOT) in ytd}
    print("  ", {p: round(v, 2) for p, v in sorted(dev.items())})
    act = {}
    for p in line:
        if fq(p) == 1: act[p] = line[p]
        elif back(p, 1) in line: act[p] = line[p] - line[back(p, 1)]
    ps = [p for p in counted if p in act]
    if ps:
        a, h = [miss(p, "MAIN", act[p]) for p in ps], [miss(p, hard, act[p]) for p in ps]
        print(f"  scored against the yen line, counted: MAIN won {sum(x < y for x, y in zip(a, h))} of {len(ps)}, {st.mean(a):.2f}% v {st.mean(h):.2f}%")
    rnd = random.Random(1); w, ratio = [], []
    for _ in range(2000):
        R2, F2 = run(rnd); m = [(abs(F2[p]["MAIN"] / R2[p, TOT] - 1), abs(F2[p][hard] / R2[p, TOT] - 1)) for p in counted if p in F2]
        w.append(sum(a < b for a, b in m)); ratio.append(sum(a for a, _ in m) / sum(b for _, b in m))
    q = lambda v, x: sorted(v)[int(x * len(v))]
    print(f"\nrounding redrawn 2,000 times: wins {q(w, .05)} to {q(w, .95)} (middle {st.median(w)}), miss ratio {q(ratio, .05):.2f} to {q(ratio, .95):.2f}")
    w = [sum(abs(F[p]["MAIN"] * (1 + rnd.gauss(0, .01)) / R[p, TOT] - 1) * 100 < miss(p, hard) for p in counted) for _ in range(5000)]
    print("with 1% random error: middle wins", st.median(w), "of", len(counted))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main()
