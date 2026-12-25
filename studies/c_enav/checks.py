"""After-the-fact checks. They cannot change the verdict."""
import random, statistics as st
import xlrd
import score as s

C, HARD = s.counted, "price_x_last_traffic"
def show(name, f, hard=lambda p: s.miss(p, HARD)):
    m = {p: abs(f[p] / s.rev[p] - 1) * 100 for p in f}
    print(f"{name}: {len(m)} quarters, average miss {sum(m.values())/len(m):.2f}%, wins {sum(m[p] < hard(p) for p in m)}; largest {max(m.values()):.2f}%")
def co(p):
    c = [s.miss(p, n) for n in s.CO if n in s.F[p]]; return min(c)
def one(p):   # one company number named without hindsight: its early traffic if there is one, else its guidance
    n = "price_x_company_early_traffic"; return s.miss(p, n if n in s.F[p] else "price_x_guidance")

show("main", {p: s.F[p]["MAIN"] for p in C})
print("against one company number chosen without hindsight (early traffic, else guidance): won", sum(s.miss(p, "MAIN") < one(p) for p in C), "of 11, last 8:", sum(s.miss(p, "MAIN") < one(p) for p in C[-8:]), f"; its miss {sum(map(one, C))/11:.2f}%, last 8 {sum(map(one, C[-8:]))/8:.2f}%")
print("side versions against the closer company number:", {v: (sum(s.miss(p, v) < co(p) for p in C), sum(s.miss(p, v) < co(p) for p in C[-8:])) for v in ("S1", "S2", "S3")}, "of 11 and of the last 8")
f = {p: s.units(p) * s.rate[s.q(p)[0]] * s.ratio[s.back(p, 2) if p[5] == "1" else s.F[p]["last"]] / 1e6 for p in C}
show("first quarters use the ratio of the third quarter (if the full-year figure were not out by 25 April)", f)
f = {p: s.units(s.back(p, 4)) * s.units(p, 1) / s.units(s.back(p, 4), 1) * s.rate[s.q(p)[0]] * s.ratio[s.F[p]["last"]] / 1e6 for p in C}
show("only the first month used", f)
# values in the monthly follow-up files against today's dashboard file
def follow(fn):
    sh = xlrd.open_workbook(fn).sheet_by_name("italy_li"); head = sh.row_values(2); out = {}
    for c, h in enumerate(head):
        if "Actual" in str(h) and str(h)[:4].isdigit():
            for r in range(4, 16):
                v = sh.cell_value(r, c)
                if isinstance(v, float) and v: out[int(h[:4]), r - 3] = v
    return out
A = {n: follow(f"data/{n}.xls") for n in ("mon_2025_12", "mon_2026_09", "mon_2026_11")}
for n, d in A.items():
    e = [abs(v / s.su[k] - 1) * 100 for k, v in d.items() if k in s.su]
    print(n, "months compared with today's file:", len(e), f"largest gap {max(e):.3f}%")
o = [k for k in A["mon_2025_12"] if k in A["mon_2026_11"]]
print("December 2025 issue against November 2026 issue:", len(o), "months in both, changed:", sum(abs(A["mon_2025_12"][k] - A["mon_2026_11"][k]) > .5 for k in o))
f = {}
for p in C:
    src = A["mon_2025_12"] if p < "2026" else A["mon_2026_11"]; l = s.F[p]["last"]
    sl = A["mon_2025_12"] if l < "2026" else A["mon_2026_11"]
    if all(k in src for k in s.months(p)) and all(k in sl for k in s.months(l)):
        f[p] = sum(src[k] for k in s.months(p)) * s.rate[s.q(p)[0]] * s.rev[l] / sum(sl[k] for k in s.months(l)) / s.rate[s.q(l)[0]]
show("follow-up files instead of the dashboard file", f)
random.seed(1); w = [sum(abs(s.F[p]["MAIN"] * (1 + random.gauss(0, .01)) / s.rev[p] - 1) * 100 < co(p) for p in C) for _ in range(5000)]
print("1% random error, against the closer company number: middle wins", st.median(w), "of 11")
r = [s.ratio[p] for p in s.ratio if p >= "2022Q1"]; print(f"ratio since 2022: {min(r):.4f} to {max(r):.4f}", {k: round(sum(s.ratio[p] for p in s.ratio if p >= '2022' and p[5] == k) / len([p for p in s.ratio if p >= '2022' and p[5] == k]), 4) for k in "1234"})
print("signed misses of main:", [round((s.F[p]["MAIN"] / s.rev[p] - 1) * 100, 2) for p in C])
g = {p: (s.rev[p] / s.rev[s.back(p, 4)] - 1) * 100 for p in C}; print("growth on a year earlier:", {p: round(v, 1) for p, v in g.items()})
# 2019, comparatives only, for information
Y = {r["period"]: float(r["ytd_eur_m"]) for r in s.rd("revenue.csv") if r["period"] < "2020"}
R = {f"2019Q{k}": Y[f"2019Q{k}"] - (Y[f"2019Q{k-1}"] if k > 1 else 0) for k in range(1, 5)}
print("2019 (comparatives, not counted): ratios", {p: round(v * 1e6 / (s.units(p) * s.rate[2019]), 4) for p, v in R.items()}, "misses with last quarter's ratio", [round((s.units(f"2019Q{k}") * R[f"2019Q{k-1}"] / s.units(f"2019Q{k-1}") / R[f"2019Q{k}"] - 1) * 100, 2) for k in (2, 3, 4)])
# live, two of three months in print
p, ya = "2026Q4", "2025Q4"; U = s.units(ya) * s.units(p, 2) / s.units(ya, 2)
print("LIVE Q4 2026 with October and November only: growth so far", f"{(s.units(p, 2)/s.units(ya, 2)-1)*100:.1f}%", "EUR m:", {"main ratio": round(U * s.rate[2026] * s.ratio["2026Q3"] / 1e6, 1), "year-ago ratio": round(U * s.rate[2026] * s.ratio[ya] / 1e6, 1)}, "year ago", round(s.rev[ya], 1))
