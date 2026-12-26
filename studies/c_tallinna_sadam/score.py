"""Scores the frozen forecast of Tallinna Sadam's Passenger harbours segment revenue. Nothing is fitted. Written before any figure was tabled.
Reads data/seg.csv (report,col,line,ytd: line = dues, pax, total; EUR thousand), data/kpi.csv (counts, each with its year-ago value from the same file), prints.csv (report dates)."""
import calendar, csv, datetime as dt, statistics as st, sys
day = dt.date.fromisoformat; rd = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
def back(q, n=1): i = int(q[:4]) * 4 + int(q[5]) - 1 - n; return f"{i // 4}Q{i % 4 + 1}"
W = 8                                                            # one cruise call counts as 8 ferry calls (price lists, see frozen_choices.json)
SEG = {(r["report"], r["col"], r["line"]): float(r["ytd"]) for r in rd("data/seg.csv")}
PR = {r["quarter"]: day(r["printed"]) for r in rd("prints.csv")}
K = {r["quarter"]: r for r in rd("data/kpi.csv")}
LINES = ("dues", "pax", "total")
def quarter(rep, col):
    """single quarter from one column of a report: year to date less the year to date of the report before"""
    if (rep, col, "total") not in SEG: return None
    v = {l: SEG[rep, col, l] for l in LINES}
    if rep[5] != "1":
        if (back(rep), col, "total") not in SEG: return None
        for l in LINES: v[l] -= SEG[back(rep), col, l]
    return v
def known(q, fd):
    """newest version of a past quarter in print before day fd: the comparative of the next year's report, else its own report"""
    for rep, col in ((back(q, -4), "year_ago"), (q, "own")):
        if rep in PR and PR[rep] < fd:
            v = quarter(rep, col)
            if v: return v
    return None
def fdate(q): return day(K[q]["made"]) + dt.timedelta(4) if q in K else None
def cnt(q, now=True, w=W, what="calls"):
    r = K[q]; s = "" if now else "_ya"
    return float(r["ferry" + s]) + w * float(r["cruise" + s]) if what == "calls" else float(r["pass" + s])
def plain(q, base, w=W, calls=True, pax=True):
    """year-ago dues x growth in calls + year-ago passenger fees x growth in passengers + other lines unchanged"""
    gc = cnt(q, True, w) / cnt(q, False, w) if calls else 1; gp = cnt(q, True, w, "p") / cnt(q, False, w, "p") if pax else 1
    return base["dues"] * gc + base["pax"] * gp + base["total"] - base["dues"] - base["pax"]
# ---------- published fees: change on the year earlier, share of the quarter in which it applies. 2019 and 2024: no older list found, taken as unchanged.
FERRY = {2025: (1, 1.0202, 1.0202, 1.0202), 2026: (1.0202, 1.0202, 1.0202, 1.0202), 2027: (1.0202, 1.02, 1.02, 1.02)}   # 1 April steps; 2025/2026 split of the printed 4.1% is even, unverified
CRUISE = {2025: .542 / .496, 2026: .561 / .542, 2027: .589 / .561}
def fee(q, base):
    y, i = int(q[:4]), int(q[5]) - 1; f = FERRY.get(y, (1,) * 4)[i]; c = CRUISE.get(y, 1); s = W * float(K[q]["cruise_ya"]) / cnt(q, False)
    return (base["dues"] * ((1 - s) * f + s * c) + base["pax"] * f + base["total"] - base["dues"] - base["pax"]) / base["total"]
def ndays(q): y, i = int(q[:4]), int(q[5]); return sum(calendar.monthrange(y, m)[1] for m in range(3 * i - 2, 3 * i + 1))

def forecasts(q):
    fd = fdate(q)
    if fd is None: return None
    T = lambda n: (known(back(q, n), fd) or {}).get("total")
    b, l, lb = known(back(q, 4), fd), T(1), known(back(q, 5), fd)
    if not b or not l or not lb or back(q) not in K: return None
    left = lambda **k: l / plain(back(q), lb, **k)
    f0 = plain(q, b); o = {"MAIN": f0 * left(), "S1_counts_x_published_fee": f0 * fee(q, b), "S2_half_leftover": f0 * (1 + (left() - 1) / 2)}
    gp = cnt(q, True, W, "p") / cnt(q, False, W, "p"); gpl = cnt(back(q), True, W, "p") / cnt(back(q), False, W, "p"); Y = b["total"]; G = l / lb["total"]
    o["S3_passengers_only_whole"] = Y * gp
    o["B_no_leftover"] = f0; o["B_passengers_whole_x_leftover"] = Y * gp * G / gpl
    o["B_calls_part_only"] = plain(q, b, pax=False) * left(pax=False); o["B_passenger_part_only"] = plain(q, b, calls=False) * left(calls=False)
    o["B_cruise_counts_as_one"] = plain(q, b, w=1) * left(w=1)
    # ---- rivals without the counts
    n = {"year_ago": Y, "year_ago_x_growth": Y * G, "year_ago_x_half_growth": Y * (1 + (G - 1) / 2), "last_quarter": l}
    def pooled(k):
        s = [(T(i), T(i + 4)) for i in range(1, k + 1)]; s = [x for x in s if None not in x]; return sum(x[0] for x in s) / sum(x[1] for x in s)
    for k in (2, 3, 4, 6): n[f"average_last_{k}_with_season"] = Y * pooled(k)      # = year ago x growth of the last k quarters together
    for k in (3, 4, 6): v = [T(i) for i in range(1, k + 1) if T(i)]; n[f"average_last_{k}"] = sum(v) / len(v)
    y2 = T(8); F = fee(q, b); D = ndays(q) / ndays(back(q, 4)); DG = D / (ndays(back(q)) / ndays(back(q, 5)))
    n["average_two_years"] = (Y + (y2 or Y)) / 2; n["average_two_years_x_growth"] = n["average_two_years"] * G; n["year_ago_x_own_growth_again"] = Y * Y / (y2 or Y)
    n["last_quarter_x_two_year_season"] = l * (Y / lb["total"] + (y2 / T(9) if y2 and T(9) else Y / lb["total"])) / 2
    n["year_ago_x_fee"] = Y * F; n["average_two_years_x_fee"] = n["average_two_years"] * F; n["year_ago_x_days"] = Y * D; n["year_ago_x_fee_x_days"] = Y * F * D; n["year_ago_x_growth_x_days"] = Y * G * DG
    n["average_last_4_with_season_x_days"] = Y * pooled(4) * D
    core = ["year_ago", "year_ago_x_growth", "average_last_4_with_season", "year_ago_x_fee", "average_two_years", "last_quarter_x_two_year_season", "last_quarter"]
    for i, x in enumerate(core):
        for z in core[i + 1:]: n[f"half_{x}+half_{z}"] = (n[x] + n[z]) / 2
    o.update({"r_" + k: v for k, v in n.items()}); o["_"] = fd; return o

B = ["B_no_leftover", "B_passengers_whole_x_leftover", "B_calls_part_only", "B_passenger_part_only", "B_cruise_counts_as_one", "S3_passengers_only_whole"]
COUNTED = [f"2019Q{i}" for i in (1, 2, 3, 4)] + [f"{y}Q{i}" for y in (2024, 2025) for i in (1, 2, 3, 4)] + [f"2026Q{i}" for i in (1, 2, 3)]
SEEN = {"2019Q1", "2025Q1", "2026Q3"}
if __name__ == "__main__":
    F, A = {}, {}
    for q in COUNTED:
        f, a = forecasts(q), quarter(q, "own")
        if f and a and f["_"] < PR[q]: F[q], A[q] = f, a["total"]
        else: print("cannot be scored:", q)
    allq = list(F); miss = lambda q, n: abs(F[q][n] / A[q] - 1) * 100
    avg = lambda ps, n: sum(miss(q, n) for q in ps) / len(ps); wins = lambda ps, a, b: sum(miss(q, a) < miss(q, b) for q in ps)
    RIV = [k for k in F[allq[0]] if k.startswith("r_")]
    rank = lambda ps, names: sorted((avg(ps, n), n) for n in names)
    def grade(ps, a, b):
        w, w8, x, z = wins(ps, a, b), wins(ps[-8:], a, b), avg(ps, a), avg(ps, b)
        if len(ps) < 12: return "too few"
        return "worth building" if w >= .7 * len(ps) and w8 >= 5 and x < z else "build with caution" if x <= .9 * z and w >= .5 * len(ps) else "skip"
    hard, hb = rank(allq, RIV)[0][1], rank(allq, B)[0][1]
    line = lambda ps, a, b: f"won {wins(ps, a, b)} of {len(ps)}, {avg(ps, a):.2f}% v {avg(ps, b):.2f}%, last 8: {wins(ps[-8:], a, b)}, {avg(ps[-8:], a):.2f}% v {avg(ps[-8:], b):.2f}% -> {grade(ps, a, b)}"
    print("rivals:", len(RIV), " counted quarters:", len(allq))
    print(f"GRADE A: MAIN v [{hard}]: {line(allq, 'MAIN', hard)}")
    print(f"GRADE B: MAIN v [{hb}]: {line(allq, 'MAIN', hb)}")
    print(f"best shorter form v hardest rival: {line(allq, hb, hard)}")
    for s in ("S1_counts_x_published_fee", "S2_half_leftover", "S3_passengers_only_whole"): print(f"side {s} v hardest rival: {line(allq, s, hard)}")
    print("\nsigned misses, %:  forecast day, results day, days | MAIN  no-leftover  passengers-only | hardest  year-ago  year-ago-x-growth")
    for q in allq: print(q, F[q]["_"], PR[q], (PR[q] - F[q]["_"]).days, *[f"{(F[q][n] / A[q] - 1) * 100:+6.1f}" for n in ("MAIN", "B_no_leftover", "S3_passengers_only_whole", hard, "r_year_ago", "r_year_ago_x_growth")], "partly seen" if q in SEEN else "")
    for name, ps in (("ALL", allq), ("last 8", allq[-8:]), ("2019", allq[:4]), ("2024 on", [q for q in allq if q > "2020"]), ("not seen before", [q for q in allq if q not in SEEN])):
        print(f"\n== {name}: {len(ps)}  MAIN {avg(ps, 'MAIN'):.2f}%")
        for x, n in rank(ps, RIV)[:45 if name == "ALL" else 5] + rank(ps, B + ["S1_counts_x_published_fee", "S2_half_leftover"]): print(f"   {n:75s} {x:5.2f}%  MAIN won {wins(ps, 'MAIN', n)}")
        print("   fixed hardest:", line(ps, "MAIN", hard))
    print("\nleave one out, rival picked again")
    for x in allq: ps = [q for q in allq if q != x]; h2 = rank(ps, RIV)[0][1]; print("  without", x, line(ps, "MAIN", h2), h2)
    w, w8 = wins(allq, "MAIN", hard), wins(allq[-8:], "MAIN", hard); print("one win flipped:", w - 1, "of", len(allq), "; last 8:", w8 - 1)
    with open("periods.csv", "w", newline="", encoding="utf-8") as h:
        c = csv.writer(h); c.writerow(["quarter", "forecast_date", "results_date", "lead_days", "main_miss_pct", "no_leftover_miss_pct", "hardest_miss_pct", "year_ago_miss_pct"])
        for q in allq: c.writerow([q, F[q]["_"], PR[q], (PR[q] - F[q]["_"]).days] + [round((F[q][n] / A[q] - 1) * 100, 1) for n in ("MAIN", "B_no_leftover", hard, "r_year_ago")])
