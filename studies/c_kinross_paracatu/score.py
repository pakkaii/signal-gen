"""Scorer. Reads exports.csv and revenue.csv only. Rules: frozen_choices.json."""
import csv
from collections import defaultdict
EX = {r["month"]: r for r in csv.DictReader(open("exports.csv", encoding="utf-8"))}
F = defaultdict(dict)
for r in csv.DictReader(open("revenue.csv", encoding="utf-8")):
    assert r["period"] not in F[r["measure"]], r
    F[r["measure"]][r["period"]] = float(r["value"])
S, OZ, PR = F["metal_sales"], F["oz_sold"], F["oz_produced"]
GUIDE = {"2023": 580000, "2024": 510000, "2025": 585000, "2026": 600000}   # guidance.csv has the links
Q = [f"{y}Q{q}" for y in range(2015, 2027) for q in range(1, 5)][:47]
def back(p, n): return Q[Q.index(p) - n] if Q.index(p) >= n else None
def months(p): y, q = int(p[:4]), int(p[-1]); return [f"{y}M{m:02d}" for m in range(3 * q - 2, 3 * q + 1)]
def usd(k): return float(EX[k]["export_usd_fob"]) / 1e6
def price(p): return sum(float(EX[k]["gold_price_usd_oz"]) for k in months(p)) / 3
E3 = {p: sum(usd(k) for k in months(p)) for p in Q}
E2 = {p: sum(usd(k) for k in months(p)[:2]) for p in Q}
EL = {p: .5 * usd(months(back(p, 1))[2]) + usd(months(p)[0]) + usd(months(p)[1]) + .5 * usd(months(p)[2]) for p in Q[1:]}
EO = {p: sum(usd(k) * 1e6 / float(EX[k]["gold_price_usd_oz"]) for k in months(p)) for p in Q}   # raw ounces implied by dollars
def ratio(num, den, p, n):
    ps = [back(p, i) for i in range(1, n + 1)]
    return None if any(x is None or x not in num or x not in den for x in ps) else sum(num[x] for x in ps) / sum(den[x] for x in ps)
def mul(a, b): return None if a is None or b is None else a * b
def lagv(d, p, n): return d.get(back(p, n))
def avg4(d, p):
    v = [lagv(d, p, i) for i in range(1, 5)]
    return None if None in v else sum(v) / 4
def guide(p, rest):
    g, q = GUIDE.get(p[:4]), int(p[-1])
    if g is None: return None
    return (g - sum(PR[f"{p[:4]}Q{i}"] for i in range(1, q))) / (5 - q) if rest else g / 4
def dollars(p):
    P = price(p) / 1e6
    g = lagv(S, p, 1) / lagv(S, p, 5) * lagv(S, p, 4) if lagv(S, p, 5) and lagv(S, p, 4) else None
    return {"MAIN": mul(E3[p], ratio(S, E3, p, 4)), "S1_last_ratio": mul(E3[p], ratio(S, E3, p, 1)),
            "S2_half_month_lag": mul(EL.get(p), ratio(S, EL, p, 4)), "S3_ratio_one": E3[p], "T_two_months": mul(E2[p], ratio(S, E2, p, 4)),
            "R1_last_quarter": lagv(S, p, 1), "R2_year_ago": lagv(S, p, 4), "R3_year_ago_growth": g,
            "R4_last_oz_x_price": mul(lagv(OZ, p, 1), P), "R5_year_ago_oz_x_price": mul(lagv(OZ, p, 4), P),
            "R6_avg4_oz_x_price": mul(avg4(OZ, p), P), "R7_last_produced_x_price": mul(lagv(PR, p, 1), P),
            "R8_guidance_quarter_x_price": mul(guide(p, False), P), "R9_guidance_rest_x_price": mul(guide(p, True), P)}
def ounces(p):
    return {"MAIN": mul(EO[p], ratio(OZ, EO, p, 4)), "R1_last_quarter": lagv(OZ, p, 1), "R2_year_ago": lagv(OZ, p, 4),
            "R6_avg4": avg4(OZ, p), "R7_last_produced": lagv(PR, p, 1), "R8_guidance_quarter": guide(p, False), "R9_guidance_rest": guide(p, True)}
OUT = lambda p: not "2020" <= p[:4] <= "2023"
def run(name, A, fc, scored, extra):
    M = {p: {k: abs(v / A[p] - 1) for k, v in fc(p).items() if v is not None} for p in scored}
    main_riv = [k for k in next(iter(reversed(M.values()))) if k[0] == "R" and k[:2] not in ("R8", "R9")]
    common = [p for p in scored if OUT(p) and all(k in M[p] for k in main_riv)]
    avg = {k: sum(M[p][k] for p in common) / len(common) for k in main_riv}
    hard = min(avg, key=avg.get)
    print(f"\n===== {name}: {len(scored)} quarters {scored[0]} to {scored[-1]}; ranking of rivals on {len(common)} quarters outside 2020-2023")
    for k in sorted(avg, key=avg.get): print(f"   {k:28s}{avg[k]*100:7.2f}%")
    print("hardest:", hard)
    sets = {"all": scored, "outside 2020-23": [p for p in scored if OUT(p)], "last 8": scored[-8:], "before 2020": [p for p in scored if p < "2020"],
            "2020-23": [p for p in scored if not OUT(p)], "2024 on": [p for p in scored if p >= "2024"], **extra}
    keys = [k for k in M[scored[-1]]]
    for s, ps in sets.items():
        print(f"\n-- {s} ({len(ps)}): miss of each, and of MAIN and wins of MAIN on the same quarters")
        for k in keys:
            pk = [p for p in ps if k in M[p]]
            if not pk: continue
            m = sum(M[p][k] for p in pk) / len(pk); mm = sum(M[p]["MAIN"] for p in pk) / len(pk)
            print(f"   {k:28s}{m*100:7.2f}%   MAIN {mm*100:6.2f}%  won {sum(M[p]['MAIN'] < M[p][k] for p in pk):2d} of {len(pk)}{'   <- hardest' if k == hard else ''}")
    print("\nquarter  reported   MAIN  miss    hardest  miss")
    for p in scored:
        f = fc(p); h = f.get(hard)
        print(f"{p} {A[p]:9.1f} {f['MAIN']:9.1f} {100*(f['MAIN']/A[p]-1):+6.1f}% " + (f"{h:9.1f} {100*(h/A[p]-1):+6.1f}%  {'won' if M[p]['MAIN'] < M[p][hard] else 'lost'}" if h else "  no rival"))
    return M, hard
if __name__ == "__main__":
    sc = [p for p in Q if p >= "2018Q1"]
    run("METAL SALES, US$ million", S, dollars, sc, {"outside 2020-23, without 2018": [p for p in sc if OUT(p) and p >= "2019"]})
    run("SIDE VIEW: OUNCES SOLD", OZ, ounces, [p for p in Q if p >= "2016Q1"], {"2018 on, outside 2020-23": [p for p in sc if OUT(p)]})
    print("\nreported sales / export dollars by quarter:", " ".join(f"{p}:{S[p]/E3[p]:.2f}" for p in Q if p in S))
