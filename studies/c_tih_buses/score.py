"""Scores the frozen forecast of KMB + Long Win half-year fare revenue. Reads passengers.csv, vintages.csv, fares.csv, revenue.csv (guidance.csv if any). Rules: frozen_choices.json.
Nothing is fitted. score.py [months to drop]: 0 (the score), 1 or 2 = checks with the last month(s) in hand taken away."""
import csv, datetime as dt, sys
sys.stdout.reconfigure(encoding="utf-8")
DROP = int(sys.argv[1]) if len(sys.argv) > 1 else 0
rd = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
OP = ["KMB", "LWB"]
PAX = {(r["vintage"], r["operator"], r["month"]): float(r["thousand"]) for r in rd("passengers.csv")}      # vintage "cross" = cross-harbour journeys, today's table 2.3
VIN = {r["half"]: r for r in rd("vintages.csv")}
def hy(h): return int(h[:4]), int(h[5])
def back(h, n): y, k = hy(h); i = 2 * y + k - 1 - n; return f"{i // 2}H{i % 2 + 1}"
def months(h): y, k = hy(h); return [f"{y}{m:02}" for m in (range(1, 7) if k == 1 else range(7, 13))]
def fdate(h): y, k = hy(h); return dt.date(y, 8, 5) if k == 1 else dt.date(y + 1, 3, 5)
def days(m): y, k = int(m[:4]), int(m[4:]); return (dt.date(y + k // 12, k % 12 + 1, 1) - dt.date(y, k, 1)).days
ly = lambda m: str(int(m) - 100)
def pax(h, op, v, n=6):
    """passengers in half h, thousand; months after the first n = same month a year ago x growth per day over the months in hand"""
    M = months(h); f = lambda m: PAX[v, op, m]
    if v == "x2": f = lambda m: PAX["today", op, m] + (PAX["cross", op, m] if op == "KMB" else 0)
    a = sum(f(m) for m in M[:n])
    if n == 6: return a
    g = (a / sum(map(days, M[:n]))) / (sum(f(ly(m)) for m in M[:n]) / sum(days(ly(m)) for m in M[:n]))
    return a + sum(f(ly(m)) / days(ly(m)) * days(m) * g for m in M[n:])
FARE = [(r["operator"], dt.date.fromisoformat(r["effective"]), float(r["change_pct"]) / 100) for r in rd("fares.csv")]
def level(h, op):
    t = n = 0
    for m in months(h):
        for d in range(1, days(m) + 1):
            v = 1.0; D = dt.date(int(m[:4]), int(m[4:]), d)
            for o, f, c in FARE:
                if o == op and f <= D: v *= 1 + c
            t += v; n += 1
    return t / n
R, REL = {}, {}
for r in rd("revenue.csv"): R[r["half"]] = {"KMB": float(r["kmb"]), "LWB": float(r["lwb"])}; REL[r["half"]] = dt.date.fromisoformat(r["release_date"])
T = lambda h: sum(R[h].values())
def forecasts(h):
    L, Y = back(h, 1), back(h, 2); ok = lambda x: x in R and REL[x] < fdate(h)
    if h not in VIN or not ok(L) or L < "2013H1": return None
    v = VIN[h]["vintage"]; n = int(VIN[h]["months_used"]) - DROP; o = {}
    has = lambda x: x >= "2013H1"      # passengers exist
    build = lambda b, vv: sum(pax(h, op, vv, n) * R[b][op] / pax(b, op, vv) * level(h, op) / level(b, op) for op in OP)
    tot = lambda x, k=6: sum(pax(x, op, v, k) for op in OP)
    fs = lambda b: sum(R[b][op] * level(h, op) / level(b, op) for op in OP) / T(b)
    can = n == 6 or has(Y)
    if can: o["MAIN"] = build(L, v); o["S3"] = build(L, "x2")
    if ok(Y) and has(Y): o["S1"] = build(Y, v); o["S2"] = (o["MAIN"] + o["S1"]) / 2
    o["last_half"] = T(L); o["last_x_fare"] = T(L) * fs(L)
    if can: o["last_x_passengers"] = T(L) * tot(h, n) / tot(L); o["last_x_passengers_x_fare"] = o["last_x_passengers"] * fs(L)
    if ok(Y):
        o["year_ago"] = T(Y); o["year_ago_x_fare"] = T(Y) * fs(Y); o["half_and_half"] = (T(L) + T(Y)) / 2
        if ok(back(h, 3)): o["year_ago_x_growth"] = T(Y) * T(L) / T(back(h, 3))
        if ok(back(h, 4)): o["avg_two_years"] = (T(Y) + T(back(h, 4))) / 2
        if has(Y):
            o["year_ago_x_passengers"] = T(Y) * tot(h, n) / tot(Y); o["year_ago_x_passengers_x_fare"] = o["year_ago_x_passengers"] * fs(Y)
            o["avg_x_passengers_x_fare"] = (o["year_ago_x_passengers_x_fare"] + o["last_x_passengers_x_fare"]) / 2
        if has(back(h, 3)): o["year_ago_x_last_passenger_growth_x_fare"] = T(Y) * tot(L) / tot(back(h, 3)) * fs(Y)
    try:
        for r in rd("guidance.csv"):
            if r["half"] == h and dt.date.fromisoformat(r["printed"]) <= fdate(h): o["guidance"] = float(r["value"])
    except FileNotFoundError: pass
    return o
V = ["MAIN", "S1", "S2", "S3"]
RIV = ["last_half", "last_x_fare", "year_ago", "year_ago_x_growth", "half_and_half", "avg_two_years", "year_ago_x_fare", "year_ago_x_passengers", "year_ago_x_passengers_x_fare",
       "last_x_passengers", "last_x_passengers_x_fare", "year_ago_x_last_passenger_growth_x_fare", "guidance"]
SHOW = ["avg_x_passengers_x_fare"]
F = {h: f for h in sorted(R) if h >= "2013H2" and (f := forecasts(h))}
crisis = lambda h: "2020" <= h[:4] <= "2023"
counted = [h for h in F if h >= "2014H1" and not crisis(h)]
miss = lambda h, k: abs(F[h][k] / T(h) - 1) * 100
def avg(H, k): return sum(miss(h, k) for h in H) / len(H) if H and all(k in F[h] for h in H) else None
def won(H, a, b): return sum(miss(h, a) < miss(h, b) for h in H)
# year_ago_x_last_passenger_growth_x_fare cannot exist for 2014H1 (no 2012 passengers): it is judged on the halves it has, with MAIN on the same halves, and is hardest if its miss relative to MAIN's there is smallest
def rel(k):
    H = [h for h in counted if k in F[h]]
    return avg(H, k) / avg(H, "MAIN") if len(H) >= len(counted) - 1 else 9e9
hard = min(RIV, key=rel)
def table(name, H):
    if not H: return
    print(f"\n== {name}: {len(H)} halves, {H[0]} to {H[-1]}")
    for k in V + RIV + SHOW:
        ok = [h for h in H if k in F[h] and "MAIN" in F[h]]
        if ok: print(f"  {k:42s} n={len(ok):2d}  miss {avg(ok, k):5.2f}%  MAIN on the same {avg(ok, 'MAIN'):5.2f}%, MAIN closer in {won(ok, 'MAIN', k)}")
    for v in V:
        ok = [h for h in H if v in F[h] and hard in F[h]]; print(f"  {v} against {hard}: won {won(ok, v, hard)} of {len(ok)}, {avg(ok, v):.2f}% v {avg(ok, hard):.2f}%, {(1 - avg(ok, v) / avg(ok, hard)) * 100:+.1f}% smaller")
if __name__ == "__main__":
    print("months dropped:", DROP, "| hardest simple forecast on the counted halves:", hard)
    print("\nmiss in %, + = forecast too high\nhalf   reported  mths lead " + " ".join(f"{k[-13:]:>13s}" for k in V + RIV + SHOW))
    for h in F: print(h, f"{T(h):8.1f} {int(VIN[h]['months_used']) - DROP:4d} {(REL[h] - fdate(h)).days:5d} " + " ".join(f"{(F[h][k] / T(h) - 1) * 100:+13.2f}" if k in F[h] else " " * 13 for k in V + RIV + SHOW), "" if h in counted else " not counted")
    table("COUNTED", counted); table("last 8 counted", counted[-8:]); table("2014 to 2019", [h for h in counted if h < "2020"]); table("2024 on", [h for h in counted if h > "2024"])
    table("January to June", [h for h in counted if h[5] == "1"]); table("July to December", [h for h in counted if h[5] == "2"])
    table("without 2019H2", [h for h in counted if h != "2019H2"]); table("without 2026H1 (seen)", [h for h in counted if h != "2026H1"])
    table("dates proven", [h for h in counted if VIN[h]["proof"] != "timetable"]); table("2020 to 2023, not counted", [h for h in F if crisis(h)])
    print("\nleave one out")
    for x in counted: H = [h for h in counted if h != x and hard in F[h]]; print("  without", x, f"{avg(H, 'MAIN'):.2f}% v {avg(H, hard):.2f}%, won {won(H, 'MAIN', hard)} of {len(H)}")
