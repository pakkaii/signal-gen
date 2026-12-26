"""Sunshine per day in each month, weighted by plant size -> signal.csv (derived index only). No output figure is read here."""
import calendar, csv, json, pathlib, sys
from get_sun import MAIN, EXTRA
HERE = pathlib.Path(__file__).resolve().parent; D = HERE / "data" / "sun"
# kWp by nearest numbered station (plant list in the report for early 2024)
WEIGHT = {"11628": 2354, "11546": 2031 + 1645, "11692": 1231, "11723": 1159 + 137, "11710": 210 + 926, "11518": 1499 * 2, "11774": 2305}
H9 = "STATION,ELEMENT,YEAR,MONTH,TIMEFUNCTION,MDFUNCTION,VALUE,FLAG_REPEAT,FLAG_INTERRUPTED".split(",")
def rows(f):                             # this year's files print a header without year and month; some rows lack them too
    if not f.exists(): return []
    d = json.load(open(f, encoding="utf8"))["data"]["data"]; ym = f.stem.split("_")
    return [dict(zip(H9, v if len(v) == 9 else v[:2] + ["2026", ym[2]] + v[2:])) for v in d["values"]]
def load(w):
    s = {}
    for f in [D / f"h_{w}.json"] + [D / f"r_{w}_{m:02d}.json" for m in range(1, 12)]:
        for r in rows(f):
            if r["ELEMENT"] == "SSV" and r["MDFUNCTION"] == "SUM" and r["VALUE"] not in ("", None):
                y, m = int(r["YEAR"]), int(r["MONTH"])
                
                assert f.stem[0] == "h" or (y, m) == (2026, int(f.stem[-2:])), f
                s.setdefault((y, m), float(r["VALUE"]) / calendar.monthrange(y, m)[1])
    return s
def index(weights, S):
    """returns {(y,m): (sun / normal, normal hours a day, share of weight with data)}; normal = same month, 10 years before"""
    out = {}
    for y in range(2012, 2027):
        for m in range(1, 13):
            num = den = got = 0
            for w, k in weights.items():
                past = [S[w][(q, m)] for q in range(y - 10, y) if (q, m) in S[w]]
                if (y, m) in S[w] and len(past) >= 7:
                    num += k * S[w][(y, m)]; den += k * sum(past) / len(past); got += k
            if got: out[(y, m)] = (num / den, den / got, got / sum(weights.values()))
    return out
if __name__ == "__main__":
    S = {w: load(w) for w in {**MAIN, **EXTRA}}
    for w in S:
        miss = [f"{y}-{m:02d}" for y in range(2003, 2027) for m in range(1, 13) if (y, m) not in S[w] and (y, m) != (2026, 12)]
        print(w, {**MAIN, **EXTRA}[w], len(S[w]), "missing since 2003:", len(miss), miss[:12])
    A = index(WEIGHT, S); N = index({w: 1 for w in S}, S)
    with open(HERE / "signal.csv", "w", newline="") as f:
        c = csv.writer(f); c.writerow(["month", "sun_over_normal", "normal_hours_a_day", "weight_with_data", "national_sun_over_normal"])
        for k in sorted(A): c.writerow([f"{k[0]}-{k[1]:02d}", round(A[k][0], 4), round(A[k][1], 3), round(A[k][2], 3), round(N[k][0], 4) if k in N else ""])
    print(len(A), "months; full weight in", sum(v[2] > .999 for v in A.values()))
