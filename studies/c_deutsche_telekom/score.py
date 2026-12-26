"""score.py: scores the frozen formula. Reads signal.csv, data/figures.csv, data/annual_ratio.csv, guidance.csv, and data/group_early.csv if present."""
import csv, datetime as dt, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
def rd(p): return list(csv.DictReader(open(p, encoding="utf8"))) if pathlib.Path(p).exists() else []
def num(x): return None if x in ("", None) else float(x)
date = dt.date.fromisoformat
def sh(q, n):                                       # n quarters later, quarter-end dates
    i = q.year * 4 + q.month // 3 - 1 + n; y, m = i // 4, (i % 4 + 1) * 3
    return (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(1))
S = {date(r["quarter_end"]): r for r in rd(H / "signal.csv")}
FX = {q: float(r["usd_per_eur"]) for q, r in S.items()}; T = {q: float(r["tmus_revenue_usd"]) / 1e6 for q, r in S.items()}
FILED = {q: date(r["filed"]) for q, r in S.items()}; TE = {q: T[q] / FX[q] for q in S}
GUIDE = rd(H / "guidance.csv")                      # printed,scope(net|service),kind(growth|amount),low,high,first_year,last_year,document,words
ANN = [(date(r["printed"]), int(r["year"]), float(r["us_year"])) for r in rd(D / "annual_ratio.csv")]
def annual_k(day):
    a = [x for x in ANN if x[0] <= day]
    if not a: return None
    _, y, us = max(a); return us / sum(TE[dt.date(y, m, 30 if m in (6, 9) else 31)] for m in (3, 6, 9, 12))
class Book:
    """G, US: first prints (value). Gc, USc: year-ago column of the document that printed quarter q (keyed by q). REL: day printed."""
    def __init__(s, rows):
        s.G, s.US, s.Gc, s.USc, s.REL, s.OWN = {}, {}, {}, {}, {}, set()
        for r in rows:
            q = date(r["quarter_end"]); s.G[q] = float(r["group"]); s.REL[q] = date(r["release_date"]); s.OWN.add(q)
            s.US[q] = num(r["us"]); s.Gc[q] = num(r["group_prev"]); s.USc[q] = num(r["us_prev"])
        for r in rows:                              # year-ago quarters with no document of their own
            q = sh(date(r["quarter_end"]), -4)
            if q not in s.G and s.Gc[sh(q, 4)] is not None: s.G[q], s.US[q] = s.Gc[sh(q, 4)], s.USc[sh(q, 4)]
def guide(t, day, scope, kind):
    g = [r for r in GUIDE if r["scope"] == scope and r["kind"] == kind and date(r["printed"]) <= day and int(r["first_year"]) <= t.year <= int(r["last_year"])]
    if not g: return None
    r = max(g, key=lambda r: r["printed"]); return (float(r["low"]) + float(r["high"])) / 2
def forecasts(t, b, seg=None):
    """all forecasts of quarter t. seg: function(quarter, day) giving the US part where no segment figure is used"""
    p1, p4, p5 = sh(t, -1), sh(t, -4), sh(t, -5)
    if t not in T or p1 not in b.REL or p4 not in b.G: return None
    day = max(FILED[t], b.REL[p1]); k = annual_k(day)
    G1, G4, G5 = b.G[p1], b.G[p4], b.Gc.get(p1) or b.G.get(p5)
    U = (lambda q: seg(q, day)) if seg else (lambda q: b.US.get(q))
    U1, U4, U5 = U(p1), U(p4), (seg(p5, day) if seg else b.USc.get(p1))
    o = {"day": day, "R1": G1, "R2": G4, "R4": (G1 + G4) / 2, "T1": TE[t] * G1 / TE[p1], "T2": G4 * TE[t] / TE[p4], "T3": G4 * T[t] / T[p4]}
    if G5: o["R3"] = G4 * G1 / G5
    if k and G5:
        r = lambda q, g: g - k * TE[q]
        o["S3"] = k * TE[t] + r(p4, G4) * r(p1, G1) / r(p5, G5)
    m = guide(t, day, "net", "growth")
    if m is not None: o["G1"] = G4 * (1 + m)
    n = guide(t, day, "service", "growth")
    if n is not None: o["G3"] = G4 * (1 + n)
    a = guide(t, day, "net", "amount")
    if a is not None:
        i = t.month // 3; done = [sh(t, -j) for j in range(1, i)]; left = [sh(p4, j) for j in range(0, 5 - i)]
        if all(q in b.G for q in done + left):
            still = a - sum(b.G[q] for q in done); o["G5"] = still * G4 / sum(b.G[q] for q in left); o["G6"] = still / len(left)
    if None in (U1, U4): return o
    x = lambda u, frm, to: u * FX[frm] / FX[to]
    o["R7"] = G1 - U1 + x(U1, p1, t); o["R8"] = G4 - U4 + x(U4, p4, t); o["R9"] = (o["R7"] + o["R8"]) / 2
    if m is not None: o["G2"] = o["R8"] * (1 + m)
    if n is not None: o["G4"] = o["R8"] * (1 + n)
    us = TE[t] * U1 / TE[p1]; o["S1"] = us + G4 - U4
    o.update(U_MAIN=us, U1=U1, U2=U4, U4=(U1 + U4) / 2, U6=x(U1, p1, t), U7=TE[t], U8=U4 * TE[t] / TE[p4], U9=U4 * T[t] / T[p4])
    if U5 and G5:
        rest = (G4 - U4) * (G1 - U1) / (G5 - U5); o["MAIN"] = us + rest; o["S2"] = TE[t] * U4 / TE[p4] + rest
        o["U3"] = U4 * U1 / U5; o["U5"] = U4 * FX[p4] * (U1 * FX[p1]) / (U5 * FX[p5]) / FX[t]; o["R6"] = o["U5"] + rest
        o["R5"] = G4 * G1 / G5 * (1 + U4 / G4 * (FX[p4] / FX[t] - 1)) / (1 + U5 / G5 * (FX[p5] / FX[p1] - 1))
    return o
FREE = ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "G1", "G2", "G3", "G4", "G5", "G6"]; TM = ["T1", "T2", "T3"]; USR = ["U1", "U2", "U3", "U4", "U5", "U6", "U7", "U8", "U9"]
def e(t, k, act, fc): return abs(fc[t][k] / act[t] - 1) * 100
def miss(Q, k, act, fc): return sum(e(t, k, act, fc) for t in Q) / len(Q)
def won(Q, a, b, act, fc): return sum(e(t, a, act, fc) < e(t, b, act, fc) for t in Q)
def pick(Q, riv, act, fc, main):
    c = []
    for k in riv:
        A = [t for t in Q if fc[t].get(k) is not None]
        if A and (len(A) == len(Q) or len(A) >= 12): c.append((miss(A, k, act, fc), k, A))
    m, k, A = min(c); return k, A
def verdict(Q, h, act, fc, main):
    n = len(Q); a, b, W, L = miss(Q, main, act, fc), miss(Q, h, act, fc), won(Q, main, h, act, fc), Q[-8:]
    if n < 12: return "too few quarters"
    if a < b and W >= .7 * n and won(L, main, h, act, fc) >= 5: return "worth building"
    if a <= .9 * b and W >= n / 2: return "build with caution"
    return "skip"
def line(name, Q, h, act, fc, main):
    Q = [t for t in Q if fc[t].get(h) is not None and fc[t].get(main) is not None]
    if Q: print(f"  {name:28s} n={len(Q):2d}  ours {miss(Q,main,act,fc):5.2f}%  {h} {miss(Q,h,act,fc):5.2f}%  won {won(Q,main,h,act,fc)}/{len(Q)}")
def table(Q, keys, act, fc, main):
    for k in keys:
        A = [t for t in Q if fc[t].get(k) is not None and fc[t].get(main) is not None]
        if A: print(f"  {k:6s} n={len(A):2d}  miss {miss(A,k,act,fc):5.2f}%  too high by {sum((fc[t][k]/act[t]-1)*100 for t in A)/len(A):+5.2f}%" + ("" if k == main else f"  ours there {miss(A,main,act,fc):5.2f}%  ours closer in {won(A,main,k,act,fc)}"))
def report(title, A, C, riv, side, act, fc, main):
    print(f"\n==== {title} ====\nscored {len(A)}, counted {len(C)}: {', '.join(map(str, C))}"); table(C, [main] + side + riv, act, fc, main)
    h, Q = pick(C, riv, act, fc, main); print("hardest rival:", h, "| by the numbers:", verdict(Q, h, act, fc, main))
    for name, X in (("counted", Q), ("last 8 counted", Q[-8:]), ("2019", [t for t in Q if t.year < 2020]), ("2024 on", [t for t in Q if t.year > 2023]), ("all scored", A), ("2020 to 2023", [t for t in A if 2020 <= t.year <= 2023]), ("without 2026", [t for t in Q if t.year < 2026])):
        line(name, X, h, act, fc, main)
    v = {}
    for t in C:
        X = [q for q in C if q != t]; hh, Y = pick(X, riv, act, fc, main); v.setdefault(verdict(Y, hh, act, fc, main) + " against " + hh, []).append(str(t))
    print("  leaving out one quarter:", {k: (len(x), x if len(x) < 6 else "") for k, x in v.items()}); return h
def run(rows, title="", quiet=False):
    b = Book(rows); fc = {t: forecasts(t, b) for t in sorted(b.OWN)}; fc = {t: o for t, o in fc.items() if o and "MAIN" in o}
    A = [t for t in fc if (b.REL[t] - fc[t]["day"]).days >= 5]; C = [t for t in A if not 2020 <= t.year <= 2023]
    print(title, "| lost to a lead under 5 days:", [str(t) for t in fc if t not in A]); lead = sorted((b.REL[t] - fc[t]["day"]).days for t in C); print("lead, days: smallest", lead[0], "middle", st.median(lead), "largest", lead[-1])
    h = report("GROUP NET REVENUE, all rivals (DECIDES)", A, C, FREE + TM, ["S1", "S2", "S3"], b.G, fc, "MAIN")
    report("GROUP NET REVENUE, rivals without T-Mobile's report", A, C, FREE, [], b.G, fc, "MAIN")
    report("UNITED STATES SEGMENT, all rivals", A, C, USR, [], b.US, fc, "U_MAIN"); report("UNITED STATES SEGMENT, rivals without T-Mobile's report", A, C, ["U1", "U2", "U3", "U4", "U5", "U6"], [], b.US, fc, "U_MAIN")
    d = [t for t in C if b.G[t] != fc[t]["R1"]]; print("right direction against last quarter:", sum((fc[t]["MAIN"] > fc[t]["R1"]) == (b.G[t] > fc[t]["R1"]) for t in d), "of", len(d))
    return b, fc, A, C, h
if __name__ == "__main__":
    rows = rd(sys.argv[1] if len(sys.argv) > 1 else D / "figures.csv"); b, fc, A, C, h = run(rows, "MAIN SCORE")
    keys = ["MAIN", "S1", "S2", "S3"] + FREE + TM + ["U_MAIN"] + USR
    with open(D / "out_detail.csv", "w", newline="", encoding="utf8") as g:
        w = csv.writer(g); w.writerow(["quarter_end", "forecast_day", "release", "group", "us"] + keys)
        for t in fc: w.writerow([t, fc[t]["day"], b.REL[t], b.G[t], b.US[t]] + [round(fc[t][k], 1) if fc[t].get(k) is not None else "" for k in keys])
    early = rd(D / "group_early.csv")
    if early:
        for r in early: r.setdefault("us", ""); r.setdefault("us_prev", ""); r.setdefault("group_prev", "")
        bb = Book(early); seg = lambda q, day: (annual_k(day) or float("nan")) * TE[q]
        f2 = {t: forecasts(t, bb, seg) for t in sorted(bb.OWN) if t.year <= 2018}; f2 = {t: o for t, o in f2.items() if o and o.get("S3") and annual_k(o["day"])}
        if f2: print("\nINFORMATION, 2014 to 2018, annual ratio, table figures"); table(sorted(f2), ["S3", "S1"] + FREE + TM, bb.G, f2, "S3")
