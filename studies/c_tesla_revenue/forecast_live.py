"""Live forecast of Tesla's car revenue for October to December 2026. Rules: frozen_choices.json, score.py.

  python forecast_live.py --check                                              rebuilds the scored test; must say "0 differ"
  python forecast_live.py 2026Q4 --deliveries N --posted YYYY-MM-DD            saves the forecast, once
      --model3y N --other N       deliveries of "Model 3/Y" and of "Other Models"; optional, needed for the second line (S1)
      --dry                       works it out without saving

The owner copies the numbers from Tesla's delivery notice: tesla.com refuses scripts. Makes no web request.
MAIN = last quarter's car revenue x cars delivered / cars delivered last quarter. MIX = the same, "Other Models" counted double (S1).
AVG4 = the forecast to beat: average of the last four quarters, which the reviewer's hardest opponent becomes when Tesla has given no delivery outlook.
TOTAL = MAIN + last quarter's other revenue, for information. In millions of US dollars."""
import argparse, datetime as dt, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, score as z
Q, P = "2026Q4", "2026Q3"
LAST_DAY = dt.date(2027, 1, 18)                                  # results expected 27 January; the earliest gap on file is 16 days after the notice


def hardest(q):
    """The reviewer's hardest opponent: delivery outlook by last year's season, Model S and X counted double, else the average of four quarters."""
    a = z.cutoff(q); o = z.outlook(q, "season"); r = [z.R("automotive", z.back(q, n), a) for n in range(1, 5)]; p = z.back(q, 1)
    if not o: return sum(r) / 4
    return r[0] * o[0] / z.num(p, "deliveries") if o[1] is None else r[0] * (2 * o[1] + o[2]) / (2 * z.num(p, "sx") + z.num(p, "m3"))


def check():
    z.out_rows["2019Q4"] = [dict(scope="total", basis="quarter", value=360000 - sum(z.num(f"2019Q{k}", "deliveries") for k in (1, 2, 3)))]      # corrected by the review
    C = []
    for q in z.CAND:
        if q in z.OUT: continue
        f, A, _ = z.forecasts("automotive", q); a = z.first("automotive", q)
        C.append([100 * abs(x / a - 1) for x in (f["MAIN"], hardest(q), f["S1"], sum(z.R("automotive", z.back(q, n), z.cutoff(q)) for n in range(1, 5)) / 4)])
    m = lambda k, s=C: sum(c[k] for c in s) / len(s); w = lambda s: sum(c[0] < c[1] for c in s); r = row(z.num(P, "deliveries"), z.num(P, "m3"), z.num(P, "sx"))
    L.compare(dict(quarters=len(C), won=w(C), won_last8=w(C[-8:]), miss=round(m(0), 2), rival=round(m(1), 2), other_models_double=round(m(2), 1),
                   same_count_gives_last_quarter=r["MAIN"], mix_same_count=r["MIX"], dollars_per_car=round(r["MAIN"] * 1e6 / z.num(P, "deliveries")), other_revenue=r["TOTAL"] - r["MAIN"], outlooks_for_2026Q4=len(z.out_rows.get(Q, []))),
              dict(quarters=29, won=17, won_last8=8, miss=6.64, rival=8.58, other_models_double=5.5, same_count_gives_last_quarter=20560, mix_same_count=20560, dollars_per_car=42258, other_revenue=7486, outlooks_for_2026Q4=0))


def row(n, m3=None, other=None):
    r = [z.first("automotive", z.back(Q, k)) for k in range(1, 5)]; main = r[0] * n / z.num(P, "deliveries")
    mix = "" if m3 is None or other is None else r[0] * (2 * other + m3) / (2 * z.num(P, "sx") + z.num(P, "m3"))
    return dict(MAIN=main, MIX=mix, AVG4=sum(r) / 4, LAST_QUARTER=r[0], YEAR_AGO=r[3], TOTAL=main + z.first("total", P) - r[0])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?")
    for x in ("--check", "--dry"): ap.add_argument(x, action="store_true")
    for x in ("--deliveries", "--model3y", "--other"): ap.add_argument(x, type=int)
    ap.add_argument("--posted", type=dt.date.fromisoformat); a = ap.parse_args(); today = dt.date.today()
    if a.check: return check()
    if a.quarter != Q or not a.deliveries or not a.posted: ap.error(f"give {Q}, --deliveries and --posted")
    if (a.model3y is None) != (a.other is None): ap.error("give both --model3y and --other, or neither")
    if a.model3y is not None and a.model3y + a.other != a.deliveries: sys.exit("Model 3/Y and Other Models do not add up to the total: check the three numbers. Nothing saved")
    if not 250_000 <= a.deliveries <= 900_000: sys.exit("that is far from Tesla's recent 340,000 to 500,000 a quarter: is it deliveries, for the quarter alone? Nothing saved")
    r = row(a.deliveries, a.model3y, a.other)
    if a.dry: print({k: round(v) if v != "" else v for k, v in r.items()}); return
    if L.saved(H, Q): sys.exit(f"{Q} is already saved; nothing changed")
    if not dt.date(2027, 1, 1) <= a.posted <= today: sys.exit("the notice cannot carry that date yet; nothing saved")
    if today > LAST_DAY: sys.exit(f"after {LAST_DAY} the results may be close or out; nothing saved")
    L.save(H, dict(period=Q, unit="US$ million", deliveries=a.deliveries, model3y=a.model3y or "", other_models=a.other if a.other is not None else "", notice_posted=str(a.posted), source="Tesla's delivery notice, copied by the owner", **r), r["LAST_QUARTER"])


if __name__ == "__main__": main()
