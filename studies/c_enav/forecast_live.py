"""Forward test: saves ENAV's quarterly en-route revenue (as billed, before the regulator's balance) once Eurocontrol has posted the quarter's third month. Method: frozen_choices.json, by the same code as the test (score.py); nothing is fitted.

    python forecast_live.py --check                          # rebuilds the scored quarters; must say "0 differ"
    python forecast_live.py 2026Q4                           # one download (three if the month is missing there), then the forecast
    python forecast_live.py 2026Q3 --rehearse                # dry run on the saved file: no request, nothing saved

Appends to live_forecasts.csv; never overwrites a saved row. EUR million. Eurocontrol's own units are not written there (its notice bars changing them)."""
import argparse, csv, datetime as dt, email.utils, os, pathlib, re, sys
import openpyxl
H = pathlib.Path(__file__).resolve().parent; os.chdir(H)      # score.py reads its files from here
import net, score as s
OUT = H / "live_forecasts.csv"; SITE = "https://www.eurocontrol.int"
FILE = SITE + "/ServiceUnits/Dashboard/DataDownload/MonthlyEnRouteSUComponents.xlsx"; PAGE = SITE + "/publication/en-route-service-units-monitoring"
KEEP = ["MAIN", "S1", "S2", "S3"] + s.RIV + s.CO


def italy(fn):
    d = {}
    for y, m, z, v, *_ in openpyxl.load_workbook(fn, read_only=True)["Data"].iter_rows(min_row=2, values_only=True):
        if z == "Italy" and v: d[int(y), s.MONTHS.index(m) + 1] = float(v)
    return d


def use(d):
    """Put these monthly units in the test's code and work the ratios out again from them."""
    s.su.clear(); s.su.update(d); s.ratio.clear()
    s.ratio.update({p: v * 1e6 / (s.units(p) * s.rate[s.q(p)[0]]) for p, v in s.rev.items() if s.units(p)})


def check():
    use(italy(H / "data/su_monthly.xlsx")); n = bad = 0
    for r in csv.DictReader(open(H / "periods.csv", encoding="utf-8")):
        f = s.forecasts(r["period"])
        for k in KEEP: n += 1; bad += (str(round(f[k], 1)) if k in f else "") != r[k]
    print(n, "values rebuilt,", bad, "differ")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("quarter", nargs="?"); ap.add_argument("--check", action="store_true"); ap.add_argument("--rehearse", action="store_true"); a = ap.parse_args(); sys.stdout.reconfigure(encoding="utf-8")
    if a.check: return check()
    p = a.quarter or ""
    if not re.fullmatch(r"20\d\dQ[1-4]", p): ap.error("give a quarter such as 2026Q4")
    y, k = s.q(p); today = dt.date.today(); m3 = s.months(p)[2]; end = dt.date(y + (k == 4), 1 if k == 4 else 3 * k + 1, 1) - dt.timedelta(days=1); last = s.back(p, 1)
    if y not in s.rate: sys.exit(f"no unit rate for {y} in rates.csv; nothing saved")
    if last not in s.rev: sys.exit(f"add {last}'s revenue to revenue.csv first; nothing saved")
    posted, src = "", "saved file"
    if a.rehearse: d = italy(H / "data/su_monthly.xlsx")
    else:
        if today <= end: sys.exit(f"{p} has not ended; nothing saved")
        if p in s.rev: sys.exit(f"{p} is already reported; nothing saved")
        if today > end + dt.timedelta(days=70 if k == 4 else 30): sys.exit("ENAV's results may already be out: too late, nothing saved")
        if OUT.exists() and any(r["quarter"] == p for r in csv.DictReader(open(OUT, encoding="utf-8"))): sys.exit(f"{p} is already saved; nothing changed")
        def get(url, dest):
            st, h, b = net.fetch(url, H / "data/live" / dest, refresh=True)
            if st in (401, 403, 418, 429): sys.exit(f"refused by the server ({st}): stop, do not retry. Nothing saved")
            if st != 200 or not b: sys.exit(f"{url} answered {st}; nothing saved")
            return next((v for x, v in h.items() if x.lower() == "last-modified"), ""), b
        posted, _ = get(FILE, f"su_{today}.xlsx"); src = FILE; d = italy(H / f"data/live/su_{today}.xlsx")
        if m3 not in d:
            print("the monthly file does not have the last month yet; trying the follow-up issue")
            page = get(PAGE, f"page_{today}.html")[1].decode("utf-8", "replace"); L = re.findall(rf'href="([^"]*-{m3[1]:02d}-{m3[0]}-monthly-monitoring-of-traffic\.xls)"', page)
            if not L: sys.exit(f"Eurocontrol has not posted month {m3[1]} of {m3[0]} yet; nothing saved")
            from checks_follow import follow
            src = L[0] if L[0].startswith("http") else SITE + L[0]
            if not src.startswith(SITE + "/"): sys.exit(f"the issue is on another site ({src}); nothing saved")
            posted, _ = get(src, f"mon_{today}.xls"); d.update({x: v for x, v in follow(str(H / f"data/live/mon_{today}.xls")).items() if x not in d})
    if any(x not in d for x in s.months(p)): sys.exit("a month is missing; nothing saved")
    old = dict(s.su); rev = max((abs(d[x] / v - 1) for x, v in old.items() if x in d and x[0] >= y - 1), default=0); use(d)
    if rev > .002: print(f"NOTE: Eurocontrol changed an earlier month by up to {rev:.2%}; today's values are used")
    g = [d[x] / d[x[0] - 1, x[1]] - 1 for x in s.months(p)]
    print("traffic against a year ago, by month:", ", ".join(f"{x:+.1%}" for x in g))
    if not all(-.4 < x < .6 for x in g): sys.exit("the change in traffic looks impossible: check the file. Nothing saved")
    f = s.forecasts(p); assert f["last"] == last, f["last"]
    if a.rehearse and p in s.rev: print("reported:", round(s.rev[p], 1), " miss", f"{f['MAIN'] / s.rev[p] - 1:+.2%}")
    if posted: posted = email.utils.parsedate_to_datetime(posted).date().isoformat()
    row = dict(saved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), quarter=p, file_dated=posted, ratio_from=last, **{n: round(f[n], 1) if n in f else "" for n in KEEP}, unit="EUR million", source=src)
    if a.rehearse: return print("REHEARSAL, nothing saved:", row)
    first = not OUT.exists()
    with open(OUT, "a", newline="", encoding="utf-8") as h: w = csv.DictWriter(h, list(row)); first and w.writeheader(); w.writerow(row)
    print("SAVED", row)
    print("Verdict of the test since the evening of 25 December 2026: build with caution (23 quarters; 20 won against the hardest simple forecast; 4 of the last 8 against ENAV's own numbers).")


if __name__ == "__main__": main()
