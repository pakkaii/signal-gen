"""Live forecast of Volkswagen Group's deliveries in Western Europe, October to December 2026. Form fixed on 22 November 2026 (deep_results.md, "solo").

  python forecast_live.py --check                       rebuilds the scored test and reads a saved release again; must say "0 differ"
  python forecast_live.py 2026Q4 --files A.pdf B.pdf    ACEA's releases on October and November 2026, saved by the owner
  python forecast_live.py 2026Q4 --oct N --nov N        the same two numbers typed in: Volkswagen Group, EU + EFTA + UK, new cars in the month
  add --dry to work it out without saving

MAIN = cars registered in October and November x (last year's quarter / last year's October and November) x (deliveries / registrations in the quarter before).
YEAR_AGO = the forecast to beat. LAST_GROWTH = a year ago x last quarter's growth. In vehicles. Makes no web request: since December 2026 ACEA's robots file
names Claude among the robots it keeps out, so the owner opens the two pages."""
import argparse, csv, datetime as dt, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L
FIRST, LAST = dt.date(2026, 12, 17), dt.date(2027, 1, 8)      # both months in print; Volkswagen has reported 9 to 20 days after a quarter
D = dt.date.fromisoformat; rows = lambda f: list(csv.DictReader(open(H / f, encoding="utf-8")))
N = {D(r["month"]): (int(r["n"]), D(r["pub"])) for r in rows("registrations_monthly.csv") if (r["source"], r["series"]) == ("acea", "vw")}
V = {(D(r["period_end"]).year, D(r["period_end"]).month // 3): (float(r["value"]), D(r["release_date"])) for r in rows("panel.csv") if r["company"] == "vw"}
months = lambda q: [dt.date(q[0], 3 * q[1] - k, 1) for k in (2, 1, 0)]
back = lambda q, k: divmod(q[0] * 4 + q[1] - 1 - k, 4)
prev = lambda q, k: (lambda y, r: (y, r + 1))(*back(q, k))
ly = lambda m: m.replace(year=m.year - 1)


def forecast(q, on, n):
    """n: month -> cars; uses only months in print on the day `on`. The ratio is the newest of the last four quarters that can be worked out."""
    ok = [m for m in months(q) if m in n and n[m][1] <= on and ly(m) in n]; past = [ly(m) for m in months(q)]
    if not ok or any(m not in n for m in past): return None
    ratio = next((V[p][0] / sum(n[m][0] for m in months(p)) for p in (prev(q, k) for k in (1, 2, 3, 4)) if p in V and all(m in n for m in months(p))), None)
    return ratio and sum(n[m][0] for m in ok) * sum(n[m][0] for m in past) / sum(n[ly(m)][0] for m in ok) * ratio


def growth(q): return V[q][0] / V[prev(q, 4)][0] - 1 if q in V and prev(q, 4) in V else None


def check():
    old = {D(r["period_end"]): r for r in rows("forecasts.csv") if r["company"] == "vw"}; S = []; differ = 0
    for q in sorted(V):
        if growth(q) is None: continue
        f = forecast(q, V[q][1] - dt.timedelta(1), N); a = V[prev(q, 4)][0]; r = next((x for d, x in old.items() if (d.year, d.month // 3) == q), None); was = r and r["solo: Europe-wide x last ratio"]
        if not f or not was: continue
        g = 100 * (f / a - 1); differ += abs(g - float(was)) > .02; S.append((q, g, 100 * growth(q)))
    m = lambda s, k: sum(k(x) for x in s) / len(s); ours, ya = (lambda x: abs(x[1] - x[2])), (lambda x: abs(x[2])); out = [x for x in S if not 2020 <= x[0][0] <= 2023]
    from parsers import acea_release
    v = acea_release(H / "data/acea/2026-10-22_56524_0.pdf")[1]["vw_group"]
    L.compare(dict(quarters=len(S), rebuilt_differently=differ, won=sum(ours(x) < ya(x) for x in S), won_outside=sum(ours(x) < ya(x) for x in out), quarters_outside=len(out), miss_outside=round(m(out, ours), 1), rival_outside=round(m(out, ya), 1),
                   won_last8=sum(ours(x) < ya(x) for x in S[-8:]), miss_last8=round(m(S[-8:], ours), 1), september_read=v[0], september_year_ago=v[1]),
              dict(quarters=25, rebuilt_differently=0, won=19, won_outside=9, quarters_outside=11, miss_outside=2.6, rival_outside=3.7, won_last8=7, miss_last8=1.0, september_read=308474, september_year_ago=317589))


def from_files(files):
    """The month of a release is known from last year's running total printed beside it."""
    from parsers import acea_release
    got = {}
    for f in files:
        v = acea_release(f)[1].get("vw_group")
        if not v: sys.exit(f"could not find Volkswagen Group's row in {f}: type the numbers with --oct and --nov. Nothing saved")
        for k in (10, 11):
            if abs(v[3] / sum(N[dt.date(2025, i, 1)][0] for i in range(1, k + 1)) - 1) < .02 and abs(v[1] / N[dt.date(2025, k, 1)][0] - 1) < .02: got[k] = v[0]
        print(pathlib.Path(f).name, "-> this month, a year ago, year to date, a year ago:", v)
    if set(got) != {10, 11}: sys.exit(f"the files give months {sorted(got)}, but October (10) and November (11) are both needed. Nothing saved")
    return got[10], got[11]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?"); ap.add_argument("--check", action="store_true"); ap.add_argument("--files", nargs=2)
    ap.add_argument("--oct", type=int); ap.add_argument("--nov", type=int); ap.add_argument("--dry", action="store_true"); a = ap.parse_args(); today = dt.date.today()
    if a.check: return check()
    if a.quarter != "2026Q4" or not (a.files or (a.oct and a.nov)): ap.error("give 2026Q4 and either --files or --oct and --nov")
    if L.saved(H, "2026Q4"): sys.exit("2026Q4 is already saved; nothing changed")
    if not a.dry and not FIRST <= today <= LAST: sys.exit(f"only between {FIRST} and {LAST}: later, Volkswagen may have reported. Nothing saved")
    o, n = from_files(a.files) if a.files else (a.oct, a.nov)
    for k, x in ((10, o), (11, n)):
        r = x / N[dt.date(2025, k, 1)][0]; print(f"month {k}: {x:,} cars, {100 * r - 100:+.1f}% on a year ago")
        if not .8 < r < 1.25: sys.exit("more than a fifth away from last year: probably the wrong row or month. Nothing saved")
    q = (2026, 4); f = forecast(q, today, {**N, dt.date(2026, 10, 1): (o, today), dt.date(2026, 11, 1): (n, today)}); ya = V[(2025, 4)][0]
    row = dict(period="2026Q4", MAIN=f, YEAR_AGO=ya, LAST_GROWTH=ya * (1 + growth((2026, 3))), growth_pct=100 * (f / ya - 1), registrations=o + n, read="from ACEA's files" if a.files else "typed in from ACEA's releases")
    if a.dry: return print("DRY RUN, nothing saved:", {k: round(v, 1) if isinstance(v, float) else v for k, v in row.items()})
    L.save(H, row, ya, .75, 1.3)


if __name__ == "__main__": main()
