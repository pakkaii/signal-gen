"""Live forecast of Alm. Brand's weather claims, % of premiums, for October to December 2026 (results on 28 January 2027). Rules: frozen_choices.json, score.py.

  python forecast_live.py --check                rebuilds the scored test from the saved files; must say "0 differ"
  python forecast_live.py 2026Q4 --no-notice     from 3 January 2027: fetches the days still missing (two requests to DMI) and saves the forecast, once
     --dry                                       the same without saving
     --notice-pct X | --notice-dkk M             instead of --no-notice, if the company has printed the quarter's weather claims (% of premiums, or million kroner)
     --storm-only                                with one of those: the number is the cost of a storm, not of the whole quarter
     --notice-printed YYYY-MM-DD                 its date

MAIN = average claims of the last 8 quarters + slope x (storm index less its average over them) + slope x the same for rain: the formula that was tested.
PLAIN_LINE = the fitted line without the last 8 (as good in the test, but not the fixed formula). BENCHMARK = SAME_NO_TOP, the average of October to December in all
earlier years without the dearest quarter ever (the reviewer's hardest simple forecast), unless the company printed the cost itself: then that number (a storm's cost only
if it is the higher one). SAME_ALL = hardest of the first score. HALF_SAME_LAST4 = hardest as a share of the quarter's own figure.

DAYS. A day counts only if DMI worked it out after the day was over: the file also shows the running day. The rain label is one day early, so the last rain day needed,
"31 December", is the rain of 1 January. While a day is missing nothing is saved and the script is run again the next day. On 8 January, the last day, it saves under the
rule of the test: missing days count for nothing if at least 90% of the days are there; they are named in the row. By our notes Tryg's earliest report comes about nine days after a quarter's end.
Weather: Danish Meteorological Institute (DMI), CC BY 4.0, values changed into indexes. Weights: Eurostat."""
import argparse, collections, csv, datetime as dt, hashlib, json, pathlib, shutil, sys, tempfile
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, review as rv, score as z
from build_index import PAR
z.A = ["claims.csv", "index.csv", "normals.csv"]                                   # score.py would take our options for file names
PERIOD, FIRST_DAY, LAST_DAY = "2026Q4", dt.date(2027, 1, 3), dt.date(2027, 1, 8)
API = "https://opendataapi.dmi.dk/v2/climateData/collections/municipalityValue/items?parameterId={}&timeResolution=day&datetime={}T12:00:00Z/{}T12:00:00Z&limit=300000"
MOST = {"g": 70, "r": 100}                                                       # m/s and mm: anything above was misread
SALES = 82 / .027                                                                # April to June 2026: 82 million kroner of weather claims were 2.7% of premiums


def days(p):
    y, q = int(p[:4]), int(p[5]); a = dt.date(y, 3 * q - 2, 1); e = dt.date(y + (q == 4), 3 * q % 12 + 1, 1)
    return [(a + dt.timedelta(i)).isoformat() for i in range((e - a).days)]


def saved_rows(k, p):
    """daily rows of one quarter from the files of the test: (day, municipality) -> (value, quality mark); a day's rain label can stand in the next year's file"""
    D = set(days(p)); out = {}
    for y in (int(p[:4]), int(p[:4]) + 1):
        f = H / f"data/daily/{PAR[k]}_{y}.csv"
        for r in csv.DictReader(open(f, encoding="utf-8")) if f.exists() else []:
            if r["date"] in D and r["value"] != "": out[r["date"], r["muni"]] = (float(r["value"]), r["qc"])
    return out


def index(p, T):
    """storm and rain index of one quarter from {"g": rows, "r": rows}, by the reviewer's own index code, which gave the values of index.csv"""
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / "data/daily").mkdir(parents=True); shutil.copy(H / "data/pop.json", t / "data/pop.json")
        for k, par in PAR.items():
            with open(t / f"data/daily/{par}_{p}.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f); w.writerow(["date", "muni", "value"]); w.writerows([d, m, v] for (d, m), v in sorted(T[k].items()))
        rv.H = t
        try: i = rv.index()
        finally: rv.H = H
    return dict(S=round(float(i.S[p]), 4), R=round(float(i.R[p]), 4), C=0.)


def row(p, T):
    """every column for quarter p, from the weather in T and the claims of earlier quarters only"""
    cl, ix, nm = z.load(); cl = {q: v for q, v in cl.items() if z.num(q) < z.num(p)}; past = sorted(set(cl) & set(ix), key=z.num); ix[p] = index(p, T)
    f = z.rivals(cl, nm, past, p)[0]; y = pd.Series({**{q: cl[q] for q in past}, p: np.nan}); r = rv.more_rivals(y).loc[p]
    return dict(MAIN=float(z.ours(cl, ix, past, p, "SR")), PLAIN_LINE=float(z.ours(cl, ix, past, p, "SR", False)), SAME_NO_TOP=float(r["same quarter, all years, no top"]),
                SAME_ALL=float(f["sameall"]), HALF_SAME_LAST4=float(r["half same quarter all years, half last 4"]), AVG8=float(f["avg8"]), LAST_QUARTER=f["last"], YEAR_AGO=f["yago"], STORM_INDEX=ix[p]["S"], RAIN_INDEX=ix[p]["R"])


def check():
    bad = [r["file"] for r in csv.DictReader(open(H / "fingerprints.csv", encoding="utf-8")) if hashlib.sha256((H / r["file"]).read_bytes()).hexdigest() != r["sha256"]]
    for f in bad: print("CHANGED SINCE THE TEST:", f)
    cl, ix, nm = z.load(); C = z.counted(z.table(cl, ix, nm)); B = {}
    for c in C: B[c["p"]] = row(c["p"], {k: {a: v for a, (v, _) in saved_rows(k, c["p"]).items()} for k in PAR})      # the live code path, every counted quarter
    gap = max(abs(B[c["p"]]["MAIN"] - c["main"]) for c in C); miss = lambda k: float(np.mean([abs(B[c["p"]][k] - c["y"]) for c in C]))
    won = lambda k, s=C, a="MAIN": sum(abs(B[c["p"]][a] - c["y"]) < abs(B[c["p"]][k] - c["y"]) - 1e-12 for c in s)
    print("back-run through the live code:", ", ".join(f"{c['p']} {B[c['p']]['MAIN']:.2f} (test {c['main']:.2f})" for c in C))
    past = sorted(set(cl) & set(ix), key=z.num); b = z.slopes(cl, ix, past, "SR")[1]; l8 = past[-8:]
    got = dict(files_changed=len(bad), quarters=len(C), back_run_gap=gap, miss=miss("MAIN"), benchmark_miss=miss("SAME_NO_TOP"), won=won("SAME_NO_TOP"), won_last8=won("SAME_NO_TOP", C[-8:]), first_rival_miss=miss("SAME_ALL"), first_rival_won=won("SAME_ALL"),
               plain_line_miss=miss("PLAIN_LINE"), plain_line_won=won("SAME_ALL", C, "PLAIN_LINE"), live_level=float(np.mean([cl[q] for q in l8])), live_storm_slope=b["S"], live_rain_slope=b["R"], live_storm_average=np.mean([ix[q]["S"] for q in l8]), live_rain_average=np.mean([ix[q]["R"] for q in l8]))
    L.compare(got, dict(files_changed=0, quarters=19, back_run_gap=0, miss=.615, benchmark_miss=.802, won=12, won_last8=4, first_rival_miss=.857, first_rival_won=13, plain_line_miss=.618, plain_line_won=14,
                        live_level=2.25, live_storm_slope=.3148, live_rain_slope=.1461, live_storm_average=1.9818, live_rain_average=4.7627), .0006)


def finished(x):
    """was the day over when DMI worked the value out? (calculatedAt is in UTC)"""
    t = dt.datetime.fromisoformat(x["calculatedAt"].replace("Z", "")); t = t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)
    return t >= dt.datetime.fromisoformat(x["to"].replace("Z", "+00:00"))


def weather(today):
    """the quarter's rows: days that had passed DMI's own check when the test was made come from its files, all later ones are asked for again. Returns rows and missing days"""
    T, gone, D = {}, {}, days(PERIOD)
    for k, par in PAR.items():
        old = saved_rows(k, PERIOD); a = min([d for (d, _), (_, qc) in old.items() if qc != "manual"], default=max(d for d, _ in old))      # first day not yet checked then
        T[k] = {x: v for x, (v, _) in old.items() if x[0] < a}; b = dt.date.fromisoformat(a) - dt.timedelta(1)
        s, h, body = net.fetch(API.format(par, b, "2027-01-01"))
        if s in (401, 403, 418, 429): sys.exit(f"DMI refused ({s}): stop, do not retry. Nothing saved")
        if s != 200: sys.exit(f"DMI answered {s}; nothing saved, try tomorrow (last day {LAST_DAY})")
        new = [x["properties"] for x in json.loads(body)["features"]]; out = H / f"data/live/{par}_{today}.csv"; out.parent.mkdir(parents=True, exist_ok=True)
        if any(x["parameterId"] != par or x["value"] is not None and not 0 <= x["value"] <= MOST[k] for x in new): sys.exit(f"{par}: a value that cannot be right; nothing saved")
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow("date muni value to calculated_utc quality".split()); w.writerows([x["from"][:10], x["municipalityId"], x["value"], x["to"], x["calculatedAt"], x["qcStatus"]] for x in new)
        for x in new:
            d = x["from"][:10]
            if d in D and d >= a and x["value"] is not None and finished(x): T[k][d, x["municipalityId"].lstrip("0")] = float(x["value"])
        n = collections.Counter(d for d, _ in T[k]); gone[k] = [d for d in D if n[d] < 90]                              # 98 municipalities; every day of 2011 to 2026 has all
        print(f"{par}: {len(D) - len(gone[k])} of {len(D)} days complete; asked again from {a} on" + (f"; missing: {', '.join(gone[k])}" if gone[k] else ""))
    return {k: {(d, str(int(m))): v for (d, m), v in t.items()} for k, t in T.items()}, gone


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?")
    for x in ("--check", "--dry", "--no-notice", "--storm-only"): ap.add_argument(x, action="store_true")
    for x in ("--notice-pct", "--notice-dkk"): ap.add_argument(x, type=float)
    ap.add_argument("--notice-printed", type=dt.date.fromisoformat); a = ap.parse_args()
    if a.check: return check()
    if a.quarter != PERIOD: ap.error(f"give {PERIOD}")
    today = L.dt.date.today(); L.guard(H, PERIOD, "2026-12-31", LAST_DAY.isoformat(), PERIOD in z.load()[0])
    if today < FIRST_DAY: sys.exit(f"the forecast is dated {FIRST_DAY}; nothing saved")
    n = a.notice_pct if a.notice_pct is not None else a.notice_dkk and 100 * a.notice_dkk / SALES
    if a.no_notice == (n is not None) or a.notice_pct is not None and a.notice_dkk is not None: ap.error("look for a company notice of storm costs first, then give either --no-notice or one number")
    if n is not None and (not a.notice_printed or not dt.date(2026, 10, 1) <= a.notice_printed <= today or not 0 < n < 25): ap.error("the notice needs its date (--notice-printed, not in the future) and a sensible number")
    T, gone = weather(today); miss = [f"{PAR[k]} {d}" for k in gone for d in gone[k]]
    if miss and today < LAST_DAY: sys.exit(f"{len(miss)} days are not complete yet ({', '.join(miss)[:200]}); the rain labelled 31 December is that of 1 January. Nothing saved; try again tomorrow, last day {LAST_DAY}")
    if any(len(g) > .1 * len(days(PERIOD)) for g in gone.values()): sys.exit("more than a tenth of the days is missing: too few for the rule of the test. Nothing saved")
    f = row(PERIOD, T); b = f["SAME_NO_TOP"] if n is None else max(n, f["SAME_NO_TOP"]) if a.storm_only else n
    out = dict(period=PERIOD, unit="% of premiums", MAIN=f.pop("MAIN"), BENCHMARK=b, **f, notice="none" if n is None else f"{n:.2f} {'storm only' if a.storm_only else 'quarter'} {a.notice_printed}", missing_days="; ".join(miss) or "none")
    if a.dry: return print("\n".join(f"{k:16} {v:.3f}" if isinstance(v, float) else f"{k:16} {v}" for k, v in out.items()), "\nDRY RUN, nothing saved")
    L.save(H, out, f["AVG8"], .3, 4)


if __name__ == "__main__": main()
