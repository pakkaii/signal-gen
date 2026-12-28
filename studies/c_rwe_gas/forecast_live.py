"""Live forecast of the electricity RWE made from gas in Britain, October to December 2026, GWh. Rules: frozen_choices.json, score.py, review.md (point 7).

  python forecast_live.py --check     rebuilds the scored test from the raw Elexon files through the code used here; must say "0 differ"
  python forecast_live.py 2026Q4      from 12 January 2027: gets what is still missing from Elexon, works out the forecasts, saves them once
     --dry                            the same without saving (possible from 1 January)
     --parts N                        at most N downloads this evening (one part = one month of one table, a few seconds); the next evening goes on from there

Six parts: metered output of RWE's 14 units and output of all British gas plants, each for October, November and December. A part that is whole is kept; one with days missing
is asked for again on a later day, never twice on one day. Every half-hour must be there. Only from 20 January on is the test's own rule used: at least 90% of every
unit's half-hours in every month, nothing filled in. No number is typed in here: the count is 62,000 meter readings, not one printed figure.

MAIN = metered output x (printed / counted) over October 2025 to September 2026: the formula that was tested. BARE_COUNT = the metered output as it is, shown beside it as the review asks.
BENCHMARK = output of all British gas plants x RWE's July to September share x the mean past step in that share to the next quarter (hardest in the review). FIRST_RIVAL = without the
step (hardest of the first score). OTHER_MEASURE = half last share, half share of four quarters (hardest by the other way of measuring). SINCE_BREAK = share of the last four quarters x its
usual seasonal step (smallest miss in the last 8 quarters and since October 2025).

THE FIGURE: RWE prints totals since January. October to December = the year 2026 as first printed, less 13,026 GWh, the nine months as first printed on 11 November 2026, also if RWE later
restates those nine months: then the whole change lands in this quarter (100 GWh is about 2% of it).
Contains BMRS data (c) Elexon Limited copyright and database right 2026, 2027."""
import argparse, csv, datetime as dt, hashlib, json, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import pandas as pd
import live_six as L, net, score as z, review as rv, build_signal as bs
from units import UNITS
PERIOD = "2026Q4"; Q = pd.Period(PERIOD, "Q"); LIVE = H / "data/live"; NINE = 13026
FIRST_DAY, GAPS_FROM, LAST_DAY = dt.date(2027, 1, 12), dt.date(2027, 1, 20), dt.date(2027, 1, 22)       # the fastest known data sheet came 23 days after a quarter's end
API = "https://data.elexon.co.uk/bmrs/api/v1/datasets/"
COLS = dict(MAIN="main", BARE_COUNT="raw", BENCHMARK="s_last_step", FIRST_RIVAL="nat_last", OTHER_MEASURE="s_last_avg4", SINCE_BREAK="s_avg4_step", LAST_QUARTER="last", YEAR_AGO="ya")
months = lambda q: [f"{q.year}-{m:02d}" for m in range(q.quarter * 3 - 2, q.quarter * 3 + 1)]
num = lambda q: q.year * 4 + q.quarter - 1                                              # the review's way of numbering quarters


class Some:
    """The study's own functions add up every file in a folder; this shows them only the months asked for."""
    def __init__(s, root, ms, kind=""): s.root, s.ms, s.kind = root, ms, kind
    def __truediv__(s, kind): return Some(s.root, s.ms, kind)
    def glob(s, _): return [p for p in (s.root / s.kind / f"{m}.json" for m in s.ms) if p.exists()]


def units(root, ms): bs.D = Some(root, ms); return bs.meter()                             # one row per unit and day, negative half-hours as zero
def nation(root, ms): bs.D = Some(root, ms); return bs.national().set_index("month").gwh


def row(q, root):
    """every column for quarter q from the raw files in root and the figures printed before q ended its count; the quarter's own printed figure is never handed over"""
    ms = months(q); d = units(root, ms); d = d[d.unit.isin(UNITS)]; x = d.groupby(d.date.str[:7]).mwh.sum() / 1000; n = nation(root, ms)
    if list(x.index) != ms or list(n.index) != ms: sys.exit("a month is missing; nothing saved")
    s = z.signals()[0].copy(); N = pd.read_csv(H / "national.csv").set_index("month").gwh
    for m in ms: s.loc[m], N.loc[m] = x[m], n[m]
    A = {k: v for k, v in z.reported()[0].items() if k < q}
    if max(A) != q - 1: sys.exit("the quarter before is not the newest one in print; nothing saved")
    A[q] = float("nan"); X, NQ = z.agg(s.sort_index(), True), z.agg(N.sort_index(), True)
    a = z.forecasts(A, X, NQ, X, True).set_index("period").loc[str(q)]
    b = [r for r in rv.rows({num(k): v for k, v in A.items()}, {num(k): v for k, v in X.items()}, {num(k): v for k, v in NQ.items()}, 4, 4) if r["period"] == str(q)][0]
    if abs(a.main - b["main"]) > .01: sys.exit("the study's formula and the review's do not agree; nothing saved")
    return b | {k: float(a[k]) for k in ("main", "raw", "nat_last", "last", "ya")}


def holes(kind, m, root):
    """(lowest share of half-hours there is, days that are not whole) for one part; a unit's worst case counts"""
    p = root / kind / f"{m}.json"; days = pd.date_range(m, periods=pd.Period(m).days_in_month, tz="Europe/London")
    due = {d.strftime("%Y-%m-%d"): round((d + pd.DateOffset(days=1) - d).total_seconds() / 1800) for d in days}
    try: r = [x for x in json.loads(p.read_text(encoding="utf-8")) if x["settlementDate"][:7] == m]
    except (OSError, ValueError): return 0., list(due)
    who = "bmUnit" if kind == "b1610" else "fuelType"; have = {(x[who], x["settlementDate"], x["settlementPeriod"]) for x in r}; n = {}
    for u, d, _ in have: n[u, d] = n.get((u, d), 0) + 1
    names = UNITS if kind == "b1610" else ["CCGT"]
    if any(n.get((u, d), 0) > k for u in names for d, k in due.items()): sys.exit(f"{kind} {m} has more half-hours than the day is long: misread. Nothing saved")
    return min(sum(n.get((u, d), 0) for d in due) for u in names) / sum(due.values()), [d for d, k in due.items() if any(n.get((u, d), 0) < k for u in names)]


def collect(today, parts):
    """asks Elexon for each part that is not whole yet, one request each; a refusal is final"""
    stop = LIVE / "refused.txt"; done = 0
    if stop.exists(): sys.exit(f"Elexon refused earlier ({stop.read_text(encoding='utf-8')}): no retry. Tell the owner. Nothing saved")
    for kind in ("b1610", "fuelhh"):
        for m in months(Q):
            p = LIVE / kind / f"{m}.json"; a = dt.date.fromisoformat(m + "-01"); n = (a + dt.timedelta(days=32)).replace(day=1)
            if not holes(kind, m, LIVE)[1]: print(f"{kind} {m}: whole, kept"); continue
            if p.exists() and dt.date.fromtimestamp(p.stat().st_mtime) == today: print(f"{kind} {m}: not whole, already asked for today"); continue
            if done == parts: sys.exit(f"{done} downloads done, as asked; the rest tomorrow with the same command. Nothing saved")
            what = "&".join(f"bmUnit={u}" for u in UNITS) if kind == "b1610" else "fuelType=CCGT"; done += 1; p.parent.mkdir(parents=True, exist_ok=True)
            s, _, b = net.fetch(f"{API}{kind.upper()}/stream?settlementDateFrom={a - dt.timedelta(days=1)}&settlementDateTo={min(n + dt.timedelta(days=1), today)}&{what}", p, refresh=True)
            if s in (401, 403, 418, 429): stop.write_text(f"{today}, status {s}", encoding="utf-8"); sys.exit(f"refused by Elexon ({s}): stop, do not retry. Nothing saved")
            if s != 200 or not b: sys.exit(f"Elexon answered {s}, {len(b)} bytes; nothing saved, go on tomorrow with the same command (last day {LAST_DAY})")
            print(f"{kind} {m}: fetched, {len(b):,} bytes", flush=True)


def whole(today, root):
    """days with half-hours missing; stops when that is not allowed"""
    H1 = {(k, m): holes(k, m, root) for k in ("b1610", "fuelhh") for m in months(Q)}; bad = {k: v for k, v in H1.items() if v[1]}
    for (k, m), (s, d) in bad.items(): print(f"{'RWE units' if k == 'b1610' else 'all gas plants'} {m}: {s:.1%} of the half-hours there, days not whole: {', '.join(d)}")
    if any(v[0] < .9 for v in bad.values()): sys.exit("under 90% of the half-hours of a month: the test's rule forbids a forecast. Nothing saved; try tomorrow")
    if bad and today < GAPS_FROM: sys.exit(f"half-hours are missing: try tomorrow. From {GAPS_FROM} on gaps under 10% are allowed, as in the test. Nothing saved")
    return len({d for (k, _), v in bad.items() if k == "b1610" for d in v[1]}), len({d for (k, _), v in bad.items() if k == "fuelhh" for d in v[1]})


def misread(root, old=H / "data"):
    """Against the files of 28 December 2026 on days present in both, and against each unit's best month ever. Stops if something is far off."""
    ms = months(Q); a, b = units(root, ms), units(old, ms); j = a.merge(b, on=["unit", "date"]); d = j.mwh_x.sum() / j.mwh_y.sum() - 1
    e = j[j.date >= "2026-12-03"]; print(f"same days as downloaded on 28 December: {d:+.2%}" + (f"; 3 to 17 December, then Elexon's first count, now {e.mwh_x.sum() / e.mwh_y.sum() - 1:+.2%}" if len(e) else ""))
    if abs(d) > .02: sys.exit("days known since 28 December changed by more than 2%: perhaps misread. Nothing saved; look at the files by eye")
    top = pd.read_csv(H / "monthly_units.csv").groupby("unit").metered_gwh.max(); g = a.groupby(["unit", a.date.str[:7]]).mwh.sum() / 1000
    odd = [f"{u} {m}" for (u, m), v in g.items() if v > 1.15 * top[u]]
    if odd: sys.exit("more output than in any month since 2019 by over 15%, perhaps misread: " + ", ".join(odd) + ". Nothing saved")
    n = nation(root, ms) / nation(old, ms) - 1
    if n[:2].abs().max() > .02: sys.exit("the output of all gas plants in October or November changed by more than 2%: perhaps misread. Nothing saved")
    if a.mwh.sum() / 1000 > .5 * nation(root, ms).sum(): sys.exit("RWE's units made more than half of all British gas power: misread. Nothing saved")


def check():
    bad = [r[1] for r in csv.reader(open(H / "fingerprints.csv", encoding="utf-8")) if len(r[0]) == 64 and hashlib.sha256((H / r[1]).read_bytes()).hexdigest() != r[0]]
    for f in bad: print("CHANGED SINCE THE TEST:", f)
    M, N = z.signals()[0].dropna().to_dict(), pd.read_csv(H / "national.csv").set_index("month").gwh.to_dict(); half = rv.printed()[1]
    c = [r for r in rv.rows(half, rv.total(M, 2), rv.total(N, 2), 2, 1) if r["year"] >= 2017 and r["period"] != "2019H1"]      # the half-years: only the test needs them
    was = pd.read_csv(H / "periods.csv").set_index("period"); real = z.reported()[0]; diff = gaps = 0; shown = []
    for q in pd.period_range("2024Q1", "2026Q3", freq="Q"):
        r = row(q, H / "data"); gaps += sum(len(holes("b1610", m, H / "data")[1]) for m in months(q)); r["actual"] = real[q]; c.append(r); w = was.loc[str(q)]
        diff += any(abs(r[k] - w[k]) > .02 for k in ("main", "raw", "nat_last", "last", "ya")); shown.append(f"{q} {r['main']:.0f}")
    print("back-run from the raw files through the live code, GWh:", ", ".join(shown)); c = pd.DataFrame(c); k = list(c.columns); names = k[k.index("ya"):]
    full, last8, since = rv.score(c, names, 1), rv.score(c.tail(8), names, 1), rv.score(c.tail(4), names, 1); two = rv.score(c, names, 2); first = rv.score(c, ["nat_last"], 1); bare = rv.score(c, names, 1, "raw")
    print("hardest:", full["rival"], "| other measure:", two["rival"], "| last 8:", last8["rival"], "| since October 2025:", since["rival"])
    ok = [full["rival"], two["rival"], last8["rival"], since["rival"]] == [COLS[k] for k in ("BENCHMARK", "OTHER_MEASURE", "SINCE_BREAK", "SINCE_BREAK")]
    L.compare(dict(files_changed=len(bad), periods=len(c), quarters_that_differ=diff, days_with_gaps=gaps, rivals_as_in_review=ok, won=int(full["won"][:2]), won_last8=full["last8"], miss=full["miss"], benchmark_miss=full["rival_miss"], first_rival_won=int(first["won"][:2]),
                   first_rival_miss=first["rival_miss"], other_measure_miss=two["rival_miss"], bare_count_miss=bare["miss"], last8_rival_miss=last8["rival_miss"], miss_since_break=since["miss"], rival_since_break=since["rival_miss"], nine_months=sum(real[Q - i] for i in (1, 2, 3))),
              dict(files_changed=0, periods=16, quarters_that_differ=0, days_with_gaps=0, rivals_as_in_review=1, won=12, won_last8=6, miss=2.49, benchmark_miss=6.94, first_rival_won=12, first_rival_miss=7.17, other_measure_miss=6.18, bare_count_miss=2.43, last8_rival_miss=4.59, miss_since_break=7.2, rival_since_break=2.73, nine_months=NINE))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?")
    for x in ("--check", "--dry"): ap.add_argument(x, action="store_true")
    ap.add_argument("--parts", type=int, default=6); a = ap.parse_args()
    if a.check: return check()
    if a.quarter != PERIOD: ap.error(f"give {PERIOD}")
    today = L.dt.date.today(); L.guard(H, PERIOD, "2026-12-31", LAST_DAY.isoformat(), Q in z.reported()[0])
    if today < FIRST_DAY and not a.dry: sys.exit(f"the forecast is dated {FIRST_DAY}, 12 days after the quarter, as in the test; until then only --dry. Nothing saved")
    collect(today, a.parts); gaps = whole(today, LIVE); misread(LIVE); r = row(Q, LIVE)
    out = dict(period=PERIOD, unit="GWh", days_not_whole=gaps[0], all_plants_days_not_whole=gaps[1], **{k: float(r[v]) for k, v in COLS.items()})
    print(f"printed / counted over the last four quarters: {out['MAIN'] / out['BARE_COUNT']:.3f} (0.90, 0.94, 1.05, 0.91 one by one; near 1.00 before October 2025; cause unknown). Errors of 4% to 11% are to be expected")
    if a.dry: return print("\n".join(f"{k:26} {v:.1f}" if isinstance(v, float) else f"{k:26} {v}" for k, v in out.items()), "\nDRY RUN, nothing saved")
    L.save(H, out, out["YEAR_AGO"], .4, 2.0)


if __name__ == "__main__": main()
