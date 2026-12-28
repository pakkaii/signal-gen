"""Live forecast of Toho's cinema revenue for September to November 2026 (results on 14 January 2027). Rules: frozen_choices.json, score.py.

  python forecast_live.py --check     rebuilds the scored test and checks October's correction; must say "0 differ"
  python forecast_live.py 2026Q3FY    saves the forecast, once; add --dry to work it out without saving

MAIN = the same quarter a year ago x growth of the three months' takings (the fixed formula M). LAST_QUARTER_FORM = last quarter's revenue x change in takings
since then (B2; better in the test, found after the score). OUTLOOK_SHARE = the forecast to beat: Toho's yearly outlook for its cinemas x this quarter's usual
share of the year, last three years. HARDEST_FIRST_SCORE = the hardest one of the first score (O4LY). In millions of yen. Makes no web request."""
import json, argparse, csv, datetime as dt, hashlib, pathlib, re, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, score as z
from masked import text
PERIOD, I = "2026Q3FY", 4 * 2027 + 2                       # third quarter of the year to February 2027
RESULTS = dt.date(2027, 1, 14); CUT = RESULTS - dt.timedelta(days=5)
flat = lambda f: re.sub(r"\s+", "", unicodedata.normalize("NFKC", text(H / "data/cinemas" / f))); num = lambda s: float(s.replace(",", ""))


def october():
    """The corrected October total and growth, from the correction of 17 November, checked against the running totals of November's notice."""
    t = flat("2026-10_2026-11-17.pdf"); n = flat("2026-11_2026-12-09.pdf"); m = re.search(r"訂正前:([\d,]+)百万円、訂正後:([\d,]+)百万円", t)
    a = [(num(v), num(g)) for v, g in re.findall(r"は次のとおりです。([\d,]+)百万円\(前年比([\d.]+)%\)", t)]
    if not m or [x[0] for x in a] != [num(m[1]), num(m[2]), num(m[2])] or a[1] != a[2]: sys.exit("October's correction could not be read; nothing saved")
    v = re.search(r"は次のとおりです。([\d,]+)百万円\(前年比([\d.]+)%\)1月~11月累計興行収入([\d,]+)百万円", n)
    year = sum(z.get(z.TK, f"2026-{k:02d}", CUT)[1] for k in range(1, 10)) + a[1][0] + num(v[1])
    return a[1], abs(year - num(v[3]))                     # months are printed rounded down, so the gap is a few millions at most


def benchmark(i, cut):
    o = sorted(x for x in z.O if x[1] == i // 4 and x[0] <= cut and x[3])
    if not o or any(4 * (i // 4 - j) + k not in z.R for j in (1, 2, 3) for k in range(4)): return z.R[i - 4]
    return o[-1][3] * z.mean(*[z.R[i - 4 * j] / sum(z.R[4 * (i // 4 - j) + k] for k in range(4)) for j in (1, 2, 3)])


def row():
    (v, g), gap = october()
    if gap > 15: sys.exit(f"the running total does not fit October's correction ({gap:.0f} out); nothing saved")
    z.TK["2026-10"] = [(dt.date(2026, 11, 17), v, g)]; ms = z.months(I)
    if ms != ["2026-09", "2026-10", "2026-11"] or I - 1 not in z.R or I in z.R: sys.exit("the quarter does not fit the figures on file; nothing saved")
    f, k = z.ours(I, CUT), z.rivals(I, CUT, z.R, 0)[0]
    return dict(MAIN=f["M"], LAST_QUARTER_FORM=f["B2"], OUTLOOK_SHARE=benchmark(I, CUT), HARDEST_FIRST_SCORE=k["O4LY"], AVG4_SEASON_PRICE=k["A4S+p"])


def check():
    C = []
    for i in sorted(z.R):
        if z.REL.get(i) is None or i - 4 not in z.R or i - 1 not in z.R or any("2020-01" <= m <= "2023-12" for m in z.months(i)): continue
        cut = z.REL[i] - dt.timedelta(days=5)
        if z.tak(z.TK, i, cut): f = z.ours(i, cut); C.append([100 * abs(x / z.R[i] - 1) for x in (f["M"], f["B2"], benchmark(i, cut), z.rivals(i, cut, z.R, 0)[0]["O4LY"])])
    m = lambda k: sum(c[k] for c in C) / len(C); w = lambda a, b, s=C: sum(c[a] < c[b] for c in s)
    (v, g), gap = october(); changed = sum(hashlib.sha256((H / "data" / r["file"]).read_bytes()).hexdigest() != r["sha256"] for r in csv.DictReader(open(H / "fingerprints.csv", encoding="utf-8")))
    L.compare(dict(quarters=len(C), won=w(0, 2), won_last8=w(0, 2, C[-8:]), miss=round(m(0), 1), rival=round(m(2), 1), first_rival=round(m(3), 1), other_form=round(m(1), 2), other_won=w(1, 2), other_last8=w(1, 2, C[-8:]), october_growth=g, running_total_fits=float(gap <= 15), files_changed=changed),
              dict(quarters=38, won=32, won_last8=6, miss=2.3, rival=10.0, first_rival=11.0, other_form=1.65, other_won=34, other_last8=8, october_growth=json.load(open(pathlib.Path(__file__).resolve().parent / "data/live_check.json"))["october_growth"], running_total_fits=1, files_changed=0))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?"); ap.add_argument("--check", action="store_true"); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
    if a.check: return check()
    if a.quarter != PERIOD: ap.error(f"give {PERIOD}")
    if L.saved(H, PERIOD): sys.exit(f"{PERIOD} is already saved; nothing changed")
    if dt.date.today() > CUT: sys.exit(f"after {CUT} the results are too near; nothing saved")
    r = row()
    if a.dry: print({k: round(v) for k, v in r.items()}); return
    L.save(H, dict(period=PERIOD, months="September to November 2026", unit="million yen", last_notice="2026-12-09", **r), z.R[I - 4], .7, 1.4)


if __name__ == "__main__": main()
