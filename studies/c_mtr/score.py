"""Scores the frozen forecast of MTR's half-year Hong Kong Transport Operations revenue. Reads data/patronage_export.bin (monthly passengers),
fares.csv, timing.csv, revenue.csv. Nothing is fitted. Rules: frozen_choices.json.
Output with forecasts goes to periods.csv and out_first.txt, both local (a forecast is a passenger count times a published fare); public.txt holds misses and scores only."""
import csv, datetime as dt, re, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
rd = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
SV = ["domestic", "airport", "cross", "lightrail_bus", "hsr"]
pax = {}
for r in csv.reader(open("data/patronage_export.bin", encoding="utf-8-sig")):
    if r and re.match(r"[A-Z][a-z]+ \d{4}$", r[0]):
        m, y = r[0].split(); n = lambda s: 0.0 if s.strip() in ("-", "") else float(s.replace(",", ""))
        pax[int(y), MON.index(m[:3]) + 1] = dict(zip(SV, (n(r[1]), n(r[3]), n(r[5]), n(r[7]), n(r[9]))))

def hy(h): return int(h[:4]), int(h[5])
def back(h, n): y, k = hy(h); i = 2 * y + k - 1 - n; return f"{i // 2}H{i % 2 + 1}"
def months(h): y, k = hy(h); return [(y, m) for m in (range(1, 7) if k == 1 else range(7, 13))]
def fdate(h): y, k = hy(h); return dt.date(y, 7, 31) if k == 1 else dt.date(y + 1, 2, 20)
N = {r["half"]: int(r["months_used"]) for r in rd("timing.csv")}      # months of the half in print on the forecast date
def pass_(h, s, n=6):
    """passengers in the half, thousands; months not in print = same month a year ago x growth of the months in hand"""
    M = months(h); have, miss = M[:n], M[n:]; a = sum(pax[m][s] for m in have)
    if not miss: return a
    b = sum(pax[y - 1, m][s] for y, m in have)
    return a + (sum(pax[y - 1, m][s] for y, m in miss) * a / b if b else a / n * len(miss))

FARE = [(dt.date.fromisoformat(r["effective"]), r["group"], float(r["change_pct"]) / 100) for r in rd("fares.csv")]
def level(h, g):
    """average fare level of the half, weighted by days"""
    y, k = hy(h); d, e = dt.date(y, 1 if k == 1 else 7, 1), (dt.date(y, 7, 1) if k == 1 else dt.date(y + 1, 1, 1)); t = n = 0
    while d < e:
        v = 1.0
        for f, grp, c in FARE:
            if grp == g and f <= d: v *= 1 + c
        t += v; n += 1; d += dt.timedelta(1)
    return t / n
GROUP = dict(domestic="controlled", cross="controlled", lightrail_bus="controlled", airport="airport", hsr="none")
def step(h, b, s): g = GROUP[s]; return 1.0 if g == "none" else level(h, g) / level(b, g)

COL = SV + ["intercity", "other"]
R, rel, relsv, scope = {}, {}, {}, {}
for r in rd("revenue.csv"):      # one row a half, first printed; H2 = full year less January to June
    R[r["half"]] = {c: float(r[c]) if r[c] else None for c in COL + ["total"]}; rel[r["half"]] = dt.date.fromisoformat(r["release_date"])
    relsv[r["half"]] = dt.date.fromisoformat(r["services_release_date"]); scope[r["half"]] = r.get("scope_change", "")

def build(h, base_of, n):
    """sum over services of passengers x base half's revenue per passenger x fare change since; the rest at the base half's level"""
    t = 0.0
    for s in SV:
        P = pass_(h, s, n); b = base_of(h)
        if not P: continue
        if not (b in R and R[b][s]) and b != back(h, 1): b = back(h, 1)      # a service with no year-ago revenue uses the last half
        while b > "2012" and b in R and pass_(b, s) == 0: b = back(b, 1)      # service was closed in the base half: last half it ran (2020 to 2023 only)
        if not (b in R and R[b][s]) or relsv[b] >= fdate(h): return None
        t += P * R[b][s] / pass_(b, s) * step(h, b, s)
    b = base_of(h)
    return t + (R[b]["other"] or 0) + (R[b]["intercity"] or 0)

def forecasts(h):
    n = N[h]; L, Y = back(h, 1), back(h, 2); ok = lambda x: x in R and rel[x] < fdate(h); out = {}
    if not (ok(L) and relsv[L] < fdate(h) and R[L]["domestic"]): return None
    out["MAIN"] = build(h, lambda x: back(x, 1), n)
    if ok(Y) and R[Y]["domestic"]: out["S1"] = build(h, lambda x: back(x, 2), n); out["S2"] = (out["MAIN"] + out["S1"]) / 2 if out["MAIN"] and out["S1"] else None
    out["S3"] = build(h, lambda x: back(x, 1), 6)
    tot = lambda x, k=6: sum(pass_(x, s, k) for s in SV); T = lambda x: R[x]["total"]
    def fs(b):      # fare change on all services together, weighted by the base half's revenue
        w = {s: R[b][s] or 0 for s in SV}; r = T(b) - sum(w.values()); return (sum(w[s] * step(h, b, s) for s in SV) + r) / T(b)
    out["last_half"] = T(L)
    out["last_x_total_passengers"] = T(L) * tot(h, n) / tot(L)
    out["last_x_total_passengers_x_fare"] = out["last_x_total_passengers"] * fs(L)
    if ok(Y):
        out["year_ago"] = T(Y); g = tot(h, n) / tot(Y)
        if ok(back(h, 3)): out["year_ago_x_growth"] = T(Y) * T(L) / T(back(h, 3))
        if ok(back(h, 4)): out["avg_two_years"] = (T(Y) + T(back(h, 4))) / 2
        out["year_ago_x_passengers"] = T(Y) * g
        if R[Y]["domestic"]: out["year_ago_x_fare"] = T(Y) * fs(Y); out["year_ago_x_passengers_x_fare"] = T(Y) * g * fs(Y)
    try:
        for r in rd("guidance.csv"):
            if r["half"] == h and dt.date.fromisoformat(r["printed"]) < fdate(h): out["guidance"] = float(r["value"])
    except FileNotFoundError: pass
    return {k: v for k, v in out.items() if v}

V = ["MAIN", "S1", "S2", "S3"]
RIV = ["last_half", "year_ago", "year_ago_x_growth", "avg_two_years", "year_ago_x_passengers", "year_ago_x_fare", "year_ago_x_passengers_x_fare", "last_x_total_passengers", "last_x_total_passengers_x_fare", "guidance"]
F = {h: f for h in sorted(R) if h in N and h >= "2011H1" and (f := forecasts(h))}
miss = lambda h, k: abs(F[h][k] / R[h]["total"] - 1) * 100 if k in F[h] else None
crisis = lambda h: "2020" <= h[:4] <= "2023"
counted = [h for h in F if not crisis(h) and h >= "2012H1" and h != "2018H2" and not scope[h] and "MAIN" in F[h]]
def avg(H, k): v = [miss(h, k) for h in H]; return sum(v) / len(v) if v and None not in v else None
hard = min((k for k in RIV if avg(counted, k) is not None), key=lambda k: avg(counted, k))
def won(H, a, b): return sum(miss(h, a) < miss(h, b) for h in H)

def table(name, H):
    H = [h for h in H if "MAIN" in F[h]]
    if not H: return
    print(f"\n== {name}: {len(H)} halves, {H[0]} to {H[-1]}")
    for k in V + RIV:
        ok = [h for h in H if k in F[h]]
        if ok: print(f"  {k:32s} n={len(ok):2d}  average miss {avg(ok, k):5.2f}%   MAIN on the same halves {avg(ok, 'MAIN'):5.2f}%, MAIN closer in {won(ok, 'MAIN', k)}")
    for v in V:
        ok = [h for h in H if v in F[h] and hard in F[h]]; print(f"  {v} against {hard}: won {won(ok, v, hard)} of {len(ok)}, {avg(ok, v):.2f}% v {avg(ok, hard):.2f}%")

if __name__ == "__main__":
    print("hardest simple forecast on the counted halves:", hard, "\n")
    print("miss in % (+ = forecast too high)\nhalf    months lead  " + " ".join(f"{k[-15:]:>15s}" for k in V + RIV))
    for h in F: print(h, f"{N[h]:5d} {(rel[h] - fdate(h)).days:6d}  " + " ".join(f"{(F[h][k] / R[h]['total'] - 1) * 100:+15.1f}" if k in F[h] else " " * 15 for k in V + RIV), "" if h in counted else "  not counted")
    table("COUNTED (2012 on, outside 2020 to 2023, without 2018H2)", counted); table("last 8 counted", counted[-8:])
    table("2012 to 2019", [h for h in counted if h < "2020"]); table("2024 on", [h for h in counted if h > "2024"]); table("2020 to 2023, not counted", [h for h in F if crisis(h)])
    table("June half", [h for h in counted if h[5] == "1"]); table("December half", [h for h in counted if h[5] == "2"])
    table("without 2019", [h for h in counted if h[:4] != "2019"]); table("without 2026H1 (total seen beforehand)", [h for h in counted if h != "2026H1"])
    print("\nleave one out: MAIN's miss as a share of the hardest rival's")
    for x in counted: H = [h for h in counted if h != x]; print("  without", x, round(avg(H, "MAIN") / avg(H, hard), 2), "won", won(H, "MAIN", hard), "of", len(H))
    with open("periods.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["half", "reported", "months_used", "forecast_date", "release_date"] + V + RIV)
        for h in F: w.writerow([h, R[h]["total"], N[h], fdate(h), rel[h]] + [round(F[h][k], 1) if k in F[h] else "" for k in V + RIV])
