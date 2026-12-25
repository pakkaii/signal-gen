"""Scores the frozen forecast of ENAV's quarterly en-route revenue. Reads data/su_monthly.xlsx, rates.csv,
revenue.csv, guidance.csv, early_traffic.csv. Nothing is fitted."""
import csv, datetime as dt, random, statistics as st
import openpyxl

MONTHS = "January February March April May June July August September October November December".split()
def rd(f): return list(csv.DictReader(open(f, encoding="utf-8")))
su = {}
for y, m, z, v, *_ in openpyxl.load_workbook("data/su_monthly.xlsx", read_only=True)["Data"].iter_rows(min_row=2, values_only=True):
    if z == "Italy": su[int(y), MONTHS.index(m) + 1] = float(v)
rate = {int(r["year"]): float(r["unit_rate_eur"]) for r in rd("rates.csv")}
plan = {int(r["year"]): float(r["planned_service_units"]) for r in rd("rates.csv")}

def q(p): return int(p[:4]), int(p[5])
def lab(y, k): return f"{y}Q{k}"
def back(p, n):
    y, k = q(p); i = y * 4 + k - 1 - n; return lab(i // 4, i % 4 + 1)
def months(p): y, k = q(p); return [(y, 3 * k - 2 + i) for i in range(3)]
def units(p, n=3):
    m = months(p)[:n]; return sum(su[x] for x in m) if all(x in su for x in m) else None
def fdate(p): y, k = q(p); return dt.date(y + (k == 4), 1 if k == 4 else 3 * k + 1, 25)

ytd, rel = {}, {}
for r in rd("revenue.csv"):
    if r["kind"] == "first print": ytd[r["period"]] = float(r["ytd_eur_m"]); rel[r["period"]] = dt.date.fromisoformat(r["release_date"])
rev = {}
for p, v in ytd.items():
    y, k = q(p)
    if k == 1: rev[p] = v
    elif lab(y, k - 1) in ytd: rev[p] = v - ytd[lab(y, k - 1)]
ratio = {p: v * 1e6 / (units(p) * rate[q(p)[0]]) for p, v in rev.items() if units(p)}

def dated(f, p, need_year=True):
    """latest company number for this period's year (or quarter) printed before the forecast date"""
    c = [r for r in rd(f) if r["applies_to"] == (p[:4] if need_year else p) and dt.date.fromisoformat(r["printed"]) < fdate(p)]
    return float(max(c, key=lambda r: r["printed"])["growth_pct"]) / 100 if c else None

def forecasts(p):
    y, k = q(p); fd = fdate(p); ya = back(p, 4)
    known = [x for x in rev if rel[x] < fd and x < p]
    if not known: return None
    last = max(known); out = {"last": last}
    U = units(p)
    if U: out["MAIN"] = U * rate[y] * ratio[last] / 1e6
    get = lambda x: rev[x] if x in known else None
    if get(ya):
        dr = rate[y] / rate[y - 1]; a = rev[ya]
        out["S1"] = U * rate[y] * ratio[ya] / 1e6
        if get(back(last, 4)): out["S2"] = out["S1"] * ratio[last] / ratio[back(last, 4)]
        out["S3"] = units(ya) * units(p, 2) / units(ya, 2) * rate[y] * ratio[last] / 1e6
        out["year_ago"] = a
        if get(back(last, 4)): out["year_ago_x_growth"] = a * rev[last] / rev[back(last, 4)]
        if get(back(p, 8)): out["avg_two_years"] = (a + rev[back(p, 8)]) / 2
        out["price_only"] = a * dr
        out["price_x_last_traffic"] = a * dr * units(last) / units(back(last, 4))
        full = sum(su[y - 1, m] for m in range(1, 13))
        out["price_x_plan"] = a * dr * plan[y] / full
        g = dated("guidance.csv", p)
        if g is not None:
            out["price_x_guidance"] = a * dr * (1 + g)
            done = [lab(y, j) for j in range(1, k)]
            rest = full - sum(units(back(x, 4)) for x in done)
            out["price_x_guidance_rest"] = a * dr * (full * (1 + g) - sum(units(x) for x in done)) / rest
        e = dated("early_traffic.csv", p, False)
        if e is not None: out["price_x_company_early_traffic"] = a * dr * (1 + e)
    out["last_quarter"] = rev[last]
    return out

RIV = ["last_quarter", "year_ago", "year_ago_x_growth", "avg_two_years", "price_only", "price_x_last_traffic", "price_x_plan"]
CO = ["price_x_guidance", "price_x_guidance_rest", "price_x_company_early_traffic"]
F = {p: forecasts(p) for p in sorted(rev)}
F = {p: f for p, f in F.items() if f}
miss = lambda p, n: abs(F[p][n] / rev[p] - 1) * 100 if n in F[p] else None
counted = [p for p in F if p >= "2024Q1"]; pand = [p for p in F if "2020Q1" <= p <= "2023Q4"]
def avg(ps, n):
    v = [miss(p, n) for p in ps]; return sum(v) / len(v) if v and None not in v else None

def table(name, ps, hard):
    if not ps: return
    print(f"\n== {name}: {len(ps)} quarters, {ps[0]} to {ps[-1]}")
    for n in ["MAIN", "S1", "S2", "S3"] + RIV + CO:
        ok = [p for p in ps if n in F[p]]
        if ok: print(f"  {n:32s} n={len(ok):2d}  average miss {avg(ok, n):5.2f}%   MAIN on the same quarters {avg(ok, 'MAIN'):5.2f}%, wins {sum(miss(p,'MAIN') < miss(p,n) for p in ok)} of {len(ok)}")
    hs = [p for p in ps if hard in F[p]]
    for v in ["MAIN", "S1", "S2", "S3"]:
        vs = [p for p in hs if v in F[p]]
        print(f"  {v} against {hard}: won {sum(miss(p, v) < miss(p, hard) for p in vs)} of {len(vs)}, {avg(vs, v):.2f}% v {avg(vs, hard):.2f}%")
    def co(p): c = [miss(p, n) for n in CO if n in F[p]]; return min(c) if c else miss(p, hard)
    print(f"  company numbers put in (the closer one): MAIN won {sum(miss(p,'MAIN') < co(p) for p in hs)} of {len(hs)}, {avg(hs,'MAIN'):.2f}% v {sum(map(co, hs))/len(hs):.2f}%")

if __name__ == "__main__":
    print("ratio of revenue to service units x rate:", {p: round(v, 4) for p, v in sorted(ratio.items())})
    hard = min((n for n in RIV if avg(counted, n) is not None), key=lambda n: avg(counted, n))
    print("hardest simple forecast on the counted quarters:", hard)
    print("\nquarter  reported " + " ".join(f"{n[:14]:>14s}" for n in ["MAIN", "S1", "S2", "S3"] + RIV + CO) + "   lead(days)")
    with open("periods.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["period", "reported_eur_m", "service_units", "unit_rate", "ratio_from", "forecast_date", "release_date", "lead_days", "MAIN", "S1", "S2", "S3"] + RIV + CO)
        for p in F:
            f = F[p]; ld = (rel[p] - fdate(p)).days
            print(p, f"{rev[p]:9.1f}", " ".join(f"{(f[n]/rev[p]-1)*100:+13.2f}%" if n in f else " " * 14 for n in ["MAIN", "S1", "S2", "S3"] + RIV + CO), ld)
            w.writerow([p, round(rev[p], 1), round(units(p)), rate[q(p)[0]], f["last"], fdate(p), rel[p], ld] + [round(f[n], 1) if n in f else "" for n in ["MAIN", "S1", "S2", "S3"] + RIV + CO])
    table("COUNTED (2024 on)", counted, hard)
    table("last 8", counted[-8:], hard)
    table("2020 to 2023, not counted", pand, hard)
    table("without Q3 2026 (partly seen)", [p for p in counted if p != "2026Q3"], hard)
    for k in "1234": table(f"quarter {k} of the year", [p for p in counted if p[5] == k], hard)
    print("\nleave one out: ratio of MAIN's miss to the hardest's")
    for x in counted:
        ps = [p for p in counted if p != x]; print("  without", x, round(avg(ps, "MAIN") / avg(ps, hard), 2), "wins", sum(miss(p, "MAIN") < miss(p, hard) for p in ps), "of", len(ps))
    random.seed(1); w = []
    for _ in range(5000): w.append(sum(abs(F[p]["MAIN"] * (1 + random.gauss(0, .01)) / rev[p] - 1) * 100 < miss(p, hard) for p in counted))
    print("with 1% random error: middle wins", st.median(w), " share of trials with 70% or more won", round(sum(x >= .7 * len(counted) for x in w) / len(w), 2))
