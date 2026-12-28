"""Live forecast of Meridian Energy's half-year operating profit (EBITDAF) for July to December 2026. Rules: frozen_choices.json, score.py.
Meridian calls that half 2027H1 (first half of its 2027 financial year). NZ$ million. Makes no web request.

  python forecast_live.py --check               rebuilds the scored test and reads saved reports again; must say "0 differ"
  python forecast_live.py 2027H1                saves the forecast, once; add --dry to work it out without saving
     --cost N --cost-last-year N                the cost line (6 months, this year and last) typed in after reading the saved report by eye
  python forecast_live.py 2026H1 --rehearse     back-run on a saved report, nothing saved
  python forecast_live.py 2027H1 --publish      from the results day on: copies the sealed row next to this script, after checking its fingerprint

The row is saved in data/ (never committed) and only its fingerprint in live_fingerprint.csv: with the margin forecast already public,
the row would give away the cost line of a report that is for private use. The row holds a random word, so the numbers cannot be guessed from the fingerprint.

It uses the December report that studies/c_meridian/forecast_live.py downloads and checks, so run that one first: this one stops if the margin forecast is not saved.
MAIN = energy margin forecast - last year's gap between margin and profit - rise in operating costs printed in the report: the tested rule.
HALF_SEASON_GUIDANCE = the benchmark: half (last half + average of the same half in the last two years) / 2, half the company's yearly guidance split as last year.
LAST_HALF_GUIDANCE = the same with last half alone, hardest by the second way of measuring the miss. PLAIN_SUM = sum of the monthly table - last year's gap.
The reviewer's rival "last half x growth in generation" is printed but not saved, because volumes could be worked back from it."""
import argparse, csv, datetime as dt, hashlib, importlib.util, os, pathlib, re, secrets, sys
sys.stdout.reconfigure(encoding="utf-8"); sys.dont_write_bytecode = True; H = pathlib.Path(__file__).resolve().parent; MS = H.parent / "c_meridian"; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, score as z
P, LAST_DAY = "2027H1", "2027-02-17"                       # results expected on 24 February 2027
sys.modules["score"] = z.m; sys.path.insert(0, str(MS)); sp = importlib.util.spec_from_file_location("margin_live", MS / "forecast_live.py"); lv = importlib.util.module_from_spec(sp); sp.loader.exec_module(lv); os.chdir(H)
COLS = dict(MAIN="MAIN", HALF_SEASON_GUIDANCE="r_half_last_half_half_season2+hg", LAST_HALF_GUIDANCE="r_last_half+hg", GUIDANCE="guidance", LAST_HALF="r_last_half", YEAR_AGO="r_year_ago", PLAIN_SUM="B_no_cost_plain_sum")
PRINT = {"ebitdaf.csv": "7041859bef078577", "guidance.csv": "8df9a3c6f5a05e77", "data/costs.csv": "fcc6933b5b8126df", "../c_meridian/margin.csv": "7a6f5e3e0585f3f3", "../c_meridian/data/lines.csv": "cf5802f1426d6409"}


def cost_line(n):
    """six values of 'Employee and Operating Costs': month, a year ago, two months before, total, total a year ago"""
    for _, s in lv.x.text_rows(n):
        if re.match(r"Employee and Operating", s) and ")" in s:
            v = lv.x.nums(re.sub(r"\*", "", s.split(")", 1)[1]))
            if len(v) == 6: return v


def feed(p, typed=None):
    """Puts the saved report's own figures in place of the study's table, then runs the scorer"""
    n = lv.stem(p); os.chdir(MS); got, _ = lv.read(n); day = lv.printed(n, p); gone = [k for k in lv.LINES if k not in lv.OPT and got.get(k) is None]
    if gone: sys.exit(f"lines not found in the monthly table: {gone}. Nothing saved")
    v = cost_line(n); os.chdir(H); c = typed or (v and v[4:])
    if not c: sys.exit("the line 'Employee and Operating Costs' could not be read: read it by eye, then use --cost and --cost-last-year. Nothing saved")
    z.m.L[:] = [r for r in z.m.L if r["report"] not in (n[2:], n[2:] + "c")] + lv.rows(p, got, day); k = (n[2:], 6 if p.endswith("H1") else 12)
    z.C[k], z.CD[k] = c[0] - c[1], day; f = z.forecasts(p)
    if not f or f["_"][1] != z.back(p, 1) or f["_"][2] is None: sys.exit("a part of the forecast is missing (last half's margin or profit, or the costs); nothing saved")
    return f, v, c, day


def check():
    w = lambda h: hashlib.sha256((H / h).read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:16]; bad = [f for f, h in PRINT.items() if w(f) != h]
    if bad: print("CHANGED SINCE THE TEST:", bad)
    ps = z.MAIN14; a, b = (z.rivals(ps, x)[0] for x in "ab"); got = dict(files_changed=len(bad), halves=len(ps), won=z.won(ps, a[1]), won_last8=z.won(ps[-8:], a[1]), miss=z.av(ps, "MAIN", "a"), rival=a[0], won_b=z.won(ps, b[1]), miss_b=z.av(ps, "MAIN", "b"), rival_b=b[0],
               plain_miss=z.av(ps, "B_no_cost_plain_sum", "a"), hardest_as_named=float((a[1], b[1]) == (COLS["HALF_SEASON_GUIDANCE"], COLS["LAST_HALF_GUIDANCE"])))
    old = [(m[1], float(m[2])) for m in re.finditer(r"^(20\d\dH[12]) +[\d.]+ +([\d.]+) ", (H / "out_first.txt").read_text(encoding="utf-8"), re.M)]
    got |= dict(halves_printed=len(old), forecasts_differ=sum(abs(z.F[p]["MAIN"] - x) > .0501 for p, x in old)); off = 0
    for p in ("2025H1", "2026H1", "2026H2"):                 # again through the live path, from the saved report
        x = z.F[p]; f, v, c, day = feed(p); d = max(abs(f[k] - x[k]) for k in COLS.values() if x.get(k) is not None); off += d > 1e-6; print(p, f"from the saved report of {day}: {f['MAIN']:.1f}, as in the test {x['MAIN']:.1f}")
    got["live_path_differs"] = off
    L.compare(got, dict(files_changed=0, halves=14, won=12, won_last8=8, miss=2.60, rival=10.87, won_b=13, miss_b=2.53, rival_b=11.22, plain_miss=3.55, hardest_as_named=1, halves_printed=23, forecasts_differ=0, live_path_differs=0))


SEAL = H / "live_fingerprint.csv"; ROW = H / "data/live_forecasts.csv"
sha = lambda: hashlib.sha256(ROW.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def publish():
    if dt.date.today() < dt.date(2027, 2, 24): sys.exit("the results are due on 24 February 2027; the row stays sealed until they are out")
    if (H / "live_forecasts.csv").exists(): sys.exit("already published")
    if not ROW.exists() or sha() != next(csv.DictReader(open(SEAL, encoding="utf-8")))["sha256"]: sys.exit("the sealed row is missing or does not fit its fingerprint; nothing published")
    (H / "live_forecasts.csv").write_bytes(ROW.read_bytes()); print("fingerprint fits; row copied to live_forecasts.csv")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("half", nargs="?")
    for x in ("--check", "--dry", "--rehearse", "--publish"): ap.add_argument(x, action="store_true")
    for x in ("--cost", "--cost-last-year"): ap.add_argument(x, type=float)
    a = ap.parse_args(); show = lambda f: {k: round(f[v], 1) if f.get(v) is not None else "" for k, v in COLS.items()}
    if a.check: return check()
    if a.publish: return publish()
    if (a.cost is None) != (a.cost_last_year is None): ap.error("give --cost and --cost-last-year together")
    typed = None if a.cost is None else [a.cost, a.cost_last_year]
    if a.rehearse:
        if a.half not in z.E or not (MS / f"data/mor/{lv.stem(a.half)}.pdf").exists(): ap.error("give a past half whose report is saved, such as 2026H1")
        print(f"REHEARSAL {a.half}, nothing saved. Reported {z.E[a.half]:.0f}:", show(feed(a.half, typed)[0])); return
    if a.half != P: ap.error(f"give {P}")
    L.guard(H / "data", P, "2026-12-31", LAST_DAY, P in z.E); n = lv.stem(P)
    s = MS / "live_forecasts.csv"; s = [r for r in csv.DictReader(open(s, encoding="utf-8")) if r["period"] == P] if s.exists() else []
    if not s or not (MS / f"data/mor/{n}.pdf").exists(): sys.exit("the margin forecast for this half is not saved yet: run studies/c_meridian/forecast_live.py 2027H1 first. Nothing saved")
    f, v, c, day = feed(P, typed)
    if abs(f["_"][3] - float(s[0]["MAIN"])) > .06 or day.isoformat() != s[0]["report_printed"]: sys.exit("the margin worked out here is not the one saved by the margin study; nothing saved")
    if not dt.date(2027, 1, 1) <= day <= dt.date.today(): sys.exit(f"the report is dated {day}; nothing saved")
    # the cost line: last year's column as printed a year ago, and five months + December = six months
    os.chdir(MS); g = cost_line("m_2611"); os.chdir(H); ly = next(float(r["this_year"]) for r in z.rd(H / "data/costs.csv") if r["report"] == "2512")
    if abs(c[1] - ly) > 2: sys.exit("last year's costs differ from last year's report by more than 2: read the footnotes by eye. Nothing saved")
    if not typed and g and abs(g[4] + v[0] - v[4]) > 2: sys.exit("five months and December do not add up for the costs: read the line by eye. Nothing saved")
    x = f["r_last_half"]; os.chdir(MS); w = z.m.half(P, f["_"][0], True)["gen"] / z.m.half(z.back(P, 1), f["_"][0], True)["gen"]; os.chdir(H)
    print(f"report printed {day}; last half x growth in generation (not saved): {x * w:.0f}\n")
    r = show(f)
    if a.dry: print(r, "\nDRY RUN, nothing saved"); return
    L.save(H / "data", dict(period=P, months="July to December 2026", report_printed=day.isoformat(), unit="NZ$ million", **r, random_word=secrets.token_hex(16)), x, .5, 1.6)
    with open(SEAL, "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g); w.writerows([["sealed_utc", "period", "sha256"], [dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), P, sha()]])
    print("sealed: commit only", SEAL.name)


if __name__ == "__main__": main()
