"""Same as score.py but for one crash in the information table (see frozen_amendment.json). Scores the frozen forecasts of frozen_choices.json. Inputs (all in this folder):
revenue.csv (quarter, rm = export revenue in million reais, release_date, ...), customs_reais.csv (month, kg, fob_usd, rate),
tonnes.csv (quarter, tonnes_k), plan.csv (quarter, reading, tonnes_k)."""
import csv, collections, sys
sys.stdout.reconfigure(encoding="utf-8")
rd = lambda n: list(csv.DictReader(open(n, encoding="utf-8")))
R = {r["quarter"]: float(r["rm"]) for r in rd("revenue.csv") if r["rm"]}
M = {r["month"]: r for r in rd("customs_reais.csv")}
T = {r["quarter"]: float(r["tonnes_k"]) for r in rd("tonnes.csv") if r["tonnes_k"]}
qs = [f"{y}Q{k}" for y in range(2010, 2027) for k in range(1, 5)]
def back(q, n): return qs[qs.index(q) - n]
def months(q): y, k = int(q[:4]), int(q[5]); return [f"{y}-{m:02d}" for m in range(3 * k - 2, 3 * k + 1)]
def fx(q): return sum(float(M[m]["rate"]) for m in months(q)) / 3
def val(m, what):
    if m < "2014-01": raise KeyError(m)
    r = M[m]; kg, usd, x = float(r["kg"] or 0), float(r["fob_usd"] or 0), float(r["rate"])
    return {"brl": usd * x / 1e6, "usd": usd / 1e6, "kt": kg / 1e6}[what]
def c(q, what): return sum(val(m, what) for m in months(q))
def early(q):                      # customs window half a month earlier than the quarter
    a = months(back(q, 1))[2]; m = months(q); return .5 * val(a, "brl") + val(m[0], "brl") + val(m[1], "brl") + .5 * val(m[2], "brl")
def safe(g):
    try: return g()
    except (KeyError, ZeroDivisionError, ValueError): return None
def fc(q):
    b = [back(q, i) for i in range(0, 10)]; r = lambda i: R[b[i]]; d = lambda i: R[b[i]] / fx(b[i]); X = fx(q)
    p = lambda i: d(i) / T[b[i]]   # dollars per tonne from the company's own two figures
    avg = lambda g, n: sum(g(i) for i in range(1, n + 1)) / n
    def six(g):
        v = [g(i) for i in range(1, 7) if b[i] in R]
        if len(v) < 4: raise KeyError
        return sum(v) / len(v)
    four = lambda f: sum(r(i) for i in range(1, 5)) / sum(f(b[i]) for i in range(1, 5))
    fourd = lambda f: sum(d(i) for i in range(1, 5)) / sum(f(b[i]) for i in range(1, 5))
    brl, usd, kt = (lambda z: c(z, "brl")), (lambda z: c(z, "usd")), (lambda z: c(z, "kt"))
    F = {
     "OURS": lambda: brl(q) * four(brl),
     "S1_year_ago_x_customs_reais": lambda: r(4) * brl(q) / brl(b[4]),
     "S2_last_quarter_x_customs_reais": lambda: r(1) * brl(q) / brl(b[1]),
     "S3_customs_half_month_earlier": lambda: early(q) * four(early)}
    for tag, g, m in (("", r, 1), ("_fx", d, X)):
        F.update({
         "R01_last_quarter" + tag: lambda g=g, m=m: g(1) * m,
         "R02_year_ago" + tag: lambda g=g, m=m: g(4) * m,
         "R03_half_half" + tag: lambda g=g, m=m: (g(1) + g(4)) / 2 * m,
         "R04_year_ago_x_growth" + tag: lambda g=g, m=m: g(4) * g(1) / g(5) * m,
         "R05_average_3" + tag: lambda g=g, m=m: avg(g, 3) * m,
         "R06_average_4" + tag: lambda g=g, m=m: avg(g, 4) * m,
         "R07_average_6" + tag: lambda g=g, m=m: six(g) * m,
         "R08_same_quarter_2_years" + tag: lambda g=g, m=m: (g(4) + g(8)) / 2 * m,
         "R09_last_x_season_2_years" + tag: lambda g=g, m=m: g(1) * (g(4) + g(8)) / (g(5) + g(9)) * m,
         "R10_mean_last_and_growth" + tag: lambda g=g, m=m: (g(1) + g(4) * g(1) / g(5)) / 2 * m})
    F.update({
     "R11_year_ago_tonnes_x_last_price_fx": lambda: T[b[4]] * p(1) * X,
     "R12_average_4_tonnes_x_last_price_fx": lambda: sum(T[b[i]] for i in range(1, 5)) / 4 * p(1) * X,
     "R13_half_half_tonnes_x_last_price_fx": lambda: (T[b[1]] + T[b[4]]) / 2 * p(1) * X,
     "B1_customs_reais_alone": lambda: brl(q),
     "B2_no_exchange_rate_step": lambda: usd(q) * four(usd),
     "B3_kilos_x_4q_ratio": lambda: kt(q) * four(kt),
     "B4_kilos_x_4q_ratio_fx": lambda: kt(q) * fourd(kt) * X,
     "B5_old_rule_last_quarter_x_kilos": lambda: r(1) * kt(q) / kt(b[1]),
     "B6_old_rule_year_ago_x_kilos": lambda: r(4) * kt(q) / kt(b[4]),
     "B7_last_quarter_x_kilos_fx": lambda: d(1) * kt(q) / kt(b[1]) * X,
     "B8_year_ago_x_kilos_fx": lambda: d(4) * kt(q) / kt(b[4]) * X,
     "B9_last_quarter_x_dollars": lambda: r(1) * usd(q) / usd(b[1]),
     "B10_year_ago_x_dollars": lambda: r(4) * usd(q) / usd(b[4])})
    for x in rd("plan.csv"):
        if x["quarter"] == q: F["R14_plan_" + x["reading"] + "_x_last_price_fx"] = lambda t=float(x["tonnes_k"]): t * p(1) * X
    return {k: safe(v) for k, v in F.items()}
A = {q: fc(q) for q in qs if q >= "2015" and R.get(q)}
MUST = ["R01_last_quarter", "R02_year_ago", "R06_average_4"]
ok = [q for q in A if A[q]["OURS"] is not None and all(A[q][k] is not None for k in MUST)]
CNT = [q for q in ok if q[:4] in ("2015", "2016", "2017", "2018") or q[:4] > "2023"]
miss = lambda q, k: abs(A[q][k] / R[q] - 1) * 100
avg = lambda Q, k: sum(miss(q, k) for q in Q) / len(Q)
def has(Q, k): return [q for q in Q if A[q].get(k) is not None]
def bar(Q, k):
    w = sum(miss(q, "OURS") < miss(q, k) for q in Q); w8 = sum(miss(q, "OURS") < miss(q, k) for q in Q[-8:]); a, b, n = avg(Q, "OURS"), avg(Q, k), len(Q)
    v = "too few quarters" if n < 12 else "worth building" if w >= .7 * n and w8 >= 5 and a < b else "build with caution" if a <= .9 * b and w >= .5 * n else "skip"
    return v, w, n, w8, min(8, n), a, b
allk = list(dict.fromkeys(k for q in ok for k in A[q])); riv = [k for k in allk if k[0] == "R"]; grb = [k for k in allk if k[0] in "BS"]
def hardest(Q, names):             # smallest average miss among those with a forecast for every quarter of Q
    return min([k for k in names if len(has(Q, k)) == len(Q)], key=lambda k: avg(Q, k))
ORDER = ["skip", "build with caution", "worth building"]
def verdict(Q, say=False):
    h = hardest(Q, riv); v = bar(Q, h)
    if say: print(f"  Hardest with every quarter: {h}: {v}")
    out = v[0]
    for k in riv:                  # rivals that lack some quarters, compared on their own quarters
        S = has(Q, k)
        if len(S) == len(Q) or not S: continue
        if len(S) >= 12 and avg(S, k) < avg(S, h):
            w = bar(S, k)[0]
            if say: print(f"  Also harder on its own {len(S)} quarters: {k}: {bar(S, k)}")
        elif len(S) < 12 and avg(S, k) < avg(S, "OURS") and out in ORDER:
            w = ORDER[max(0, ORDER.index(out) - 1)] if len(S) >= 4 else out
            if say: print(f"  Short rival beats us on {len(S)} quarters: {k} {avg(S, k):.2f}% against {avg(S, 'OURS'):.2f}%; step down only if 4 or more")
        else: continue
        if out in ORDER and w in ORDER: out = min(out, w, key=ORDER.index)
    return out
H = hardest(CNT, riv)
def table(name, Q):
    print(f"\n## {name}: {len(Q)} quarters")
    for k in allk:
        S = has(Q, k)
        if S: print(f"  {k:42s} n {len(S):2d} miss {avg(S, k):7.2f}% | ours there {avg(S, 'OURS'):6.2f}%, ours closer {sum(miss(q, 'OURS') < miss(q, k) for q in S):2d} | beats {H}: {sum(miss(q, k) < miss(q, H) for q in S if A[q].get(H) is not None):2d}")
print("## Grade A: the fixed formula against the hardest forecast without the customs file")
V = verdict(CNT, True); print("VERDICT BY THE BAR:", V)
print("## Grade B: against the hardest shorter form or side version"); k = hardest(CNT, grb); print(" ", k, bar(CNT, k))
table("Counted", CNT); table("Last eight counted", CNT[-8:]); table("2015 to 2018", [q for q in CNT if q < "2019"]); table("2024 on", [q for q in CNT if q > "2023"])
table("Counted, without quarters seen before", [q for q in CNT if q not in ("2025Q3", "2026Q3")])
rest = [q for q in ok if q not in CNT]
if rest: table("Not counted (2019 to 2023)", rest)
table("All", ok)
print("\nLeaving out one quarter:", dict(collections.Counter(verdict([x for x in CNT if x != q]) for q in CNT)))
v = bar(CNT, H); print(f"One win flipped to a loss: {v[1] - 1} of {v[2]} (70% needs {-(-7 * v[2] // 10)}), last eight {v[3] - 1}")
D = [q for q in CNT if R[q] != R[back(q, 1)]]; print("Direction against last quarter:", sum((A[q]["OURS"] > R[back(q, 1)]) == (R[q] > R[back(q, 1)]) for q in D), "of", len(D))
E = [q for q in CNT if R[q] != A[q][H]]; print(f"Right side of {H}:", sum((A[q]["OURS"] > A[q][H]) == (R[q] > A[q][H]) for q in E), "of", len(E))
B = sorted(CNT, key=lambda q: -abs(R[q] / R[back(q, 1)] - 1))[:len(CNT) // 3]; print(f"Biggest third of moves: ours {avg(B, 'OURS'):.2f}%, hardest {avg(B, H):.2f}%, won {sum(miss(q, 'OURS') < miss(q, H) for q in B)} of {len(B)}")
print("\nquarter reported ours gap% hardest-gap% revenue/customs-reais")
for q in ok: print(q, f"{R[q]:7.1f} {A[q]['OURS']:7.1f} {(A[q]['OURS'] / R[q] - 1) * 100:7.1f} {(A[q][H] / R[q] - 1) * 100 if A[q][H] else float('nan'):7.1f} {R[q] / c(q, 'brl'):6.3f}", "" if q in CNT else "(not counted)")
