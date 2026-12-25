"""score.py: the frozen test. Reads data/boj/import_all.csv (Bank of Japan, kept local) and margins.csv. See frozen_choices.json."""
import csv, math, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
BASES = [("PRCG_130075046", 200710), ("PRCG_1500850041", 201205), ("PRCG10_2500850003", 201612),
         ("PRCG15_2500850005", 202204), ("PRCG20_2500850005", 999999)]
MIN = 12
EXCL = {("lenovo", 201412)}


def load_index(path=H / "data/boj/import_all.csv"):
    D = {}
    for r in csv.reader(open(path, encoding="utf-8-sig")):
        if len(r) == 8 and r[0].startswith("PRCG") and r[7] not in ("", "null"):
            D.setdefault(r[0], {})[int(r[6])] = float(r[7])
    return D


def back(ym, n):
    k = ym // 100 * 12 + ym % 100 - 1 - n
    return k // 12 * 100 + k % 12 + 1


class Signal:
    def __init__(self, D): self.D = D
    def base(self, end): return self.D[next(c for c, last in BASES if end <= last)]
    def avg(self, end, k, days=None):
        """mean price of the three months ending k quarters before `end`, in the base in print at `end`;
        with days: each month's price is read that many days earlier (straight line between months)"""
        s, v = self.base(end), []
        for j in range(3):
            m = back(end, 3 * k + j)
            if days is None: v.append(s.get(m))
            else:
                n = days / 30.4; a = int(n); f = n - a
                p, q = s.get(back(m, a)), s.get(back(m, a + 1))
                v.append(None if p is None or q is None else p * (1 - f) + q * f)
        return None if None in v else sum(v) / 3
    def d(self, end, k, days=None):
        a, b = self.avg(end, k, days), self.avg(end, k + 1, days)
        return None if a is None or b is None else 100 * math.log(a / b)


def load_margins(path=H / "margins.csv"):
    M = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        g = float(r["margin"]) if r["margin"] else 100 * float(r["gross_profit"]) / float(r["revenue"])
        M.setdefault(r["company"], {})[int(r["period_end"])] = dict(
            g=g, rel=r["release_date"], days=float(r["stock_days"]) if r.get("stock_days") else None)
    return M


def slope(rows):
    """least squares through zero"""
    s = sum(x * x for x, y in rows)
    return sum(x * y for x, y in rows) / s if s else 0.0


def build(M, S):
    """one row per company and quarter with last quarter's margin"""
    R = {}
    for c, q in M.items():
        for e, v in q.items():
            p = q.get(back(e, 3))
            if not p: continue
            r = dict(c=c, e=e, g=v["g"], dy=v["g"] - p["g"], rel=v["rel"], relp=p["rel"])
            r["d"] = [S.d(e, k) for k in range(5)]
            d = r["d"]
            r["x"] = None if None in d[1:3] else (d[1] + d[2]) / 2
            r["x2"] = None if None in d[1:4] else (d[1] + d[2]) / 2 - (d[2] + d[3]) / 2
            r["x1"] = S.d(e, 0, p["days"]) if p["days"] else None
            r["last"] = p["g"]
            y, pp = q.get(back(e, 12)), q.get(back(e, 6))
            four = [q.get(back(e, 3 * i)) for i in range(1, 5)]
            r["year_ago"] = y["g"] if y else None
            r["average_four"] = sum(z["g"] for z in four) / 4 if all(four) else None
            r["last_plus_change"] = 2 * p["g"] - pp["g"] if pp else None
            y1 = q.get(back(e, 15))
            r["seasonal_step"] = p["g"] + y["g"] - y1["g"] if y and y1 else None
            R[(c, e)] = r
    return R


def forecasts(R, c, shared=False):
    """adds every forecast for company c; only quarters released by the day the last quarter was out are used in fits"""
    mine = sorted((r for r in R.values() if r["c"] == c), key=lambda r: r["e"])
    for r in mine:
        old = [o for o in R.values() if o["rel"] <= r["relp"] and (o["c"], o["e"]) not in EXCL]
        own = [o for o in old if o["c"] == c and o["e"] < r["e"]]
        def fit(rows, key):
            z = [(-o[key], o["dy"]) for o in rows if o[key] is not None]
            return max(0.0, slope(z)) if len(z) >= MIN and r[key] is not None else None
        b = {"main": (fit(own, "x"), "x"), "S1": (fit(own, "x1"), "x1"), "S2": (fit(own, "x2"), "x2"), "S3": (fit(old, "x"), "x")}
        if shared: b["main"] = b["S3"]
        r["b"] = b["main"][0]
        for k, (s, key) in b.items(): r[k] = None if s is None else r["last"] - s * r[key]
        r["last_quarter"] = r["last"]
        best = None
        for k in range(4):
            z = [(o["d"][k], o["dy"]) for o in (old if shared else own) if o["d"][k] is not None]
            if len(z) < MIN or r["d"][k] is None: continue
            s = slope(z); sse = sum((y - s * x) ** 2 for x, y in z) / len(z)
            if best is None or sse < best[0]: best = (sse, k, s)
        r["plain_memory"] = r["last"] + best[2] * r["d"][best[1]] if best else None
        r["plain_lag"], r["plain_slope"] = (best[1], best[2]) if best else (None, None)
    return mine


RIVALS = ["last_quarter", "year_ago", "average_four", "last_plus_change", "seasonal_step", "plain_memory"]
OURS = ["main", "S1", "S2", "S3"]
START = {"lenovo": 200903, "hp": 201701, "xiaomi": 201903}


def counted(rows, c, first=None):
    return [r for r in rows if r["e"] >= (first or START[c]) and not 2020 <= r["e"] // 100 <= 2023 and (c, r["e"]) not in EXCL
            and all(r[k] is not None for k in RIVALS + ["main"])]


def miss(rows, k): return sum(abs(r[k] - r["g"]) for r in rows) / len(rows)
def wins(rows, k, riv): return sum(abs(r[k] - r["g"]) < abs(r[riv] - r["g"]) - 1e-9 for r in rows)


def verdict(rows, k="main", rivals=RIVALS):
    if len(rows) < 12: return "too few quarters", None
    h = min(rivals, key=lambda v: miss(rows, v)); m, mh = miss(rows, k), miss(rows, h)
    w, l8 = wins(rows, k, h), wins(rows[-8:], k, h)
    if w >= 0.7 * len(rows) and l8 >= 5 and m < mh: return "worth building", h
    if m <= 0.9 * mh and w >= 0.5 * len(rows): return "build with caution", h
    return "skip", h


def company_numbers(path=H / "company_numbers.csv"):
    return {(r["company"], int(r["period_end"])): float(r["margin"]) for r in csv.DictReader(open(path, encoding="utf-8"))}


def report(rows, title):
    if not rows: print(title, "no quarters"); return
    v, h = verdict(rows)
    print(f"\n== {title}: {len(rows)} quarters, {rows[0]['e']} to {rows[-1]['e']} -> {v} (hardest: {h})")
    h = h or min(RIVALS, key=lambda v: miss(rows, v))
    print(f"   main {miss(rows,'main'):.3f} vs {h} {miss(rows,h):.3f}; won {wins(rows,'main',h)} of {len(rows)}; "
          f"last 8: {wins(rows[-8:],'main',h)} won, {miss(rows[-8:],'main'):.3f} vs {miss(rows[-8:],h):.3f}")
    cn = company_numbers()
    if any((r["c"], r["e"]) in cn for r in rows):
        for r in rows: r["with_company"] = cn.get((r["c"], r["e"]), r[h])
        print(f"   with the company's own number put in: rival {miss(rows,'with_company'):.3f}, won {wins(rows,'main','with_company')} -> {verdict(rows, rivals=['with_company'])[0]}")
    print("   rivals:", "; ".join(f"{k} {miss(rows,k):.3f} (we won {wins(rows,'main',k)})" for k in RIVALS))
    for k in OURS[1:]:
        z = [r for r in rows if r[k] is not None]
        if z: print(f"   {k}: {miss(z,k):.3f} vs {h} {miss(z,h):.3f}, won {wins(z,k,h)} of {len(z)}")
    mv = [r for r in rows if abs(r["main"] - r["last"]) > 1e-9]
    print(f"   right direction against last quarter: {sum((r['main']-r['last'])*r['dy']>0 for r in mv)} of {len(mv)}; "
          f"average size of the real quarterly change {sum(abs(r['dy']) for r in rows)/len(rows):.3f}")


if __name__ == "__main__":
    S = Signal(load_index()); M = load_margins(); R = build(M, S)
    for c in ("lenovo", "hp", "xiaomi"):
        if c not in M: continue
        rows = forecasts(R, c, shared=c != "lenovo"); z = counted(rows, c)
        print("\n#########", c)
        report(z, "COUNTED (decides)" if c == "lenovo" else "second test")
        if c == "lenovo":
            report([r for r in z if r["e"] >= 201501], "from January-March 2015 on (lower verdict stands)")
            report([r for r in z if r["e"] < 201501], "2009 to 2014")
        report([r for r in z if r["e"] >= 202401], "2024 on")
        report([r for r in z if r["e"] < 202501], "without 2025 and 2026")
        if c == "xiaomi": report([r for r in z if r["e"] not in (202609, 202606, 202603, 202509)], "without quarters seen beforehand (all candidates left out)")
        report([r for r in rows if 2020 <= r["e"] // 100 <= 2023 and r["main"] is not None and r["average_four"] is not None], "2020 to 2023, not counted")
        print("\nperiod  actual   main   last  year   avg4  plain(lag,slope)   b     x")
        for r in rows:
            if r["main"] is None or r["e"] < START[c]: continue
            f = lambda v: "   -  " if v is None else f"{v:6.2f}"
            print(r["e"], f(r["g"]), f(r["main"]), f(r["last"]), f(r["year_ago"]), f(r["average_four"]), f(r["plain_memory"]),
                  f"({r['plain_lag']},{r['plain_slope']:+.3f})", f"{r['b']:.4f} {r['x']:+6.1f}")
