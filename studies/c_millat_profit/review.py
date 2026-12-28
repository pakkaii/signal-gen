"""Independent review, own code written from frozen_choices.json (score.py was read, not imported or copied).
Part 1 rebuilds the score. Part 2 adds the reviewer's simple forecasts; their list was committed before any was scored.
None uses the count of the quarter being forecast. Past counts are public, so a guess of volume may use them."""
import csv, datetime as dt, itertools, json, math, pathlib, re, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; F = json.loads((H / "frozen_choices.json").read_text("utf8")); M = H / "../c_millat"
D = dt.date.fromisoformat; i2q = lambda i: f"{i // 4}Q{i % 4 + 1}"; q2i = lambda q: int(q[:4]) * 4 + int(q[5]) - 1
G, S, P = {}, {}, {}
for r in csv.DictReader(open(H / "data/profit.csv")): i = q2i(r["quarter"]); G[i], S[i], P[i] = float(r["gross_profit"]), float(r["sales"]), D(r["authorised"])
mu = {r["month"]: int(r["units"]) for r in csv.DictReader(open(M / "units_monthly.csv", encoding="utf8"))}
U = {}
for i in G:
    k = [f"{i // 4}-{i % 4 * 3 + m:02d}" for m in (1, 2, 3)]
    if all(x in mu for x in k): U[i] = sum(mu[x] for x in k)
first = lambda i: dt.date(i // 4, i % 4 * 3 + 1, 1)
fday = lambda i, d=19: first(i + 1).replace(day=d)
def openpart(i):
    days = [first(i) + dt.timedelta(k) for k in range((first(i + 1) - first(i)).days)]
    return sum(not any(D(a) <= x <= D(b) for a, b in F["plant_stops"]) for x in days) / len(days)
OP = {i: openpart(i) for i in range(min(G), max(G) + 2)}
PX = {i: math.prod(v for q, v in F["price_index_steps"].items() if i >= q2i(q)) for i in OP}
TRUEP = {i: S[i] / U[i] for i in U}
TAX = {q2i(q): v for q, v in F["sales_tax_changes"].items()}
med = st.median

def frozen(i, g, s, u):
    """the 29 frozen forms; g, s: functions of the lag (1 = last quarter)"""
    av = lambda n, k=0, f=g: sum(f(j + k) for j in range(1, n + 1)) / n
    m4 = av(4) / av(4, 0, s); y2 = (g(4) + g(8)) / 2
    o = {"last": g(1), "yearago": g(4), "yearago_x_growth": g(4) * g(1) / g(5), "last_x_season": g(1) * med([g(4) / g(5), g(8) / g(9)]), "avg2y": y2,
         "yearago_x_growth4": g(4) * av(4) / av(4, 4), "half_last_yearago": (g(1) + g(4)) / 2, "half_avg4_avg2y": (av(4) + y2) / 2,
         "lastsales_x_margin4": s(1) * m4, "yearagosales_x_margin4": s(4) * m4, "avg4sales_x_lastmargin": av(4, 0, s) * g(1) / s(1),
         "yearagosales_x_lastmargin": s(4) * g(1) / s(1), "halfsales_x_margin4": (s(1) + s(4)) / 2 * m4, "yearagosales_x_growth_x_margin4": s(4) * s(1) / s(5) * m4}
    for n in (3, 4, 6, 8):
        o[f"avg{n}"] = av(n); o[f"half_yearago_avg{n}"] = (g(4) + av(n)) / 2; o[f"half_last_avg{n}"] = (g(1) + av(n)) / 2
        if n < 8: o[f"avg{n}_x_season"] = av(n) * med([g(4) / av(n, 4), g(8) / av(n, 8)])
    return o

def mine(i, g, s, u):
    """the reviewer's forms"""
    av = lambda n, k=0, f=g: sum(f(j + k) for j in range(1, n + 1)) / n
    y2, y3 = (g(4) + g(8)) / 2, (g(4) + g(8) + g(12)) / 3; m4 = av(4) / av(4, 0, s); o = {}
    # a. value of one tractor (last quarter; last four; latest price x four-quarter margin; latest price x eight-quarter margin) x a guess of volume from past counts
    val = {"ppt1": g(1) / u(1), "ppt4": av(4) / av(4, 0, u), "price_m4": s(1) / u(1) * m4, "price_m8": s(1) / u(1) * av(8) / av(8, 0, s)}
    vol = {"last": u(1), "yearago": u(4), "2y": (u(4) + u(8)) / 2, "3y": (u(4) + u(8) + u(12)) / 3, "half_last_yearago": (u(1) + u(4)) / 2, "yearago_x_growth4": u(4) * av(4, 0, u) / av(4, 4, u)}
    for n in (3, 4, 6, 8): vol[f"avg{n}"] = av(n, 0, u); vol[f"half_yearago_avg{n}"] = (u(4) + av(n, 0, u)) / 2; vol[f"half_2y_avg{n}"] = ((u(4) + u(8)) / 2 + av(n, 0, u)) / 2
    vol["avg4_x_season3"] = av(4, 0, u) * sum(u(4 * y) / av(4, 4 * y - 4, u) for y in (1, 2)) / 2
    for a, x in val.items():
        for b, y in vol.items(): o[f"{a}*{b}"] = x * y
    # b. season from three years
    o["avg3y"] = y3; o["mid3y"] = med([g(4), g(8), g(12)]); o["half_last_avg2y"] = (g(1) + y2) / 2; o["half_last_avg3y"] = (g(1) + y3) / 2
    o["avg4_x_season_mean2"] = av(4) * (g(4) / av(4, 4) + g(8) / av(4, 8)) / 2; o["avg8_x_season"] = av(8) * 4 * (g(4) + g(8)) / (4 * 2 * av(8))
    # c. named mixes and middles
    for n in (3, 4, 6, 8): o[f"half_avg3y_avg{n}"] = (y3 + av(n)) / 2; o[f"half_avg2y_avg{n}*"] = (y2 + av(n)) / 2; o[f"third_last_yearago_avg{n}"] = (g(1) + g(4) + av(n)) / 3
    o["mid4"] = med([g(j) for j in range(1, 5)]); o["mid8"] = med([g(j) for j in range(1, 9)])
    o["root_last_yearago"] = math.sqrt(g(1) * g(4)); o["root_yearago_avg4"] = math.sqrt(g(4) * av(4)); o["root_avg2y_avg4"] = math.sqrt(y2 * av(4))
    o["half_yearagosales_x_lastmargin_last"] = (s(4) * g(1) / s(1) + g(1)) / 2; o["half_yearagosales_x_lastmargin_avg4"] = (s(4) * g(1) / s(1) + av(4)) / 2
    return o

def table(day=19, forms=(frozen,), tags=("", "open", "price", "tax", "all"), tax=TAX, true=False, restated=False, pre="", drop=()):
    past, out = {}, {}
    for i in sorted(G):
        fd = fday(i, day); need = 14
        if any(i - j not in G or P[i - j] >= fd for j in range(1, need + 1)): continue
        row = {}
        for t in tags:
            def ad(j, o=t in ("open", "all"), p=t in ("price", "all")): return (OP[i] / OP[i - j] if o else 1) * (PX[i] / PX[i - j] if p else 1) * (TRUEP[i] / TRUEP[i - j] if true else 1)
            def g(j): return (2325603. if restated and i - j == q2i("2024Q3") and i >= q2i("2025Q1") else G[i - j]) * ad(j)
            s = lambda j: S[i - j] * ad(j); u = lambda j: U[i - j] * ad(j) if t != "price" else U[i - j]
            for f in forms:
                try: z = f(i, g, s, u)
                except ZeroDivisionError: z = {}
                for k, v in z.items():
                    k2 = pre + k + ("|" + t if t else "")
                    if t in ("tax", "all") and i in tax:
                        old = [r for d, r, w in past.get(k2, []) if d == tax[i] and w < fd]; past.setdefault(k2, []).append((tax[i], G[i] / v, P[i])); v *= med(old) if old else 1
                    row[k2] = v
        L = range(1, 5); row["MAIN"] = U[i] * sum(G[i - j] for j in L) / sum(U[i - j] for j in L)
        row["SIDE"] = U[i] * S[i - 1] / U[i - 1] * sum(G[i - j] for j in L) / sum(S[i - j] for j in L)
        out[i] = row
    return out

lead = lambda i, d=19: (P[i] - fday(i, d)).days
counted = lambda T, d=19: [i for i in T if lead(i, d) >= 1 and not 2020 <= i // 4 <= 2023]
def miss(T, C, k, m): return 100 * (sum(abs(T[i][k] - G[i]) for i in C) / sum(G[i] for i in C) if m == "main" else sum(abs(T[i][k] / G[i] - 1) for i in C) / len(C))
def won(T, C, k, h="MAIN"): return sum(abs(T[i][h] - G[i]) < abs(T[i][k] - G[i]) for i in C)
def word(T, C, k, m, x=0):
    n, w, l, a, b = len(C), won(T, C, k) - x, won(T, C[-8:], k) - x, miss(T, C, "MAIN", m), miss(T, C, k, m)
    return "too few" if n < 12 else "worth building" if w >= .7 * n and l >= 5 and a < b else "caution" if w >= .5 * n and a <= .9 * b else "skip"
rivals = lambda T, C: [k for k in T[C[0]] if k not in ("MAIN", "SIDE")]
hard = lambda T, C, m, K=None: min(K or rivals(T, C), key=lambda k: miss(T, C, k, m))
def show(t, T, C, K=None):
    print(t)
    for m in ("main", "second"):
        if not C: continue
        h = hard(T, C, m, K); l = C[-8:]
        print(f"  {m:6} {won(T, C, h):2d}/{len(C):2d} last8 {won(T, l, h)}  {miss(T, C, 'MAIN', m):5.1f}% v {miss(T, C, h, m):5.1f}%  {word(T, C, h, m):14} one win less: {word(T, C, h, m, 1):14} hardest {h}")

def part1():
    print("PART 1. REBUILD\nfigures: is each gross profit printed in its own report, with a cost that fits?")
    txt = {}; bad = []; n = 0; nums = lambda t: {int(re.sub(r"\D", "", x)) for x in re.findall(r"\d{1,3}(?:,\s?\d{3})+", t)}
    for r in csv.DictReader(open(H / "data/readings.csv", encoding="utf8")):
        p = M / "data/txt" / (r["file"][:-4] + ".txt"); N = txt.setdefault(r["file"], nums(p.read_text("utf8", "replace")) if p.exists() else set()); n += 1
        if abs(float(r["sales"]) - float(r["cost"]) - float(r["gross"])) > 5 or int(float(r["gross"])) not in N or int(float(r["cost"])) not in N: bad.append((r["file"], r["col"]))
    print(" ", n, "readings,", n - len(bad), "found in the report's own text; not found (scans or broken text):", bad)
    T = table(); C = counted(T); print(f"{len(T)} quarters, {len(C)} counted, lead {min(map(lead, C))} to {max(map(lead, C))}"); show("counted", T, C); show("all", T, list(T))
    print("last 8, signed misses in % (ours, hardest main, hardest second)"); a, b = hard(T, C, "main"), hard(T, C, "second")
    for i in C[-8:]: print("  ", i2q(i), P[i], *(f"{100 * (T[i][k] / G[i] - 1):+7.1f}" for k in ("MAIN", a, b)), "won", abs(T[i]["MAIN"] - G[i]) < abs(T[i][a] - G[i]), abs(T[i]["MAIN"] - G[i]) < abs(T[i][b] - G[i]))
    return T, C

NEWS = {"2017Q1", "2017Q2", "2017Q3", "2017Q4", "2018Q3", "2019Q4", "2024Q1", "2024Q3", "2024Q4", "2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3"}   # dated page speaks of tractors
def part2(T, C):
    print("\nPART 2. DAY OF THE COUNT"); un = [i for i in C if i < q2i("2017Q1")]
    print("counted quarters whose result came within 12 days of the 19th, with result day; * = dated page on tractors, + = page on cars only, blank = nothing")
    print("  ", " ".join(f"{i2q(i)}:{P[i].day}{'*' if i2q(i) in NEWS else '+' if i not in un else ''}" for i in C if lead(i) <= 12))
    show("without quarters before 2017 with a short lead", T, [i for i in C if not (i in un and lead(i) <= 12)])
    show("and without 2017 on, short lead, page on cars only", T, [i for i in C if lead(i) > 12 or i2q(i) in NEWS])
    show("only 2017 on (dated page on the association's figures)", T, [i for i in C if i not in un]); show("only quarters with a dated page on tractors", T, [i for i in C if i2q(i) in NEWS])
    show("only results more than 12 days after the 19th", T, [i for i in C if lead(i) > 12]); show("only short leads", T, [i for i in C if lead(i) <= 12])
    print("result as a share of tries if every unproven short quarter were lost to the rival, not dropped:")
    for m in ("main", "second"): h = hard(T, C, m); bad = [i for i in un if lead(i) <= 12]; w = sum(abs(T[i]["MAIN"] - G[i]) < abs(T[i][h] - G[i]) for i in C if i not in bad); print("  ", m, f"{w}/{len(C)} = {w / len(C):.0%}")

def part3():
    print("\nPART 3. FURTHER SIMPLE FORECASTS (reviewer)")
    T = table(forms=(frozen,)); X = table(forms=(mine,), pre="R_"); A = {i: {**T[i], **X[i]} for i in T if i in X}; C = counted(A)
    print(len([k for k in rivals(A, C) if k[:2] == "R_"]), "added;", len(C), "counted quarters")
    show("frozen list on the same quarters", A, C, [k for k in rivals(A, C) if k[:2] != "R_"]); show("reviewer's list alone", A, C, [k for k in rivals(A, C) if k[:2] == "R_"]); show("BOTH LISTS (sets grade A)", A, C)
    show("both, all quarters", A, list(A)); show("both, 2017 on", A, [i for i in C if i // 4 >= 2017]); show("both, without unproven short quarters", A, [i for i in C if not (i // 4 < 2017 and lead(i) <= 12)])
    seen = {q2i(q) for q in F["seen_before"]["partly_seen_quarters"]}; show("both, without the five partly seen", A, [i for i in C if i not in seen])
    for m in ("main", "second"):
        g = {}; K = rivals(A, C)
        for k in K: g.setdefault(word(A, C, k, m), []).append(k)
        print(m, "word if each were the judge:", {k: len(v) for k, v in g.items()}); [print("    not a pass:", k, f"{miss(A, C, k, m):.1f}% {won(A, C, k)}/{len(C)} {won(A, C[-8:], k)}/8") for w, v in g.items() if w != "worth building" for k in v[:12]]
        for k in sorted(K, key=lambda k: miss(A, C, k, m))[:10]: print(f"    {k:42} {miss(A, C, k, m):5.1f}% {won(A, C, k)}/{len(C)} {won(A, C[-8:], k)}/8 {word(A, C, k, m)}")
        d = {}
        for i in C: Z = [x for x in C if x != i]; d.setdefault(word(A, Z, hard(A, Z, m), m), []).append(i2q(i))
        print("   one quarter left out:", {k: (len(v), v if len(v) < 12 else "") for k, v in d.items()})
    print("own side form (latest price):"); [print("  ", m, f"{won(A, C, hard(A, C, m), 'SIDE')}/{len(C)} last8 {won(A, C[-8:], hard(A, C, m), 'SIDE')} {miss(A, C, 'SIDE', m):.1f}%") for m in ("main", "second")]
    print("\nVariants of the free steps, frozen list")
    B = table(tax={**TAX, q2i("2019Q3"): "rise"}); show("extra tax of July 2019 added", B, counted(B)); B = table(restated=True); show("restated July-September 2024 as year-ago figure", B, counted(B))
    B = table(tags=("", "open", "tax"), forms=(frozen, mine), true=True); show("bound, not a real forecast: rivals told the quarter's TRUE sales per tractor", B, counted(B))

if __name__ == "__main__":
    T, C = part1(); part2(T, C)
    if "--rivals" in sys.argv: part3()


def later():
    """after the scores above were seen: other days, and the proven quarters, with both lists"""
    print("\nLATER CHECKS (after the scores)")
    for d in (15, 21, 22):
        T, X = table(d), table(d, (mine,), pre="R_"); A = {i: {**T[i], **X[i]} for i in T if i in X}; show(f"both lists, forecast on day {d}", A, counted(A, d))
    T, X = table(), table(forms=(mine,), pre="R_"); A = {i: {**T[i], **X[i]} for i in T}; C = counted(A)
    show("both lists, only quarters where the day is proven for tractors or the lead is over 12 days", A, [i for i in C if lead(i) > 12 or i2q(i) in NEWS])
    print("one figure per page against the workbook (page, workbook):")
    y = lambda a, b: sum(v for k, v in mu.items() if a <= k <= b)
    for t, p, w in (("year to June 2017", 34491, y("2016-07", "2017-06")), ("December 2017", 3733, mu["2017-12"]), ("July-September 2018", 10014, y("2018-07", "2018-09")), ("September 2024", 743, mu["2024-09"]), ("July-November 2024", 5421, y("2024-07", "2024-11")),
                    ("December 2024", 4686, mu["2024-12"]), ("September 2025", 620, mu["2025-09"]), ("July-November 2025", 6485, y("2025-07", "2025-11")), ("December 2025", 2027, mu["2025-12"])): print("  ", t, p, w)
if __name__ == "__main__" and "--rivals" in sys.argv: later()
