"""review.py: second reader's own rebuild. Uses only the saved files; imports nothing from score.py."""
import csv, datetime as dt, io, json, pathlib, random, zipfile
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
def qi(s): d = dt.date.fromisoformat(s); return d.year * 4 + (d.month - 1) // 3
def nm(i): return f"{i//4} Q{i%4+1}"
def ends(i): y, q = divmod(i, 4); return f"{y}-{q*3+1:02d}-01", f"{y}-" + ("03-31", "06-30", "09-30", "12-31")[q]
# --- T-Mobile, first-filed
fact = json.load(open(D / "tmus_facts.json", encoding="utf8"))["facts"]["us-gaap"]; seen = {}
for tag in ("SalesRevenueNet", "Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"):
    for x in fact[tag]["units"]["USD"]:
        if x.get("start"): seen.setdefault((x["start"], x["end"]), []).append((x["filed"], x["val"], tag, x["form"], x["accn"]))
def first(a, b): return min(seen[a, b]) if (a, b) in seen else None
T, FILED = {}, {}
for i in range(2013 * 4, 2026 * 4 + 3):
    a, b = ends(i)
    if i % 4 == 3:
        y, n = first(f"{i//4}-01-01", b), first(f"{i//4}-01-01", f"{i//4}-09-30"); T[i], FILED[i] = (y[1] - n[1]) / 1e6, y[0]
        q = first(a, b)
        if q and abs(q[1] / 1e6 - T[i]) > .5: print("  year less nine months differs from the filed quarter", nm(i), T[i], q)
    else: f = first(a, b); T[i], FILED[i] = f[1] / 1e6, f[0]
    amounts = {v[1] for v in seen.get((a, b), []) if v[0] == FILED[i]}
    if len(amounts) > 1: print("  two revenue amounts on the first filing day", nm(i), amounts)
# --- euro rate
z = zipfile.ZipFile(D / "eurofxref-hist-2026-12-23.zip"); day = {r["Date"]: float(r["USD"]) for r in csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())) if r["USD"] not in ("", "N/A")}
FX = {}
for i in T:
    a, b = ends(i); v = [r for d, r in day.items() if a <= d <= b]; FX[i] = sum(v) / len(v)
E = {i: T[i] / FX[i] for i in T}
bad = [r["quarter_end"] for r in csv.DictReader(open(H / "signal.csv")) if abs(float(r["tmus_revenue_usd"]) / 1e6 - T[qi(r["quarter_end"])]) > .001 or r["filed"] != FILED[qi(r["quarter_end"])] or abs(float(r["usd_per_eur"]) - FX[qi(r["quarter_end"])]) > 2e-6]
print("signal.csv against my rebuild: rows that differ:", bad)
# --- Deutsche Telekom
G, U, GP, UP, REL = {}, {}, {}, {}, {}
for r in csv.DictReader(open(D / "figures.csv")):
    i = qi(r["quarter_end"]); G[i], U[i], GP[i], UP[i], REL[i] = float(r["group"]), float(r["us"]), float(r["group_prev"]), float(r["us_prev"]), r["release_date"]
OWN = sorted(G)
for i in OWN:
    if i - 4 not in G: G[i - 4], U[i - 4] = GP[i], UP[i]
R = {i: G[i] - U[i] for i in G}; RP = {i: GP[i] - UP[i] for i in GP}
gap = lambda i: (dt.date.fromisoformat(REL[i]) - dt.date.fromisoformat(max(FILED[i], REL[i - 1]))).days
F = {}
for i in OWN[1:]:
    p, y, py = i - 1, i - 4, i - 5; g = R[p] / RP[p]; us = E[i] * U[p] / E[p]; o = F[i] = {}
    o["OURS"] = us + R[y] * g
    o["last quarter"] = G[p]; o["year ago"] = G[y]; o["year ago x growth"] = G[y] * G[p] / GP[p]
    o["T1 T-Mobile x last share"] = E[i] * G[p] / E[p]; o["T2 year ago x T-Mobile growth, euros"] = G[y] * E[i] / E[y]
    o["R6 no report, parts + rate"] = U[y] * FX[y] / FX[i] * (U[p] * FX[p]) / (UP[p] * FX[py]) + R[y] * g
    w, w1 = U[y] / G[y], UP[p] / GP[p]
    o["R5 no report, growth + rate"] = G[y] * G[p] / GP[p] * (1 + w * (FX[y] / FX[i] - 1)) / (1 + w1 * (FX[py] / FX[p] - 1))
    o["P1 T-Mobile in euros + last year's rest"] = E[i] + R[y]                    # nothing but addition
    o["P2 year ago + change in T-Mobile's euros"] = G[y] + E[i] - E[y]            # no segment figure needed at all
    o["P3 T-Mobile in euros + rest at latest growth"] = E[i] + R[y] * g
    o["S1 ratio, last year's rest"] = us + R[y]
    o["P4 last quarter + change in T-Mobile's euros"] = G[p] + E[i] - E[p]
def m(Q, k): return sum(abs(F[i][k] / G[i] - 1) for i in Q) / len(Q) * 100
def w(Q, k, me="OURS"): return sum(abs(F[i][me] - G[i]) < abs(F[i][k] - G[i]) for i in Q)
def rule(Q, k, me="OURS"):
    a, b, W = m(Q, me), m(Q, k), w(Q, k, me); n = len(Q)
    s = "worth building" if a < b and W >= .7 * n and w(Q[-8:], k, me) >= 5 else "caution" if a <= .9 * b and W >= n / 2 else "skip"
    if s == "worth building" and not (W - 1 >= .7 * n and w(Q[-8:], k, me) - 1 >= 5): s = "caution (held)"
    return s
A = [i for i in F if gap(i) >= 5]; C = [i for i in A if not 2020 <= i // 4 <= 2023]
if __name__ == "__main__":
    print("counted", len(C), [nm(i) for i in C]); print("lead days", sorted(gap(i) for i in C), "| dropped:", [(nm(i), gap(i)) for i in F if i not in A])
    print("quarters where the wait is for our own previous report, not T-Mobile:", [nm(i) for i in F if REL[i - 1] > FILED[i]])
    print("T-Mobile filed / Deutsche Telekom reported, days after quarter end:"); print("  ", [(nm(i), FILED[i], REL[i]) for i in C])
    print("\n1. scores, counted quarters"); print(f"  OURS {m(C,'OURS'):.3f}%  last 8 {m(C[-8:],'OURS'):.3f}%  2019 {m(C[:3],'OURS'):.2f}%  2024 on {m(C[3:],'OURS'):.2f}%  2020-23 {m([i for i in A if i not in C],'OURS'):.2f}%")
    for k in F[C[0]]:
        if k != "OURS": print(f"  {k:46s} {m(C,k):.3f}%  ours closer {w(C,k):2d}/14 | last 8 {m(C[-8:],k):.2f}% {w(C[-8:],k)}/8 | 2020-23 {m([i for i in A if i not in C],k):.2f}% | {rule(C,k)} | too high {sum(F[i][k]/G[i]-1 for i in C)/14*100:+.2f}%")
    # company's printed range for revenue outside the United States: 2.5-3% a year from 10 October 2024 (Quartr 4189843 page 3); before that only 1-2% for the whole group
    for i in F:
        g = R[i - 1] / RP[i - 1]; o = F[i]; c = 1.0275 if max(FILED[i], REL[i - 1]) >= "2024-10-10" else 1.015
        us, noT = E[i] * U[i - 1] / E[i - 1], o["R6 no report, parts + rate"] - R[i - 4] * g
        o["Q1 ratio, rest at company range"] = us + R[i - 4] * c; o["Q2 T-Mobile in euros, rest at company range"] = E[i] + R[i - 4] * c
        o["Q3 no report, rest at company range"] = noT + R[i - 4] * c
        o["Q4 T-Mobile in euros, half growth"] = E[i] + R[i - 4] * (1 + (g - 1) / 2)
    late = ["Q1 ratio, rest at company range", "Q2 T-Mobile in euros, rest at company range", "Q3 no report, rest at company range", "Q4 T-Mobile in euros, half growth"]
    print("\n2. rivals built from the company's range outside the United States")
    for k in late: print(f"  {k:46s} {m(C,k):.3f}%  ours closer {w(C,k):2d}/14 | last 8 {m(C[-8:],k):.2f}% {w(C[-8:],k)}/8 | {rule(C,k)}")
    L = [i for i in C if max(FILED[i], REL[i - 1]) >= "2024-10-10"]
    print(f"  only the {len(L)} quarters where that range was really in print: ours {m(L,'OURS'):.2f}%  Q1 {m(L,late[0]):.2f}% ({w(L,late[0])})  Q2 {m(L,late[1]):.2f}% ({w(L,late[1])})")
    print("\n3. is the simplest use of the report better than doing without it?")
    for me in ("P1 T-Mobile in euros + last year's rest", "P3 T-Mobile in euros + rest at latest growth", "T1 T-Mobile x last share", "P2 year ago + change in T-Mobile's euros"):
        for k in ("R6 no report, parts + rate", late[2]): print(f"  {me:46s} {m(C,me):.2f}% against {k} {m(C,k):.2f}%, closer {w(C,k,me)}/14, last 8 {w(C[-8:],k,me)}/8: {rule(C,k,me)}")
    print("\n4. one change at a time (counted; last 8)")
    def ann(i):                                      # newest full year in print
        y = max(int(r["year"]) for r in csv.DictReader(open(D / "annual_ratio.csv")) if r["printed"] <= max(FILED[i], REL[i - 1])); us = {int(r["year"]): float(r["us_year"]) for r in csv.DictReader(open(D / "annual_ratio.csv"))}[y]
        return us / sum(E[y * 4 + q] for q in range(4))
    def rat(i, j): return U[j] / E[j]
    k_ = {"last quarter": lambda i: rat(i, i - 1), "two quarters ago": lambda i: rat(i, i - 2) if i - 2 in U else None, "year ago": lambda i: rat(i, i - 4), "average of last four": lambda i: sum(rat(i, i - j) for j in range(1, 5)) / 4, "last full year": ann, "none (1.000)": lambda i: 1.0}
    gr = lambda j: R[j] / RP[j] if j in RP else R[j] / R[j - 4] if j - 4 in R else None
    r_ = {"latest growth": lambda i: R[i - 4] * gr(i - 1), "flat": lambda i: R[i - 4], "half the latest growth": lambda i: R[i - 4] * (1 + gr(i - 1)) / 2,
          "mean of last two growths": lambda i: R[i - 4] * (gr(i - 1) + gr(i - 2)) / 2 if gr(i - 2) else None, "same as last quarter": lambda i: R[i - 1]}
    def v(name, kf, rf):
        Q = [i for i in C if kf(i) and rf(i)]
        for i in Q: F[i]["V"] = E[i] * kf(i) + rf(i)
        t = "T1 T-Mobile x last share"; n = len(Q); print(f"  {name:46s} n={n} miss {m(Q,'V'):.2f}% last 8 {m(Q[-8:],'V'):.2f}% | against T1 {w(Q,t,'V')}/{n} {rule(Q,t,'V')} | against R6 {w(Q,'R6 no report, parts + rate','V')}/{n}")
    for a in k_: v("ratio: " + a, k_[a], r_["latest growth"])
    for a in r_: v("rest: " + a, k_["last quarter"], r_[a])
    print("\n5. leave one quarter out, against T1, R6, P1, P3 (all four read the same way)")
    for k in ("T1 T-Mobile x last share", "R6 no report, parts + rate", "P1 T-Mobile in euros + last year's rest", "S1 ratio, last year's rest", "P3 T-Mobile in euros + rest at latest growth", late[0]):
        c = {}
        for q in C: Q = [i for i in C if i != q]; c.setdefault(rule(Q, k), []).append(nm(q))
        print(f"  {k:46s}", {a: (len(b), b if len(b) < 5 else "") for a, b in c.items()})
    print("\n6. each quarter, miss in % (minus = too low): ours, T1, R6, P1, P3, Q1; growth of the rest used / real")
    for i in C: print(" ", nm(i), *(f"{(F[i][k]/G[i]-1)*100:+.2f}" for k in ("OURS", "T1 T-Mobile x last share", "R6 no report, parts + rate", "P1 T-Mobile in euros + last year's rest", "P3 T-Mobile in euros + rest at latest growth", late[0])), f"| {(gr(i-1)-1)*100:+.1f}% / {(gr(i)-1)*100:+.1f}%")
    random.seed(1); B = [[random.choice(C) for _ in C] for _ in range(10000)]
    for k in ("T1 T-Mobile x last share", "R6 no report, parts + rate", "P3 T-Mobile in euros + rest at latest growth"):
        d = sorted(m(Q, k) - m(Q, "OURS") for Q in B); print(f"  redrawing the 14 quarters: lead over {k}: {d[500]:.2f} to {d[9500]:.2f} points (90% range), above zero {sum(x > 0 for x in d)/100:.0f}%")
    print("\n7. T-Mobile's report date moved: how many days ahead the rate was already full: always, T-Mobile files after the quarter ends:", all(FILED[i] > ends(i)[1] for i in F))
    for i in (2019 * 4,):                               # January to March 2019: only the versions that need no growth of the rest
        us = E[i] * U[i - 1] / E[i - 1]; print("8. January to March 2019, information: S1", f"{((us+R[i-4])/G[i]-1)*100:+.2f}%  P1 {((E[i]+R[i-4])/G[i]-1)*100:+.2f}%  T1 {(E[i]*G[i-1]/E[i-1]/G[i]-1)*100:+.2f}%")
