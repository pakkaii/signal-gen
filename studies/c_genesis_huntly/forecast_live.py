"""Live forecast of Genesis Energy's electricity from its Huntly power station (all its thermal output), October to December 2026, GWh. Rules: frozen_choices.json, score.py.

  python forecast_live.py --check       rebuilds the scored test, runs four past quarters through the code used here; must say "0 differ"
  python forecast_live.py 2026Q4        looks for the regulator's December file, checks all three months, saves the forecast, once
     --dry                              the same without saving
     --from-disk YYYY-MM-DD             no request: use files put by hand in data/live/md/ and data/live/grid/ (202612.csv), posted on this date
     --owner-ruled "TEXT"               only after the owner has ruled on a gap this script stopped at; the text is saved with the forecast
  python forecast_live.py --look        after saving: has the regulator replaced a file of July to December since? Never saves a forecast

MAIN = counted this quarter x last quarter's reported / counted (the formula that was tested). FIXED_GAP = counted + last quarter's difference, never below zero (better in the test, seen after
the score). BENCHMARK = a line fitted on national coal and gas output over the last 20 quarters (smallest miss in the review). SHARE, FIRST_LINE = the two hardest of the first score; MIX = the
reviewer's hardest by the other measure. The rivals use the same files, the same day, but no named station.
THE GAP CHECK: the plant file has no rows for Huntly's Unit 6 since 1 October 2026, but the regulator's own meter file at Huntly's grid point shows power on nearly all those days. While a month
lacks more than 2 GWh the script saves nothing. Source: Electricity Authority Te Mana Hiko, www.emi.ea.govt.nz, CC BY 4.0."""
import argparse, calendar, collections, contextlib, csv, datetime as dt, hashlib, io, pathlib, runpy, shutil, sys, tempfile
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, score as z, review as rv
PERIOD, LAST_DAY = "2026Q4", "2027-01-18"; Q, Q20 = z.I(PERIOD), z.I("2020Q3"); LIVE = H / "data/live"      # results 21 January, New Zealand time; that can be the 20th here
MONTHS = ["202607", "202608", "202609", "202610", "202611", "202612"]; NEW = MONTHS[3:]; DEC = NEW[-1]
URL = dict(md="https://www.emi.ea.govt.nz/Wholesale/Datasets/Generation/Generation_MD/%s_Generation_MD.csv", grid="https://www.emi.ea.govt.nz/Wholesale/Datasets/Metered_data/Grid_import/%s_Grid_import.csv")
KNOWN = {("GENE", "huntly_1_4", "coal"), ("GENE", "huntly_e3p", "gas"), ("GENE", "huntly_p40", "gas"), ("WAIK", "rotohiko", "ele")}; GAP = 2.0      # GWh a month; September 2026, a month with all rows, had 0.8
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))


def halves(r): return [float(x) if (x := (r.get(f"TP{i}") or "").strip("\x00 ")) else 0. for i in range(1, 51)]


def count(folder, before=None):
    """Counts folder/md/*.csv with the study's own count.py and lays the months over those of the test. Returns score.load() on the result."""
    old = net.DATA, net.HERE, z.HERE; net.DATA = net.HERE = folder; (folder / "merged").mkdir(parents=True, exist_ok=True)
    try:
        if list((folder / "md").glob("*.csv")):
            with contextlib.redirect_stdout(io.StringIO()): runpy.run_path(str(H / "count.py"), run_name="__main__")
            new = {r["month"]: r for r in rd(folder / "counted.csv")}
        else: new = {}
        rows = {r["month"]: r for r in rd(H / "counted.csv") if not before or r["month"] < before} | new
        with open(folder / "merged/counted.csv", "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, list(rows["202601" if "202601" in rows else max(rows)])); w.writeheader(); w.writerows(rows[m] for m in sorted(rows))
        z.HERE = folder / "merged"; return z.load()
    finally: net.DATA, net.HERE, z.HERE = old


def row(t, x):
    """every column for quarter t from the tables x = score.load(); figures reported for t or later are not used"""
    C, R, Hi, k19, P, S = x; R = {i: v for i, v in R.items() if i < t}; Hi = {i: v for i, v in Hi.items() if i < t}
    if t - 1 not in Hi or t not in C or t - 1 not in C: sys.exit("the quarter before, or a month of this one, is missing; nothing saved")
    o, v = z.ours(C, R, k19, t), z.rivals(C, Hi, P, S, t); N = {a: {i: C[i][b] for i in C} for a, b in dict(fA="natA", fT="natT", coal="coal", gasA="gas", gasT="gas_thrml").items()}
    ln = lambda n, e=0.: rv.line(t, ["coal", "gasA"], N=N, last=n, skip=(Q20,), carry=e); share = rv.share4(t, N=N); gap = o.get("B count + last quarter's difference")
    return dict(MAIN=o["MAIN count x last quarter's ratio"], FIXED_GAP=None if gap is None else max(0., gap), BENCHMARK=ln(20), SHARE=share, FIRST_LINE=v["L line on coal and gas"], MIX=(share + max(0., ln(12, .5))) / 2, PLAIN_COUNT=o["S1 plain count"], LAST_QUARTER=Hi[t - 1], YEAR_AGO=Hi[t - 4])


def check():
    bad = 0
    for l in open(H / "inputs_sha256.txt"):
        if len(l.split(None, 1)[0]) != 64: continue
        want, name = l.split(None, 1); name = name.strip(" *\n"); b = b"".join(f.read_bytes() for f in sorted((H / "data/md").glob("*.csv"))) if name.startswith("all") else (H / name if name == "counted.csv" else H / "data" / name).read_bytes()
        if hashlib.sha256(b).hexdigest() != want: bad += 1; print("CHANGED SINCE THE TEST:", name)
    x = z.load(); R = x[1]; ts = [t for t in z.COUNTED if t in R]; F = {t: row(t, x) for t in ts}; M = z.build()[2]["MAIN count x last quarter's ratio"]; back = []
    for t in ts[-4:]:                                                            # as on the day: the quarter's three raw files counted afresh, nothing later on file
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); (d / "md").mkdir(); ms = [f"{t // 4}{3 * (t % 4) + k:02d}" for k in (1, 2, 3)]; [shutil.copy(H / f"data/md/{m}.csv", d / "md") for m in ms]; b = row(t, count(d, ms[0]))
        back.append(abs(b["MAIN"] - M[t]) > 1e-3 or any(abs(b[k] - F[t][k]) > .01 for k in b)); print("back-run", z.Q(t), f"{b['MAIN']:.1f}, scored forecast {M[t]:.1f} GWh")
    g = lambda k, how: z.miss({t: F[t][k] for t in ts}, R, ts, how); w = lambda k, s=ts, a="MAIN": z.wins({t: F[t][a] for t in s}, {t: F[t][k] for t in s}, R, s); own = [t for t in ts if F[t]["FIXED_GAP"] is not None]
    fg = {t: F[t]["FIXED_GAP"] for t in own}; sep = [gaps(m, H / f"data/md/{m}.csv", LIVE / f"grid/{m}.csv")[2] for m in MONTHS[2:5]]
    L.compare(dict(files_changed=bad, quarters=len(ts), back_run_differs=sum(back), forecasts_differ=sum(abs(F[t]["MAIN"] - M[t]) > 1e-9 for t in ts), miss_a=g("MAIN", "a"), miss_b=g("MAIN", "b"), benchmark_a=g("BENCHMARK", "a"), won=w("BENCHMARK"), won_last8=w("BENCHMARK", ts[-8:]),
                   first_line_a=g("FIRST_LINE", "a"), first_line_won=w("FIRST_LINE"), share_a=g("SHARE", "a"), share_b=g("SHARE", "b"), share_won=w("SHARE"), share_last8=w("SHARE", ts[-8:]), mix_b=g("MIX", "b"), mix_won=w("MIX"), fixed_gap_a=z.miss(fg, R, own, "a"), fixed_gap_b=z.miss(fg, R, own, "b"), months_flagged_sep_oct_nov=sum(s > GAP for s in sep), september_flagged=sep[0] > GAP),
              dict(files_changed=0, quarters=13, back_run_differs=0, forecasts_differ=0, miss_a=.87, miss_b=2.07, benchmark_a=5.85, won=10, won_last8=6, first_line_a=10.28, first_line_won=12, share_a=10.72, share_b=10.75, share_won=10, share_last8=5, mix_b=8.84, mix_won=11, fixed_gap_a=.21, fixed_gap_b=.53, months_flagged_sep_oct_nov=2, september_flagged=0))


def gaps(m, plant, grid):
    """(plant file, meter file, what the meter shows above the plant file half-hour by half-hour), GWh at Huntly's grid point"""
    A, B = collections.defaultdict(lambda: [0.] * 50), collections.defaultdict(lambda: [0.] * 50)
    for f, k, S in ((plant, "POC_Code", A), (grid, "POC", B)):
        for r in rd(f):
            if r[k] == "HLY2201": S[r["Trading_Date"]] = [a + b for a, b in zip(S[r["Trading_Date"]], halves(r))]
    s = lambda S: sum(map(sum, S.values())) / 1e6; return s(A), s(B), sum(max(0., b - a) for d in B for a, b in zip(A[d], B[d])) / 1e6


def whole(m, f):
    """stops at a month that is not all there; returns the Huntly units without rows"""
    rows = rd(f); n = calendar.monthrange(int(m[:4]), int(m[4:]))[1]; days = {r["Trading_Date"] for r in rows}
    if days != {f"{m[:4]}-{m[4:]}-{d:02d}" for d in range(1, n + 1)}: sys.exit(f"the file of {m} holds {len(days)} of {n} days: not whole. Nothing saved, try tomorrow")
    seen = {(r["Nwk_Code"], r["Gen_Code"].lower(), r["Fuel_Code"].strip().lower()) for r in rows if r["Site_Code"] == "HLY" or "huntly" in r["Gen_Code"].lower()}
    if seen - KNOWN: sys.exit(f"{m} has a new kind of row at Huntly: {sorted(seen - KNOWN)}. The owner has to rule on it; nothing saved")
    return [u for u in ("huntly_1_4", "huntly_e3p", "huntly_p40") if u not in {s[1] for s in seen}]


def ask(kind, m, dest=None):
    """One request (only the date stamp if dest is None). Returns status and stamp."""
    if dest: dest.parent.mkdir(parents=True, exist_ok=True)
    s, h, b = net.fetch(URL[kind] % m, dest, head=dest is None, refresh=True)
    if s in (401, 403, 418, 429): sys.exit(f"refused by the server ({s}): stop for good, do not retry. Nothing saved")
    if s not in (200, 404): sys.exit(f"the regulator's site answered {s}; nothing saved, try tomorrow (last day {LAST_DAY})")
    if s == 200 and dest and not b.lstrip(b"\xef\xbb\xbf").startswith((b"Site_Code,", b"POC,")): dest.unlink(); sys.exit("the file is not the usual table; look at the page by eye. Nothing saved")
    return s, next((v for k, v in h.items() if k.lower() == "last-modified"), "")


def stamps():
    """newest stamp of each saved monthly plant file, from the log of requests"""
    return {r[7][-10:-4]: r[6] for r in csv.reader(open(H / "requests_log.csv", encoding="utf-8")) if len(r) > 7 and r[4] == "200" and r[7] in (f"data/md/{r[7][-10:]}", f"data/live/md/{r[7][-10:]}")}


def refresh():
    f = LIVE / f"md/{DEC}.csv"
    if not f.exists() and ask("md", DEC, f)[0] == 404: sys.exit("the December file is not out yet; nothing saved")
    old = stamps()
    for m in MONTHS:                                                             # a file replaced since we saved it is taken anew
        if m != DEC or f.stat().st_mtime < dt.datetime.now().timestamp() - 3600:
            s, new = ask("md", m)
            if s != 200 or not new: sys.exit(f"no date stamp for the file of {m}; nothing saved, try tomorrow")
            if new != old.get(m): print(f"the file of {m} was replaced ({old.get(m)} -> {new}); taking the new one"); ask("md", m, LIVE / f"md/{m}.csv")
    if not (LIVE / f"grid/{DEC}.csv").exists() and ask("grid", DEC, LIVE / f"grid/{DEC}.csv")[0] == 404: sys.exit("the December meter file is not out yet, so the gap check cannot be made; nothing saved, try tomorrow")
    return stamps()


def look():
    p = H / "live_files.csv"
    if not p.exists(): sys.exit("nothing saved yet, so nothing to compare")
    n = 0
    for r in rd(p): s, new = ask("md", r["month"]); d = new != r["stamp"]; n += d; print(r["month"], r["stamp"], f"REPLACED: {new or s}" if d else "same")
    print(f"{n} of {len(MONTHS)} files replaced since the forecast was saved. The saved forecast stays as it is.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?")
    for x in ("--check", "--dry", "--look"): ap.add_argument(x, action="store_true")
    ap.add_argument("--from-disk", type=dt.date.fromisoformat); ap.add_argument("--owner-ruled", default=""); a = ap.parse_args()
    if a.check: return check()
    if a.look: return look()
    if a.quarter != PERIOD: ap.error(f"give {PERIOD}")
    L.guard(H, PERIOD, "2026-12-31", LAST_DAY, Q in z.load()[1])
    if a.from_disk:
        if not dt.date(2027, 1, 1) <= a.from_disk <= dt.date.today(): sys.exit("that date does not fit a December file; nothing saved")
        if not all((LIVE / k / f"{DEC}.csv").exists() for k in URL): sys.exit("put both December files in data/live/md/ and data/live/grid/ first, named 202612.csv; nothing saved")
        st = stamps() | {DEC: a.from_disk.isoformat() + " (by hand)"}
    else: st = refresh()
    P = {m: f if (f := LIVE / f"md/{m}.csv").exists() else H / f"data/md/{m}.csv" for m in MONTHS}; stop, idle = [], []
    x = count(LIVE); C = {r["month"]: r for r in rd(LIVE / "merged/counted.csv")}
    for m in MONTHS:
        no = whole(m, P[m]); hly = sum(float(C[m][f"hly_{u}_gwh"]) for u in ("rank", "5", "6", "other"))
        if m not in NEW: continue
        plant, grid, more = gaps(m, P[m], LIVE / f"grid/{m}.csv"); idle += [f"{m[4:]}:{u}" for u in no]
        print(f"{m}: plant file {plant:.1f} GWh at Huntly, meter {grid:.1f}, meter above plant file {more:.1f}; no rows for {', '.join(no) or 'none'}")
        if abs(plant - hly) > .01: sys.exit("two counts of Huntly's output differ; nothing saved")
        if not .75 < float(C[m]["all_gwh"]) / float(C[f"{int(m[:4]) - 1}{m[4:]}"]["all_gwh"]) < 1.33: sys.exit(f"national output of {m} is far from a year ago: file misread or not whole. Nothing saved")
        if more > GAP: stop.append(f"{m} lacks about {more:.1f} GWh that the meter shows")
        if float(C[m]["hly_rank_gwh"]) <= 0: stop.append(f"{m} has no coal output at Huntly")
    if stop and not a.owner_ruled: sys.exit("THE PLANT FILE LOOKS INCOMPLETE: " + "; ".join(stop) + f". The formula would come out too low. Nothing saved. Tell the owner once; try again each evening until {LAST_DAY}, as the regulator replaces files")
    out = dict(period=PERIOD, unit="GWh", december_file=st.get(DEC, ""), no_rows=" ".join(idle) or "none", note="; ".join(stop + [a.owner_ruled] if stop else []) or "none", **row(Q, x))
    if a.dry: return print("\n".join(f"{k:16} {v:.1f}" if isinstance(v, float) else f"{k:16} {v}" for k, v in out.items()), "\nDRY RUN, nothing saved")
    L.save(H, out, out["PLAIN_COUNT"], .8, 1.1)
    with open(H / "live_files.csv", "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(["month", "stamp", "sha256"]); w.writerows([m, st.get(m, ""), hashlib.sha256(P[m].read_bytes()).hexdigest()] for m in MONTHS)


if __name__ == "__main__": main()
