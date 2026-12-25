"""score.py with amendment A1: January to June 2018 were never rewritten by CCU (see frozen_amendment.json)."""
import csv, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
FIG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else H / "figures.csv"
SIG = {r["quarter"]: {k: float(v) for k, v in r.items() if k not in ("quarter", "close_date") and v} for r in csv.DictReader(open(H / "signals.csv"))}
F = {r["quarter"]: r for r in csv.DictReader(open(FIG, encoding="utf-8"))}


def back(q, n):
    i = int(q[:4]) * 4 + int(q[5]) - 1 - n
    return f"{i // 4}Q{i % 4 + 1}"


S = {q: float(r["segment_quarter"]) for q, r in F.items() if r["segment_quarter"]}
Y = {q: float(r["argentina_ytd"]) for q, r in F.items() if r["argentina_ytd"]}
IAS = lambda q: q >= "2018Q3"
Aq = {q: Y[q] - (0 if q[5] == "1" else Y[back(q, 1)]) for q in Y if q[5] == "1" or back(q, 1) in Y}


def level_end(q):
    return SIG[q]["level_end"]


def ytd_real(y, q):
    """printed year to date through q, in units of constant purchasing power"""
    if q[:4] == "2018" and IAS(q):      # A1: first half stays at its own average level, only July onward was rewritten
        return ytd_real(y, "2018Q2") + (y[q] - y["2018Q2"]) / level_end(q)
    if IAS(q):
        return y[q] / level_end(q)
    qs = [f"{q[:4]}Q{k}" for k in range(1, int(q[5]) + 1)]
    return sum((y[x] - (0 if x[5] == "1" else y[back(x, 1)])) / SIG[x]["level_avg"] for x in qs)


def own_real(y, q):
    """own sales of quarter q in constant purchasing power"""
    r = ytd_real(y, q)
    return r if q[5] == "1" else r - ytd_real(y, back(q, 1))


def rewritten(y, p, L):
    """year to date printed at p, as it will stand at level L"""
    if p == "2018Q2":
        return y[p]
    if p == "2018Q3":
        return y["2018Q2"] + (y[p] - y["2018Q2"]) * L / level_end(p)
    return ytd_real(y, p) * L


def forecasts(q):
    p, p4, p5 = back(q, 1), back(q, 4), back(q, 5)
    L, first = level_end(q), q[5] == "1"
    out = {}
    g = ytd_real(Y, p) / ytd_real(Y, p5)
    g2 = own_real(Y, p) / own_real(Y, p5)
    base = 0 if first else rewritten(Y, p, L)
    printed = 0 if first else Y[p]
    R = {x: S[x] - Aq[x] for x in (p, p4, p5)}
    gr = min(2, max(0.5, R[p] / R[p5])) if R[p] > 0 and R[p5] > 0 else 1
    rest = R[p4] * gr
    own = own_real(Y, p4)
    out["MAIN"] = base - printed + own * g * L + rest
    out["V1"] = base - printed + own * L + rest
    out["V2"] = base - printed + own * g2 * L + rest
    T = {}
    for x in sorted(S):
        T[x] = S[x] + (0 if x[5] == "1" else T.get(back(x, 1), float("nan")))
    out["V3"] = (0 if first else rewritten(T, p, L) - T[p]) + own_real(T, p4) * ytd_real(T, p) / ytd_real(T, p5) * L
    out["R1"], out["R2"], out["R3"] = S[p], S[p4], S[p4] * S[p] / S[p5]
    if back(q, 8) in S:
        out["R4"] = (S[p4] + S[back(q, 8)]) / 2
    s, s4 = SIG[q], SIG[p4]
    local = Aq[p4] / (s4["close_clp"] if IAS(p4) else s4["rate_avg"])
    out["R5"] = local * s["cpi_avg"] / (s4["cpi_end"] if IAS(p4) else s4["cpi_avg"]) * s["rate_avg"] + R[p4]
    out["R6"] = own * g * s["level_avg"] + rest
    out["C"] = own * g * L + rest
    return out


NAMES = ["MAIN", "V1", "V2", "V3", "R1", "R2", "R3", "R4", "R5", "R6", "C"]
P = {}
for q in sorted(S):
    if q >= "2018Q3":
        try:
            P[q] = forecasts(q)
        except KeyError as e:
            print("not scored", q, "missing", e)
miss = {q: {n: abs(v - S[q]) / abs(S[q]) * 100 for n, v in P[q].items()} for q in P}
counted = [q for q in P if "2018Q4" <= q <= "2019Q4" or q >= "2024Q1"]
SETS = {"counted (outside 2020-2023, without 2018Q3)": counted, "with 2018Q3": [q for q in P if q < "2020" or q >= "2024"], "all": list(P),
        "last 8": counted[-8:], "2018Q4-2019": [q for q in counted if q < "2020"], "2024-2026": [q for q in counted if q >= "2024"],
        "counted, second to fourth quarters": [q for q in counted if q[5] != "1"], "counted, first quarters": [q for q in counted if q[5] == "1"],
        "counted, reset beyond 10%": [q for q in counted if q[5] != "1" and abs(SIG[q]["reset"] - 1) > .1], "2020-2023": [q for q in P if "2020" <= q < "2024"]}
mean = lambda x: sum(x) / len(x) if x else float("nan")
hard = min(["R1", "R2", "R3", "R4", "R5", "R6"], key=lambda r: mean([miss[q].get(r, 1e9) for q in counted]))
print("hardest rival on counted quarters:", hard)
for name, qs in SETS.items():
    print(f"\n{name}: {len(qs)} quarters; average miss in % of reported segment sales, (quarters MAIN is closer)")
    for n in NAMES:
        ok = [q for q in qs if n in miss[q]]
        w = sum(miss[q]["MAIN"] < miss[q][n] for q in ok)
        print(f"  {n:5s} {mean([miss[q][n] for q in ok]):7.2f}" + ("" if n == "MAIN" else f"   ({w} of {len(ok)})") + ("  <- hardest rival" if n == hard else ""))
print("\nquarter  reported   main    miss%  " + "  ".join(f"{n:>6s}" for n in NAMES[1:]))
for q in P:
    print(q, f"{S[q]:9,.0f} {P[q]['MAIN']:9,.0f} {miss[q]['MAIN']:6.1f}  " + "  ".join(f"{miss[q].get(n, float('nan')):6.1f}" for n in NAMES[1:]))
right = [(P[q]["MAIN"] - S[back(q, 1)]) * (S[q] - S[back(q, 1)]) > 0 for q in counted]
print(f"\nright direction against last quarter (information only): {sum(right)} of {len(right)}")
with open(FIG.parent / "forecasts_amended.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["quarter", "reported"] + NAMES)
    for q in P:
        w.writerow([q, S[q]] + [round(P[q][n], 1) if n in P[q] else "" for n in NAMES])
