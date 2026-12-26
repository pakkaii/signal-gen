"""Scores the frozen forecast of Contact Energy's half-year EBITDAF. Nothing is fitted. Written before any figure was tabled.
Reads data/lines.csv (monthly table, local), ebitdaf.csv, guidance.csv, reports.csv, data/emi/price.csv.
Half names: 2025H1 = July to December 2024 (financial year 2025)."""
import csv, datetime as dt, random, statistics as st, sys
day = dt.date.fromisoformat; rd = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
yr = lambda p: int(p[:4]); H1 = lambda p: p.endswith("H1")
def back(p, n=1): i = yr(p) * 2 + (not H1(p)) - n; return f"{i // 2}H{i % 2 + 1}"
def tag(p): return "cont" if p >= "2019H2" else "total"        # bottled gas in the figure until it was sold

# ---------- the monthly table: dollar blocks, NZ$ m, of one cumulative column
def blocks(r):
    g = lambda k: float(r[k])
    if r["form"] == "old":                                       # (netback - cost of energy) x all retail sales
        R, W = g("netback") * g("sales"), -g("coe") * g("sales")
        N = g("own_gen") * (g("gwap") - g("unit_cost"))
    else:                                                        # the company's sheet "New operating segments"
        R = (g("netback") - g("energy_cost")) * g("sales")
        W = (g("contracted") + g("steam")) * g("net_rev") - g("output") * g("unit_cost") + (g("spot_sales") + g("acquired")) * g("gwap") - g("exposed") * g("lwap")
        N = g("output") * (g("gwap") - g("unit_cost"))
    return {"R": R / 1000, "W": W / 1000, "S": (R + W) / 1000, "N": N / 1000, "gen": g("own_gen")}
L = {(r["half_end"], r["span"], r["col"]): r for r in rd("data/lines.csv")}
def table(p, col):
    """the half, from the December report (6 months) or the June report less the December report; col: own or year_ago"""
    a = L.get((f"{yr(p)}H1", "6", col))
    if a is None: return None
    A = blocks(a)
    if H1(p): return A
    b = L.get((f"{yr(p)}H2", "12", col))
    if b is None: return None
    B = blocks(b); return {k: B[k] - A[k] for k in A}

# ---------- reported figures
E = rd("ebitdaf.csv")                                            # period (1H25 as 2025H1, or 2025FY), printed, value, tag, kind
def known(per, fd, t):
    c = [r for r in E if r["period"] == per and r["tag"] in (t, "both") and day(r["printed"]) < fd]
    return float(max(c, key=lambda r: r["printed"])["value_nzd_m"]) if c else None
def half(p, fd):
    """a past half as an investor would have it on day fd: newest print, on the basis of the half being forecast"""
    def one(t):
        a = known(f"{yr(p)}H1", fd, t)
        if H1(p) or a is None: return a
        b = known(f"{yr(p)}FY", fd, t); return None if b is None else b - a
    return one
def past(p, fd, t):
    v = half(p, fd)(t); return v if v is not None else half(p, fd)("total")
def firsts(per, t):
    c = [r for r in E if r["period"] == per and r["kind"] == "first print" and r["tag"] in (t, "both")]
    return (day(c[0]["printed"]), float(c[0]["value_nzd_m"])) if c else None
def actual(p):
    a = firsts(f"{yr(p)}H1", tag(p))
    if H1(p) or a is None: return a
    b = firsts(f"{yr(p)}FY", tag(p)); return (b[0], b[1] - a[1]) if b else None

REP = {r["half"]: r for r in rd("reports.csv")}
def fdate(p): return day(REP[p]["saved"]) + dt.timedelta(4) if p in REP else None     # four days allow for a weekend before posting

# ---------- published power price (Electricity Authority, all-New-Zealand monthly average)
PR = {}
for l in open("data/emi/price.csv", encoding="utf-8-sig"):
    x = l.strip().split(",")
    if len(x) == 5 and x[2] == "NZ": PR[(int(x[0][6:]), int(x[0][3:5]))] = float(x[4])
def price(p):
    m = [(yr(p) - 1, k) for k in range(7, 13)] if H1(p) else [(yr(p), k) for k in range(1, 7)]
    return sum(PR[k] for k in m) / 6 if all(k in PR for k in m) else None

# ---------- the company's outlook
G = rd("guidance.csv")                                           # year, printed, low, mid, high, norm_h1
def guide(y, fd, first=False):
    c = sorted((r for r in G if int(r["year"]) == y and day(r["printed"]) < fd), key=lambda r: r["printed"])
    return (c[0] if first else c[-1]) if c else None
F0 = lambda r, k: float(r[k]) if r and r.get(k) not in (None, "") else None

def forecasts(p):
    fd = fdate(p)
    if fd is None: return None
    t = tag(p); m = lambda q: past(q, fd, t)
    s, sy = table(p, "own"), table(p, "year_ago"); ya, last = back(p, 2), back(p)
    if s is None or sy is None or m(ya) is None: return None
    o = {"MAIN": s["S"] + m(ya) - sy["S"], "S3_plain_sum": s["S"], "S2_ratio": s["S"] * m(ya) / sy["S"]}
    sl = table(last, "own")
    if sl and m(last): o["S1_last_half_gap"] = s["S"] + m(last) - sl["S"]
    o["B_retail_part_only"] = m(ya) + s["R"] - sy["R"]; o["B_wholesale_part_only"] = m(ya) + s["W"] - sy["W"]; o["B_generation_margin_only"] = m(ya) + s["N"] - sy["N"]
    Y, LH = m(ya), m(last); ly, y2, by = m(back(last, 2)), m(back(p, 4)), m(back(p, 3))
    n = {"year_ago": Y, "last_half": LH}
    if LH and ly: n["year_ago_x_growth"] = Y * LH / ly; n["year_ago_x_half_growth"] = Y * (1 + (LH / ly - 1) / 2)
    if y2: n["avg_two_years"] = (Y + y2) / 2
    if LH: n["avg_year_ago_last_half"] = (Y + LH) / 2
    if LH and by: n["last_half_x_season"] = LH * Y / by
    if "year_ago_x_growth" in n and y2: n["avg_two_years_x_growth"] = n["avg_two_years"] * LH / ly
    v = s["gen"] / sy["gen"]; q = price(p) / price(ya) if price(p) and price(ya) else None
    n["year_ago_x_output"] = Y * v
    if q: n["year_ago_x_price"] = Y * q; n["year_ago_x_output_x_price"] = Y * v * q; n["year_ago_x_half_price"] = Y * (1 + (q - 1) / 2)
    if LH and price(p) and price(last): n["last_half_x_price"] = LH * price(p) / price(last)
    n = {k: x for k, x in n.items() if x is not None}
    # guidance, every reading
    y = yr(p); g = guide(y, fd); g1 = guide(y, fd, True); r = {}
    if g:
        fy = m(f"{y - 1}H1") + m(f"{y - 1}H2") if m(f"{y - 1}H1") and m(f"{y - 1}H2") else None
        h1 = None if H1(p) else m(f"{y}H1")
        def rest(x): return x * Y / fy if H1(p) else x - h1
        mid = F0(g, "mid")
        r["g_mid"] = rest(mid); r["g_low"] = rest(F0(g, "low") or mid); r["g_high"] = rest(F0(g, "high") or mid); r["g_first"] = rest(F0(g1, "mid"))
        r["g_share"] = mid * Y / fy; r["g_half"] = mid / 2 if H1(p) else mid - h1
        pg = guide(y - 1, fd - dt.timedelta(365)); beat = fy / F0(pg, "mid") if pg and fy else 1
        r["g_beat"] = rest(mid * beat); r["g_share_beat"] = mid * beat * Y / fy
        nh = F0(g, "norm_h1"); pn = F0(guide(y - 1, fd), "norm_h1"); pm = F0(guide(y - 1, fd), "mid")
        r["g_normal"] = (mid - nh if nh else rest(mid)) if not H1(p) else (mid * pn / pm if pn and pm else rest(mid))
    o.update({"r_" + k: x for k, x in n.items()})
    for k in ("g_mid", "g_low", "g_high", "g_first", "g_share", "g_half", "g_beat", "g_share_beat", "g_normal"):
        if g: o["x_" + k] = r[k]
        for f, x in n.items(): o[f"r_{k}|{f}"] = r[k] if g else x
        for f in ("year_ago", "year_ago_x_growth"):
            if f in n: o[f"r_avg({k},{f})|{f}"] = (r[k] + n[f]) / 2 if g else n[f]
    o["_"] = fd; return o

B = ["S3_plain_sum", "S2_ratio", "S1_last_half_gap", "B_retail_part_only", "B_wholesale_part_only", "B_generation_margin_only"]
ends = lambda p: yr(p) - H1(p)
SEEN = {"2024H2", "2025H1", "2025H2", "2026H1", "2026H2"}        # partly seen: the checker's note quotes yearly figures and rough misses
if __name__ == "__main__":
    F, A = {}, {}
    for p in [f"{y}H{h}" for y in range(2016, 2027) for h in (1, 2)]:
        f, a = forecasts(p), actual(p)
        if f and a: F[p], A[p] = f, a
    miss = lambda p, n: abs(F[p][n] / A[p][1] - 1) * 100
    allout = [p for p in F if not 2020 <= ends(p) <= 2023]; pand = [p for p in F if p not in allout]
    avg = lambda ps, n: sum(miss(p, n) for p in ps) / len(ps) if ps and all(n in F[p] for p in ps) else None
    RIV = sorted({k for p in allout for k in F[p] if k.startswith("r_")})
    def rank(ps, names): return sorted((avg(ps, n), n) for n in names if avg(ps, n) is not None)
    def wins(ps, a, b): return sum(miss(p, a) < miss(p, b) for p in ps)
    def grade(ps, a, b):
        w, w8 = wins(ps, a, b), wins(ps[-8:], a, b); x, z = avg(ps, a), avg(ps, b)
        if len(ps) < 12: return "too few"
        return "worth building" if w >= .7 * len(ps) and w8 >= 5 and x < z else "build with caution" if x <= .9 * z and w >= .5 * len(ps) else "skip"
    print("counted halves:", len(allout), allout)
    hard = rank(allout, RIV)[0][1]; hb = rank(allout, B)[0][1]
    print(f"GRADE A: MAIN v hardest without the signal [{hard}]: won {wins(allout, 'MAIN', hard)} of {len(allout)}, {avg(allout, 'MAIN'):.2f}% v {avg(allout, hard):.2f}%, last 8 {wins(allout[-8:], 'MAIN', hard)} -> {grade(allout, 'MAIN', hard)}")
    print(f"GRADE B: MAIN v hardest shorter form [{hb}]: won {wins(allout, 'MAIN', hb)}, {avg(allout, 'MAIN'):.2f}% v {avg(allout, hb):.2f}%, last 8 {wins(allout[-8:], 'MAIN', hb)} -> {grade(allout, 'MAIN', hb)}")
    print("best shorter form v hardest without the signal:", f"{wins(allout, hb, hard)} won, {avg(allout, hb):.2f}% -> {grade(allout, hb, hard)}")
    print("\nhalf    actual  forecast on  results     days    MAIN  plain  ratio  lastgap | hardest  year ago")
    for p, f in F.items():
        e = lambda n: f"{(f[n] / A[p][1] - 1) * 100:+6.1f}" if n in f else "   n/a"
        print(p, f"{A[p][1]:7.0f}  {f['_']}   {A[p][0]}  {(A[p][0] - f['_']).days:3d}   ", e("MAIN"), e("S3_plain_sum"), e("S2_ratio"), e("S1_last_half_gap"), "|", e(hard), e("r_year_ago"), "" if p in allout else "  not counted")
    def show(name, ps, k=8):
        if not ps: return
        print(f"\n== {name}: {len(ps)}   MAIN {avg(ps, 'MAIN'):.2f}%")
        for x, n in rank(ps, RIV)[:k] + [(avg(ps, n), n) for n in ["r_" + z for z in ("year_ago", "last_half", "year_ago_x_growth", "avg_two_years", "avg_year_ago_last_half", "last_half_x_season", "year_ago_x_output", "year_ago_x_price")] + B if avg(ps, n) is not None]:
            print(f"   {n:52s} {x:6.2f}%  MAIN won {wins(ps, 'MAIN', n)}")
        print(f"   fixed hardest {hard}: MAIN won {wins(ps, 'MAIN', hard)} of {len(ps)}, rival {avg(ps, hard) or 0:.2f}%")
    show("COUNTED", allout, 15); show("last 8", allout[-8:]); show("to 2019", [p for p in allout if p < "2021"]); show("2024 on", [p for p in allout if p > "2024H1"])
    show("without halves partly seen beforehand", [p for p in allout if p not in SEEN]); show("2020 to 2023, not counted", pand); show("all", list(F))
    print("\nguidance readings on the guided halves:")
    gp = [p for p in allout if "x_g_mid" in F[p]]
    for k in sorted({k for p in gp for k in F[p] if k.startswith("x_")}): print(f"   {k:16s} {avg(gp, k):6.2f}%  MAIN {avg(gp, 'MAIN'):.2f}%, won {wins(gp, 'MAIN', k)} of {len(gp)}")
    print("\nleave one out (rival fixed / picked again): MAIN miss, rival miss, wins, grade")
    for x in allout:
        ps = [p for p in allout if p != x]; h2 = rank(ps, RIV)[0][1]
        print("  without", x, f"{avg(ps, 'MAIN'):.2f}% {avg(ps, hard):.2f}% {wins(ps, 'MAIN', hard)} {grade(ps, 'MAIN', hard)} / {avg(ps, h2):.2f}% {wins(ps, 'MAIN', h2)} {grade(ps, 'MAIN', h2)}")
    w, w8 = wins(allout, "MAIN", hard), wins(allout[-8:], "MAIN", hard); print("one win flipped:", w - 1, "of", len(allout), "still 70%:", w - 1 >= .7 * len(allout), " last 8:", w8 - 1)
    random.seed(1); v = [sum(abs(F[p]["MAIN"] * (1 + random.gauss(0, .01)) / A[p][1] - 1) * 100 < miss(p, hard) for p in allout) for _ in range(5000)]
    print("with 1% random error: middle wins", st.median(v))
    with open("periods.csv", "w", newline="", encoding="utf-8") as h:
        c = csv.writer(h); c.writerow(["half", "reported_nzd_m", "forecast_date", "results_date", "lead_days", "counted", "main_miss_pct", "plain_sum_miss_pct", "hardest_miss_pct", "year_ago_miss_pct"])
        for p, f in F.items(): c.writerow([p, round(A[p][1], 1), f["_"], A[p][0], (A[p][0] - f["_"]).days, "yes" if p in allout else "no"] + [round((f[n] / A[p][1] - 1) * 100, 1) if n in f else "" for n in ("MAIN", "S3_plain_sum", hard, "r_year_ago")])
