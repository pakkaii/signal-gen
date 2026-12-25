"""Independent rebuild of the Vestas test, written from frozen_choices.json (not from score.py).
Reads the same input files. Changes no verdict. Run: python -I -X utf8 review.py > out_review.txt"""
import csv, math, os, datetime as dt
from collections import OrderedDict
HERE = os.path.dirname(os.path.abspath(__file__))
def table(name):
    with open(os.path.join(HERE, name), encoding="utf8") as f: return list(csv.DictReader(f))
def shift(p, n):
    y, q = int(p[:4]), int(p[5]); t = y * 4 + q - 1 + n
    return f"{t // 4}Q{t % 4 + 1}"
def qr(a, b):
    out = []
    while a <= b: out.append(a); a = shift(a, 1)
    return out
def fday(p):                       # first day after the quarter ends
    y, q = int(p[:4]), int(p[5])
    return dt.date(y + 1, 1, 1) if q == 4 else dt.date(y, 3 * q + 1, 1)
mean = lambda v: sum(v) / len(v)

REV, SRV, GP, EB, REL = {}, {}, {}, {}, {}
for r in table("figures.csv"):
    p = r["period"]; REV[p] = float(r["revenue"]); SRV[p] = float(r["service_revenue"]); GP[p] = float(r["gross_profit"]); EB[p] = float(r["ebit_bsi"])
    REL[p] = r["release_date"]
GM = {p: 100 * GP[p] / REV[p] for p in REV}
MW, ASP, AM = {}, {}, {}
for r in table("orders.csv"): MW[r["period"]], ASP[r["period"]], AM[r["period"]] = float(r["mw"]), float(r["asp"]), float(r["americas_share"])
BLG = {r["period"]: float(r["turbine_backlog_meur"]) for r in table("backlog.csv")}
ST = {r["period"]: float(r["index"]) for r in table("steel.csv")}
USD = {r["period"]: float(r["eurusd"]) for r in table("eurusd.csv")}
GUI = [dict(y=int(r["year"]), d=dt.date.fromisoformat(r["in_force_from"]), rl=float(r["rev_low"]), rh=float(r["rev_high"] or r["rev_low"]),
            el=float(r["ebit_low"]), eh=float(r["ebit_high"] or r["ebit_low"])) for r in table("guidance.csv")]

DEF = dict(steel=.15, late=.5, months=2, off=3900, offq=12, am=None, fx=True, few=.5, bmin=0.0, bmax=1.0)
# am: function (order quarter, forecast quarter) -> share

def price(q, o):
    """euros per MW of the slice of the backlog that leaves in quarter q"""
    e = shift(q, -1); back = BLG[e]
    i = qr("2020Q4", e).__len__() - 1 if e >= "2020Q4" else -1
    if 0 <= i < o["offq"]: back -= o["off"] * (1 - i / o["offq"])
    out = sum(REV[shift(e, -n)] - SRV[shift(e, -n)] for n in range(4)) * o["months"] / 4
    # walk from the newest order back; keep the part lying between (backlog - half a year) and the whole backlog
    top, start = back, max(0, back - out); got = 0; val = cap = 0; p = e; age = 0
    while got < top - 1e-9:
        if p not in MW: return None
        worth = MW[p] * ASP[p]; use = max(0, min(got + worth, top) - max(got, start))
        if use:
            a = o["am"](p, q) if o["am"] else AM[p]
            val += use * ((1 + a * (USD[p] / 1.2 - 1)) if o["fx"] else 1); cap += use / ASP[p]; age += use * (int(q[:4]) * 4 + int(q[5]) - int(p[:4]) * 4 - int(p[5]))
            LAST.add((q, p))
        got += worth; p = shift(p, -1)
    return val / cap
LAST = set()

def sig(q, o, lag=4):
    a, b = price(q, o), None
    try: b = price(shift(q, -lag), o)
    except KeyError: return None
    if a is None or b is None: return None
    z = shift(q, -lag); w = o["steel"] * (o["late"] if q >= "2023Q3" else 1)
    return (1 - SRV[z] / REV[z]) * (100 - GM[z]) * (math.log(a / b) - w * math.log(ST[shift(q, -2)] / ST[shift(q, -2 - lag)]))

def fit(q, o, lag=4):
    xy = 0; xx = 0; n = 0
    for j in qr("2011Q1", shift(q, -1)):             # only quarters before q
        z = shift(j, -lag)
        if z not in GM: continue
        try: s = sig(j, o, lag)
        except KeyError: s = None
        if s is None: continue
        assert dt.date.fromisoformat(REL[j]) < fday(q), (j, q)     # its margin was in print
        xy += s * (GM[j] - GM[z]); xx += s * s; n += 1
    return (o["few"] if n < 8 else max(o["bmin"], min(o["bmax"], xy / xx))), n

def ours(q, lag=4, b=None, **kw):
    o = dict(DEF, **kw); return GM[shift(q, -lag)] + (fit(q, o, lag)[0] if b is None else b) * sig(q, o, lag)

def guide(q, way="frozen", pick="mid"):
    y, n = int(q[:4]), int(q[5])
    g = [x for x in GUI if x["y"] == y and x["d"] < fday(q)]
    if not g: return None
    g = max(g, key=lambda x: x["d"]); R = (g["rl"] + g["rh"]) / 2; M = {"mid": (g["el"] + g["eh"]) / 2, "low": g["el"], "high": g["eh"]}[pick] / 100
    done = [f"{y}Q{i}" for i in range(1, n)]; left = [f"{y - 1}Q{i}" for i in range(n, 5)]
    rest = R - sum(REV[p] for p in done); profit = M * R - sum(EB[p] for p in done)
    cost = sum(GP[p] - EB[p] for p in left)
    if way == "year":                    # simplest: whole-year guidance plus last year's whole-year cost ratio, no season
        ly = [f"{y - 1}Q{i}" for i in range(1, 5)]
        return 100 * (M + sum(GP[p] - EB[p] for p in ly) / sum(REV[p] for p in ly))
    if way == "scaled": cost *= rest / sum(REV[p] for p in left)         # fixed costs grow with sales
    if way == "recent":                  # fixed costs of the last four printed quarters, per quarter
        cost = mean([GP[shift(q, -i)] - EB[shift(q, -i)] for i in range(1, 5)]) * len(left)
    out = 100 * (profit + cost) / rest
    if len(left) > 1 and way != "nogap": out += GM[shift(q, -4)] - 100 * sum(GP[p] for p in left) / sum(REV[p] for p in left)
    return out

def obvious(q):
    a, b = shift(q, -1), shift(q, -2)
    return GM[a] + (1 - SRV[a] / REV[a]) * (100 - GM[a]) * math.log(ASP[a] / ASP[b])

ALL = qr("2014Q1", "2026Q3"); CNT = [q for q in ALL if not "2020Q1" <= q <= "2023Q4"]
def score(F, R, qs): return mean([abs(F[q] - GM[q]) for q in qs]), mean([abs(R[q] - GM[q]) for q in qs]), sum(abs(F[q] - GM[q]) < abs(R[q] - GM[q]) for q in qs), len(qs)
def line(name, F, R, qs):
    a, b, w, n = score(F, R, qs); print(f"  {name:62s} {a:5.2f} against {b:5.2f}  won {w:2d} of {n}")
def word(F, rivals, qs=CNT):
    h = min(rivals, key=lambda n: score(rivals[n], rivals[n], qs)[0]); a, b, w, n = score(F, rivals[h], qs); l8 = score(F, rivals[h], qs[-8:])[2]
    return h, ("worth building" if n >= 12 and w >= .7 * n and l8 >= 5 and a < b else "build with caution" if a <= .9 * b and w >= n / 2 else "skip")

main = {q: ours(q) for q in ALL}
RIV = OrderedDict([("last quarter", {q: GM[shift(q, -1)] for q in ALL}), ("year ago", {q: GM[shift(q, -4)] for q in ALL}),
    ("last plus latest change", {q: 2 * GM[shift(q, -1)] - GM[shift(q, -2)] for q in ALL}), ("obvious (newest order price)", {q: obvious(q) for q in ALL}),
    ("guidance", {q: guide(q) for q in ALL})])

if __name__ == "__main__":
    print("1. REBUILD against out_first.txt")
    first = {}
    for l in open(os.path.join(HERE, "out_first.txt"), encoding="utf8"):
        t = l.split()
        if len(t) > 5 and t[1] == "actual": first[t[0]] = (float(t[2]), float(t[t.index("main") + 1]), float(t[t.index("guidance") + 1]), float(t[t.index("b") + 1]))
    bad = [q for q in ALL if max(abs(round(x, 1) - y) for x, y in zip((GM[q], main[q], RIV["guidance"][q]), first[q])) > .051 or abs(fit(q, DEF)[0] - first[q][3]) > .0051]
    print("  quarters compared", len(ALL), "; different beyond rounding:", bad or "none")
    print("\n2. MAIN FORMULA AGAINST EACH SIMPLE FORECAST (35 counted quarters)")
    for n, R in RIV.items(): line(n, main, R, CNT); line("   last 8", main, R, CNT[-8:])
    rest = {n: R for n, R in RIV.items() if n != "guidance"}
    print("  verdict word with all rivals:", word(main, RIV), "; with guidance left out:", word(main, rest))
    for n, R in rest.items(): print("    if the only rival were", n, "->", word(main, {n: R})[1])
    print("\n3. OTHER SPLITS (against guidance)")
    for n, s in (("2014 to 2019", [q for q in CNT if q < "2020"]), ("2024 on", [q for q in CNT if q > "2024"]), ("fourth quarters", [q for q in CNT if q[-1] == "4"]), ("first to third quarters", [q for q in CNT if q[-1] != "4"]),
                 ("without 2024Q2, 2024Q4, 2026Q3", [q for q in CNT if q not in ("2024Q2", "2024Q4", "2026Q3")]), ("2020 to 2023", [q for q in ALL if q not in CNT])): line(n, main, RIV["guidance"], s)
    print("\n4. GUIDANCE RIVAL: which notice was used, and other ways to turn it into a gross margin")
    for q in CNT:
        g = max((x for x in GUI if x["y"] == int(q[:4]) and x["d"] < fday(q)), key=lambda x: x["d"]); print(f"  {q} forecast day {fday(q)} guidance of {g['d']} gives {RIV['guidance'][q]:5.1f}, actual {GM[q]:5.1f}, ours {main[q]:5.1f}")
    for w, t in (("scaled", "fixed costs grown with sales"), ("recent", "fixed costs of the last four printed quarters"), ("nogap", "no seasonal step"), ("year", "whole-year margin plus last year's cost ratio, no season")):
        line(t, main, {q: guide(q, w) for q in ALL}, CNT)
    for w in ("low", "high"): line(f"{w} end of the operating margin range", main, {q: guide(q, "frozen", w) for q in ALL}, CNT)
    print("\n5. UNNAMED SIMPLE FORECASTS")
    for n in (2, 4, 8): line(f"average of the last {n} quarters", main, {q: mean([GM[shift(q, -i)] for i in range(1, n + 1)]) for q in ALL}, CNT)
    line("year ago plus last quarter's change on the year", main, {q: GM[shift(q, -4)] + GM[shift(q, -1)] - GM[shift(q, -5)] for q in ALL}, CNT)
    line("half last quarter, half year ago", main, {q: (GM[shift(q, -4)] + GM[shift(q, -1)]) / 2 for q in ALL}, CNT)
    print("\n6. FIT: slope and number of earlier quarters; every margin used was printed before the forecast day (asserted)")
    print("  " + " ".join(f"{q}:{fit(q, DEF)[0]:.2f}/{fit(q, DEF)[1]}" for q in CNT))
    print("\n7. NEIGHBOURS OF THE CHOSEN NUMBERS (against guidance; cannot improve a verdict)")
    V = [("steel weight 0.10", dict(steel=.1)), ("steel weight 0.25", dict(steel=.25)), ("no price-clause cut", dict(late=1)), ("one quarter leaves", dict(months=1)), ("three quarters leave", dict(months=3)), ("whole year leaves", dict(months=4)),
         ("no offshore step", dict(off=0)), ("offshore over 20 quarters", dict(offq=20)), ("starting slope 0", dict(few=0)), ("starting slope 1", dict(few=1)), ("slope allowed below 0 and above 1", dict(bmin=-9, bmax=9)), ("no dollar step", dict(fx=False))]
    for n, o in V:
        F = {q: ours(q, **o) for q in ALL}; line(n, F, RIV["guidance"], CNT); print("      word:", word(F, RIV)[1], "; without guidance:", word(F, rest)[1])
    for b in (0, .1, .25, .5): line(f"fixed slope {b}", {q: ours(q, b=b) for q in ALL}, RIV["guidance"], CNT)
    print("\n8. AMERICAS SHARES")
    price_now = {}
    LAST.clear()
    for q in ALL: price(q, DEF); price_now[q] = {p for a, p in LAST if a == q}
    whole = [p for p in MW if not (p[-1] == "4" and p[:4] in ("2013", "2014", "2015", "2016", "2017")) and (p < "2020Q1" or p in ("2020Q3", "2020Q4"))]
    late = [(q, p) for q in ALL for p in sorted(price_now[q]) if p in whole and dt.date.fromisoformat(REL[p[:4] + "Q4"] or "2012-02-08") >= fday(q)]
    print("  whole-year share used before that year's report was out (forecast quarter, order quarter):", late or "none")
    def known(p, q):                       # last whole-year share in print on the forecast day
        if p not in whole or not REL.get(p[:4] + "Q4") or dt.date.fromisoformat(REL[p[:4] + "Q4"]) < fday(q): return AM[p]
        return AM[f"{int(p[:4]) - 1}Q1"]
    for n, f in (("only shares in print on the day (else the year before's)", known), ("all shares 0", lambda p, q: 0), ("all shares 0.4", lambda p, q: .4), ("all shares 1", lambda p, q: 1),
                 ("weak ones (2010, 2023 Q2 Q3, 2024 Q3, Q1 2025 and 2026) 0", lambda p, q: 0 if p in WEAK else AM[p]), ("weak ones 0.4", lambda p, q: .4 if p in WEAK else AM[p]), ("weak ones 0.8", lambda p, q: .8 if p in WEAK else AM[p])):
        WEAK = ("2010Q4", "2023Q2", "2023Q3", "2024Q3", "2025Q1", "2026Q1")
        F = {q: ours(q, am=f) for q in ALL}; line(n, F, RIV["guidance"], CNT); print(f"      largest change of a forecast {max(abs(F[q] - main[q]) for q in CNT):.2f} points; word {word(F, RIV)[1]}")
    print("  CHECK AGAINST THE REPORTS: orders of twelve months from the Americas, MW, as printed in the backlog tables")
    for q, mw in (("2024Q2", 7355), ("2024Q3", 7863), ("2025Q3", 4560), ("2026Q3", 5274)):
        print(f"    to {q}: printed {mw}, sum of orders.csv {sum(AM[shift(q, -i)] * MW[shift(q, -i)] for i in range(4)):.0f}")
    fix = lambda p, q: 178 / 3596 if p == "2024Q2" else AM[p]     # Q2 2024 report, page 9: Americas 178 MW; the 1,936 in orders.csv is onshore EMEA
    F = {q: ours(q, am=fix) for q in ALL}; A4 = {q: mean([GM[shift(q, -i)] for i in range(1, 5)]) for q in ALL}
    line("2024Q2 share corrected from 54% to 5%", F, RIV["guidance"], CNT); line("   last 8", F, RIV["guidance"], CNT[-8:]); line("   2024 on", F, RIV["guidance"], [q for q in CNT if q > "2024"])
    for n, R in rest.items(): line("   against " + n, F, R, CNT)
    print("   word:", word(F, RIV), "; without guidance:", word(F, rest)); print("   forecasts that change:", {q: (round(main[q], 2), round(F[q], 2)) for q in ALL if abs(F[q] - main[q]) > .005})
    print("\n8b. AVERAGE OF THE LAST FOUR QUARTERS (named by the reviewer afterwards) AGAINST GUIDANCE")
    for n, s in (("counted", CNT), ("2014 to 2019", [q for q in CNT if q < "2020"]), ("2024 on", [q for q in CNT if q > "2024"]), ("last 8", CNT[-8:]), ("fourth quarters", [q for q in CNT if q[-1] == "4"]), ("2020 to 2023", [q for q in ALL if q not in CNT])): line(n, A4, RIV["guidance"], s)
    L4 = "2026Q4"; print("  October to December 2026: ours", round(ours(L4), 1), "; with the share corrected", round(ours(L4, am=fix), 1), "; guidance", round(guide(L4), 1), "; guidance, fixed costs of the last four quarters", round(guide(L4, "recent"), 1), "; average of four", round(mean([GM[shift(L4, -i)] for i in range(1, 5)]), 1))
    print("  slope with last quarter as the base, quarters where it is not 0:", {q: round(fit(q, DEF, 1)[0], 2) for q in ALL if fit(q, DEF, 1)[0] > 0}); print("  slope of the main formula, all quarters since 2019: from", round(min(fit(q, DEF)[0] for q in ALL if q > "2019"), 2), "to", round(max(fit(q, DEF)[0] for q in ALL if q > "2019"), 2))
    print("\n9. LEAVE OUT EACH COUNTED QUARTER IN TURN")
    L = [(word(main, RIV, [x for x in CNT if x != q]), score(main, RIV["guidance"], [x for x in CNT if x != q]), q) for q in CNT]
    print("  words:", sorted({l[0][1] for l in L}), "hardest rival:", sorted({l[0][0] for l in L})); print("  smallest gap", min((round(l[1][0] - l[1][1], 2), l[2]) for l in L), "largest", max((round(l[1][0] - l[1][1], 2), l[2]) for l in L))
    import itertools
    n = 0; s = sorted(CNT, key=lambda q: abs(main[q] - GM[q]) - abs(RIV["guidance"][q] - GM[q]), reverse=True); left = list(CNT)
    while word(main, {"guidance": RIV["guidance"]}, left)[1] == "skip": left.remove(s[n]); n += 1
    print(f"  worst quarters that would have to be dropped, one by one, before the word against guidance changes: {n}")
    print("\n10. DAYS from forecast day to report:", sorted((dt.date.fromisoformat(REL[q]) - fday(q)).days for q in CNT))
    print("11. HINDSIGHT CEILING: best single slope chosen with all counted quarters known")
    s = {q: sig(q, DEF) for q in CNT}
    b = min((x / 100 for x in range(-100, 101)), key=lambda b: mean([abs(GM[shift(q, -4)] + b * s[q] - GM[q]) for q in CNT])); line(f"slope {b}", {q: GM[shift(q, -4)] + b * s[q] for q in CNT}, RIV["guidance"], CNT)
