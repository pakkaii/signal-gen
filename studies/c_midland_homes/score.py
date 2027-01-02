"""Scores frozen_choices.json. Reads data/segment.csv, data/registry.csv (local) and c_hkex/turnover_daily.csv. Prints averages and wins only; half by half goes to data/out_periods.csv (local)."""
import csv, itertools, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
rd = lambda p: list(csv.DictReader(open(H / p, encoding="utf-8")))
T = lambda y, h: 2 * y + h - 1                       # half-year number; h = 1 or 2
nm = lambda t: f"{t // 2}H{t % 2 + 1}"
mean = lambda x: sum(x) / len(x)
COL = sys.argv[1] if len(sys.argv) > 1 else "residential"
P = {(r["period"], r["column"]): float(r[COL]) for r in rd("data/segment.csv") if r[COL]}
R, out5 = {}, set()
for y in range(2007, 2027):
    a = P.get((f"{y}H1", "cur"), P.get((f"{y + 1}H1", "prev")) if y == 2007 else None)
    f = P.get((f"{y}FY", "cur"))
    if a: R[T(y, 1)] = a
    if a and f: R[T(y, 2)] = f - a
    for k, hs in ((f"{y}H1", (1,)), (f"{y}FY", (1, 2))):        # 5% rule: later restatement of the same column
        k2 = f"{y + 1}{k[4:]}"
        if (k, "cur") in P and (k2, "prev") in P and abs(P[(k2, "prev")] / P[(k, "cur")] - 1) >= .05: out5 |= {T(y, h) for h in hs}
LAST = T(2026, 1)
assert max(R) <= LAST
reg = {(int(r["year"]), int(r["month"])): {k: float(v) for k, v in r.items() if k not in ("year", "month") and v} for r in rd("data/registry.csv")}
assert max(reg) <= (2026, 6)
val = {"w2": lambda m: m["used_v"] + 2 * m["new_v"], "w1": lambda m: m["used_v"] + m["new_v"], "w3": lambda m: m["used_v"] + 3 * m["new_v"], "used": lambda m: m["used_v"],
       "res_v": lambda m: m["res_v"], "res_n": lambda m: m["res_n"], "all_v": lambda m: m["all_v"], "all_n": lambda m: m["all_n"]}


def months(t, shift, n=6):
    y, m = t // 2, 1 + 6 * (t % 2) + shift
    return [(y + (m + i - 1) // 12, (m + i - 1) % 12 + 1) for i in range(n)]


def W(t, k, shift=1, n=6): return sum(val[k](reg[x]) for x in months(t, shift, n))


day = {}
for r in rd("../c_hkex/turnover_daily.csv"):
    y, m = int(r["date"][:4]), int(r["date"][5:7]); t = T(y, 1 if m < 7 else 2)
    if t <= LAST: day.setdefault(t, []).append(float(r["turnover_hkd"]))
turn = {t: mean(v) for t, v in day.items()}


def rate(t, k, back, shift): return sum(R[t - i] for i in back) / sum(W(t - i, k, shift) for i in back)


def ours(t):
    five = lambda k: 1.2 * W(t, k, 1, 5)
    o = {"OURS": rate(t, "w2", (1, 2), 1) * five("w2")}
    o["B1 new homes weigh 1"] = rate(t, "w1", (1, 2), 1) * five("w1")
    o["B2 new homes weigh 3"] = rate(t, "w3", (1, 2), 1) * five("w3")
    o["B3 used homes only"] = rate(t, "used", (1, 2), 1) * five("used")
    o["B4 no shift"] = rate(t, "w2", (1, 2), 0) * W(t, "w2", 0)
    o["B5 no shift, no weight"] = rate(t, "w1", (1, 2), 0) * W(t, "w1", 0)
    o["B6 rate of the last half only"] = rate(t, "w2", (1,), 1) * five("w2")
    o["B7 rate of a year ago"] = rate(t, "w2", (2,), 1) * five("w2")
    o["B8 rate of the last four halves"] = rate(t, "w2", (1, 2, 3, 4), 1) * five("w2")
    o["B9 number of homes"] = rate(t, "res_n", (1, 2), 1) * five("res_n")
    o["B10 value of all building units, no shift"] = rate(t, "all_v", (1, 2), 0) * W(t, "all_v", 0)
    o["B11 year ago x growth of home value, no shift"] = R[t - 2] * W(t, "res_v", 0) / W(t - 2, "res_v", 0)
    o["B12 half the move"] = (o["OURS"] + (R[t - 1] + R[t - 2]) / 2) / 2
    if t < LAST: o["B13 all six months, a month later"] = rate(t, "w2", (1, 2), 1) * W(t, "w2", 1, 6)
    return o


LAG = {"home value of the half before": "res_v", "home number of the half before": "res_n", "all property deals of the half before": "all_v"}


def bases(J, t):
    av = lambda rs, least=1: (lambda x: mean(x) if len(x) >= least else None)([J[r] for r in rs if r in J])
    b = {"last half": J[t - 1], **{f"average of last {n}": av(range(t - n, t), min(n, 4)) for n in (2, 3, 4, 6, 8)},
         "year ago": J[t - 2], "same half, 2 years": av([t - 2, t - 4]), "same half, 3 years": av([t - 2, t - 4, t - 6]),
         "year ago x latest growth": J[t - 2] * J[t - 1] / J[t - 3], "last half x season": J[t - 1] * J[t - 2] / J[t - 3]}
    b.update({f"half {x}, half {y}": (b[x] + b[y]) / 2 for x, y in itertools.combinations(list(b), 2)})
    return b


def rivals(t):
    out = {}
    hist = [r for r in range(t - 8, t) if r in R]
    mv = {"as it is": lambda r: 1}
    mv["share turnover"] = lambda r: turn[t] / turn[r]
    for n, k in LAG.items(): mv[n] = lambda r, k=k: W(t - 1, k, 0) / W(r - 1, k, 0)
    for n, f in list(mv.items()):
        if n != "as it is": mv[n + ", half"] = lambda r, f=f: 1 + (f(r) - 1) / 2
    for n, f in mv.items():
        for b, v in bases({r: R[r] * f(r) for r in hist}, t).items(): out[(b, n)] = v
    return out


def totals(t):
    out = {}
    for n, k in {"this half's value of all property deals": "all_v", "this half's number of all property deals": "all_n"}.items():
        for b, v in bases({r: R[r] * W(t, k, 0) / W(r, k, 0) for r in range(t - 8, t) if r in R}, t).items():
            if not b.startswith("half "): out[(b, n)] = v
    return out


def verdict(w, n, l8, mo, mr):
    if n < 12: return "too few"
    f = lambda w, l: w / n >= .7 and l >= 5 and mo < mr
    if f(w, l8): return "worth building" if f(w - 1, l8 - 1) else "caution (one flipped win loses the bar)"
    return "caution" if mo <= .9 * mr and w / n >= .5 else "skip"


def main():
    rows = []
    for t in range(T(2010, 1), LAST + 1):
        bad = sorted({t, t - 1, t - 2} & out5)
        rows.append(dict(t=t, act=R[t], mid=2020 <= t // 2 <= 2023, out=bool(bad), f=ours(t), r=rivals(t), s=totals(t)))
    C = [r for r in rows if not r["mid"] and not r["out"]]
    print("column:", COL, "| halves", len(rows), "| counted", len(C), "| taken out by the 5% rule outside 2020 to 2023:", sum(r["out"] and not r["mid"] for r in rows), "| restated by 5% or more:", len(out5))
    print("rivals without this half's Registry figures:", len(C[0]["r"]), "+ the average of the two hardest")
    miss = lambda Z, f, m: mean([abs(f(r) - r["act"]) / (r["act"] if m == 0 else 1) for r in Z]) / (1 if m == 0 else mean([r["act"] for r in Z]))
    O = lambda r: r["f"]["OURS"]
    hard = []
    for m in (0, 1):
        names = [n for n in C[0]["r"] if n[0] != "average of the two hardest"]
        rank = sorted(names, key=lambda n: miss(C, lambda r: r["r"][n], m))
        a = rank[0]; b = next(n for n in rank if n[0] != a[0]); duo = ("average of the two hardest", f"{a} + {b}")
        for r in rows: r["r"][duo] = (r["r"][a] + r["r"][b]) / 2
        h = min([a, duo], key=lambda n: miss(C, lambda r: r["r"][n], m)); hard.append(h)
        rs = sorted(C[0]["s"], key=lambda n: miss(C, lambda r: r["s"][n], m)); s = rs[0]
        print(f"\n== measure {m + 1}: {'share of the half itself' if m == 0 else 'share of the average half'} ==\nhardest rival: {h}")
        for n in rank[:6]: print(f"   {100 * miss(C, lambda r: r['r'][n], m):5.1f}%  {n[0]} | {n[1]}")
        print("   plain: " + ", ".join(f"{n} {100 * miss(C, lambda r: r['r'][(n, 'as it is')], m):.1f}%" for n in ("last half", "year ago", "average of last 2", "average of last 4")))
        bw = {}
        for n in names:
            w = [abs(O(r) - r["act"]) < abs(r["r"][n] - r["act"]) for r in C]; v = verdict(sum(w), len(w), sum(w[-8:]), miss(C, O, m), miss(C, lambda r: r["r"][n], m)); bw[v] = bw.get(v, 0) + 1
        print("   verdicts if each rival in turn were the judge:", bw)

        def line(t, Z, f=O, g=None):
            g = g or (lambda r: r["r"][h])
            if not Z: return
            w = [abs(f(r) - r["act"]) < abs(g(r) - r["act"]) for r in Z]; mo, mr = miss(Z, f, m), miss(Z, g, m)
            print(f"  {t:<50} {sum(w):>2} of {len(w):<2} last8 {sum(w[-8:])}  {100 * mo:5.1f}% v {100 * mr:5.1f}%  {verdict(sum(w), len(w), sum(w[-8:]), mo, mr)}")
        line("VERDICT: ours v hardest rival", C)
        line("SECOND QUESTION: ours v hardest total-deals forecast", C, g=lambda r: r["s"][s]); print("      that is:", s)
        line("  that one v hardest rival", C, f=lambda r: r["s"][s])
        print(" views")
        for t, Z in {"last 8": C[-8:], "2010 to 2019": [r for r in C if r["t"] < T(2020, 1)], "since 2024": [r for r in C if r["t"] >= T(2024, 1)], "2020 to 2023 (not counted)": [r for r in rows if r["mid"]],
                     "without 2018": [r for r in C if r["t"] // 2 != 2018], "without halves whose group revenue was seen": [r for r in C if r["t"] < T(2023, 1)],
                     "first halves": [r for r in C if r["t"] % 2 == 0], "second halves": [r for r in C if r["t"] % 2]}.items(): line(t, Z)
        lo = {}
        for i in range(len(C)):
            Z = C[:i] + C[i + 1:]; w = [abs(O(r) - r["act"]) < abs(r["r"][h] - r["act"]) for r in Z]
            v = verdict(sum(w), len(w), sum(w[-8:]), miss(Z, O, m), miss(Z, lambda r: r["r"][h], m)); lo[v] = lo.get(v, 0) + 1
        print(" leaving out any one half:", lo)
        print(" grade B: each shorter form v hardest rival")
        for n in C[0]["f"]: line(n, [r for r in C if n in r["f"]], f=lambda r: r["f"][n])
        print(" grade B: ours v each shorter form")
        for n in C[0]["f"]:
            if n != "OURS": line(n, [r for r in C if n in r["f"]], g=lambda r: r["f"][n])
    with open(H / f"data/out_periods_{COL}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); fn = list(C[0]["f"]); w.writerow(["half", "counted", "actual", *fn, "hard1", "hard2"])
        for r in rows: w.writerow([nm(r["t"]), not r["mid"] and not r["out"], round(r["act"]), *[round(r["f"].get(n, 0)) for n in fn], *[round(r["r"][h]) for h in hard]])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main()
