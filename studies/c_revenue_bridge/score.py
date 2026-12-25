"""One run: forecasts and scores from figures.csv, weights.csv, deals.csv and the ECB file. See frozen_choices.json."""
import csv
import datetime as dt
import io
import pathlib
import statistics as st
import sys
import zipfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cal import back, bounds, workdays

H = pathlib.Path(__file__).resolve().parent
FIRMS = ["Indutrade", "Randstad", "Securitas", "Lagercrantz", "Addtech", "Loomis"]
HOME = {f: "SEK" for f in FIRMS} | {"Randstad": "EUR"}
B = {"Randstad": 1, "Securitas": 1, "Loomis": 1, "Indutrade": .5, "Lagercrantz": .5, "Addtech": .5}
ALLDAYS = {"Securitas", "Loomis"}
PER_DAY = {"Randstad"}
MARCH = {"Addtech", "Lagercrantz"}
QS = [f"{y}Q{n}" for y in (2016, 2017, 2018, 2019, 2024, 2025, 2026) for n in (1, 2, 3, 4) if f"{y}Q{n}" <= "2026Q3"]
LAST8 = QS[-8:]
F = ["MAIN", "S1_no_days", "S2_no_purchases", "S3_all_deals", "SAME_LAST", "SAME_YEAR", "R1_total_growth",
     "R2_organic_fx", "R3_constant_fx", "FX_only", "ORG_no_fx"]
RIVALS = ["SAME_LAST", "SAME_YEAR", "R1_total_growth", "R2_organic_fx", "R3_constant_fx"]


def rows(n):
    p = H / n
    return list(csv.DictReader(open(p, encoding="utf-8"))) if p.exists() else []


z = zipfile.ZipFile(H / "data" / "eurofxref-hist-2026-12-23.zip")
ecb = {}
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))):
    ecb[dt.date.fromisoformat(r["Date"])] = r


def avg(cur, home, q):
    """average price of one unit of cur in home currency over the quarter"""
    if cur == home:
        return 1.0
    a, b = bounds(q)
    v = []
    for d, r in ecb.items():
        if a <= d <= b:
            x = 1.0 if cur == "EUR" else r.get(cur, "N/A")
            y = 1.0 if home == "EUR" else r[home]
            if x in ("N/A", "", None):
                return avg("USD", home, q)
            v.append(float(y) / float(x))
    return sum(v) / len(v)


fig = {}
for r in rows("figures.csv"):
    f = lambda k: float(r[k]) if r[k] not in ("", None) else None
    fig[r["group"], r["quarter"]] = dict(rev=f("revenue"), rel=dt.date.fromisoformat(r["release_date"]) if len(r["release_date"]) == 10 else None,
                                         org=f("organic_pct"), pur=f("purchase_pct"), restated=f("restated_year_ago"))
wt = {}
for r in rows("weights.csv"):
    wt.setdefault((r["group"], int(r["anchor"])), []).append((float(r["share"]), r["currency"], r["calendar"]))
deals = {}
for r in rows("deals.csv"):
    deals.setdefault(r["group"], []).append((dt.date.fromisoformat(r["from"]), float(r["yearly_sales"]), dt.date.fromisoformat(r["known"])))


def weights(g, day):
    m = (dt.date(1, 7, 31) if g in MARCH else dt.date(1, 4, 30))
    ok = [a for (x, a) in wt if x == g and dt.date(a + 1, m.month, m.day) < day]
    if not ok:
        ok = [min(a for (x, a) in wt if x == g)] if any(x == g for x, _ in wt) else []
    if not ok:
        return None
    w = wt[g, max(ok)]
    s = sum(x[0] for x in w)
    return [(a / s, c, k) for a, c, k in w]


def owned(start, q):
    a, b = bounds(q)
    return max(0, (b - max(a, start)).days + 1)


def forecast(g, q):
    l, y = back(q), back(q, 4)
    a, b = bounds(q)
    A, L, Y, LY = (fig.get((g, x)) for x in (q, l, y, back(l, 4)))
    if not (A and L and Y and LY) or None in (A["rev"], L["rev"], L["org"], L["pur"], Y["rev"], LY["rev"]):
        return None, "input missing"
    day = b + dt.timedelta(1)
    if not L["rel"] < day:
        return None, "last report not out"
    w = weights(g, day)
    if w is None:
        return None, "no weights"
    fx = sum(s * (avg(c, HOME[g], q) / avg(c, HOME[g], y) - 1) for s, c, _ in w)
    dd = lambda p: sum(s * (workdays("ALL" if g in ALLDAYS else k, p) / workdays("ALL" if g in ALLDAYS else k, back(p, 4)) - 1)
                       for s, _, k in w)
    dn, dl, be = dd(q), 0 if g in PER_DAY else dd(l), B[g]
    o, pu = L["org"] / 100, L["pur"] / 100
    R4 = Y["restated"] if Y["restated"] else Y["rev"]       # restated only if in print before the forecast (see figures.csv)
    P = lambda cut, i: sum(x[1] * (owned(x[0], q) - owned(x[0], y)) / 365 for x in deals.get(g, []) if x[i] <= cut)
    core = lambda be_: R4 * ((1 + o) / (1 + be_ * dl)) * (1 + be_ * dn) * (1 + fx)
    p1, p2 = P(L["rel"], 2), P(b, 0)      # 2 = date the deal was in print, 0 = first day owned
    out = {"MAIN": core(be) + p1, "S1_no_days": core(0) + p1, "S2_no_purchases": core(be), "S3_all_deals": core(be) + p2,
           "SAME_LAST": L["rev"], "SAME_YEAR": R4, "R1_total_growth": R4 * L["rev"] / LY["rev"],
           "R2_organic_fx": R4 * (1 + o) * (1 + fx), "R3_constant_fx": R4 * (1 + o + pu) * (1 + fx),
           "FX_only": R4 * (1 + fx), "ORG_no_fx": R4 * (1 + o)}
    miss = {k: abs(v / A["rev"] - 1) * 100 for k, v in out.items()} if A["rev"] else None
    return dict(q=q, g=g, act=A["rev"], out=out, miss=miss, fx=fx * 100, dn=dn * 100, dl=dl * 100, p=p1 / R4 * 100,
                lead=(A["rel"] - b).days), ""


def summary(R, title, versions=("MAIN",), rivals=RIVALS):
    if not R:
        return None
    gs = [g for g in FIRMS if any(r["g"] == g for r in R)]
    pool = {k: st.mean(st.mean(r["miss"][k] for r in R if r["g"] == g) for g in gs) for k in F}
    print(f"\n== {title}: {len(R)} group-quarters, {len(gs)} groups")
    print("  pool average miss (average of group averages): " + "  ".join(f"{k} {pool[k]:.2f}" for k in F))
    dec = min(rivals, key=pool.get)
    for v in versions:
        for rv in dict.fromkeys([dec, "R2_organic_fx"]):
            w = sum(r["miss"][v] < r["miss"][rv] for r in R)
            own = []
            for g in gs:
                x = [r for r in R if r["g"] == g]
                n = sum(r["miss"][v] < r["miss"][rv] for r in x)
                own.append((g, n, len(x), st.mean(r["miss"][v] for r in x), st.mean(r["miss"][rv] for r in x)))
            good = sum(n > m / 2 and a < b for _, n, m, a, b in own)
            print(f"  {v} against {rv}{' (hardest)' if rv == dec else ''}: won {w} of {len(R)} ({100 * w / len(R):.0f}%), "
                  f"{pool[v]:.2f} against {pool[rv]:.2f} ({100 * (pool[v] / pool[rv] - 1):+.0f}%), groups beaten on their own {good} of {len(gs)}")
            print("     " + "; ".join(f"{g} {n}/{m} {a:.2f} v {b:.2f}" for g, n, m, a, b in own))
    return dec


def main():
    R, lost = [], []
    for g in FIRMS:
        for q in QS:
            r, why = forecast(g, q)
            (R.append(r) if r else lost.append((g, q, why)))
    print("left out:", lost)
    dec = summary(R, "ALL COUNTED (all outside 2020 to 2023)", ("MAIN", "S1_no_days", "S2_no_purchases", "S3_all_deals"))
    summary([r for r in R if r["q"] in LAST8], "LAST 8 QUARTERS 2024Q4 to 2026Q3", rivals=[dec])
    summary([r for r in R if r["q"] < "2020"], "2016 to 2019", rivals=[dec])
    summary([r for r in R if r["q"] > "2020"], "2024 on", rivals=[dec])
    for h in ("SEK", "EUR"):
        summary([r for r in R if HOME[r["g"]] == h], "HOME CURRENCY " + h, rivals=[dec])
    print("\n== BY CALENDAR QUARTER (groups averaged; one quarter = one currency event)")
    for rv in dict.fromkeys([dec, "R2_organic_fx"]):
        n = [st.mean(r["miss"]["MAIN"] - r["miss"][rv] for r in R if r["q"] == q) < 0 for q in QS if any(r["q"] == q for r in R)]
        print(f"  MAIN closer than {rv} in {sum(n)} of {len(n)} quarters")
    print("  R2 closer than the same without currency in",
          sum(st.mean(r["miss"]["R2_organic_fx"] - r["miss"]["ORG_no_fx"] for r in R if r["q"] == q) < 0 for q in QS if any(r["q"] == q for r in R)), "quarters")
    L = sorted(r["lead"] for r in R)
    print("\nlead in days from quarter end to report: shortest", L[0], "middle", L[len(L) // 2])
    print("\nright direction against last quarter:", sum((r["out"]["MAIN"] > r["out"]["SAME_LAST"]) == (r["act"] > r["out"]["SAME_LAST"]) for r in R), "of", len(R))
    print("\ngroup quarter actual | main R2 R3 | misses main R2 R3 R1 | fx% days% purchases% lead")
    for r in R:
        o, m = r["out"], r["miss"]
        print(f"{r['g']:<12}{r['q']} {r['act']:9.0f} | {o['MAIN']:8.0f} {o['R2_organic_fx']:8.0f} {o['R3_constant_fx']:8.0f} | "
              f"{m['MAIN']:5.2f} {m['R2_organic_fx']:5.2f} {m['R3_constant_fx']:5.2f} {m['R1_total_growth']:5.2f} | "
              f"{r['fx']:+5.1f} {r['dn']:+5.1f} {r['p']:+5.1f} {r['lead']}")
    return R


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
