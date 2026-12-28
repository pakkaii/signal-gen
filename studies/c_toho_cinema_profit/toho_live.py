"""Shared by the two live forecasts of Toho for September to November 2026: ../c_toho_cinema_profit and ../c_toho_distribution (forecast_live.py in each).
Reads Toho's own news list (one request), the corrected October notice and the yearly outlook in the newest slides. Results: 14 January 2027."""
import argparse, csv, datetime as dt, hashlib, importlib.util, json, pathlib, re, subprocess, sys, time, unicodedata
H = pathlib.Path(__file__).resolve().parent; V = H.parent / "c_toho_cinema_revenue"; sys.path.insert(0, str(H.parent))
import live_six as L
PERIOD, I, MONTHS = "2026Q3FY", 4 * 2027 + 2, ["2026-09", "2026-10", "2026-11"]     # third quarter of the year to February 2027
END, RESULTS = "2026-11-30", dt.date(2027, 1, 14); CUT = RESULTS - dt.timedelta(days=5); LAST_NOTICE, KNOWN = "2026-12-09", "2026-12-18"
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"))); num = lambda s: float(s.replace(",", ""))


def load(path, name):
    """A script of another study as a module; the studies share file names (score, masked, net), so none of them stays behind."""
    keep = {k: sys.modules.pop(k, None) for k in ("score", "masked", "net")}; paths = sys.path[:]; sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    sys.path[:] = paths
    for k, v in keep.items():
        sys.modules.pop(k, None)
        if v: sys.modules[k] = v
    return m


def october():
    """Corrected October takings of the cinemas, read and checked by the live script of the cinema revenue study: (print date, value, growth)."""
    (v, g), gap = load(V / "forecast_live.py", "toho_revenue_live").october()
    if gap > 15: sys.exit(f"the running total does not fit October's correction ({gap:.0f} out); nothing saved")
    return dt.date(2026, 11, 17), v, g


def outlook(cinema_year, film_year):
    """Yearly outlook for cinemas and film distribution in the slides of 15 October 2026, found beside last year's printed totals."""
    t = unicodedata.normalize("NFKC", subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(V / "data/slides/2027-2.pdf"), "-"], capture_output=True).stdout.decode("utf8", "replace"))
    out = []
    for v in (cinema_year, film_year):
        m = {num(x) for p in t.split("\f") if "通期業績" in p for x in re.findall(rf"{v:,.0f}\s+([\d,]{{5,}})", p)}
        if len(m) != 1: sys.exit("the yearly outlook in the October slides could not be read; nothing saved")
        out.append(m.pop())
    return out


def changed(folder):
    """Number of input files that differ from the fingerprints taken before the score."""
    return sum(hashlib.sha256((folder / (r["file"] if "/" in r["file"] else "data/" + r["file"])).read_bytes()).hexdigest() != r["sha256"] for r in rd(folder / "fingerprints.csv"))


def judge(items, typed_date):
    """Reads titles of the news list. Returns a reason to stop, or None."""
    T = [(o["date"][:10], unicodedata.normalize("NFKC", o["title"])) for o in items]
    if sum(d == LAST_NOTICE and "興行成績速報" in t for d, t in T) != 2: return "the news list does not show the two notices of 9 December 2026; it was probably misread"
    for d, t in T:
        if d <= "2026-10-15": continue
        if "第3四半期" in t and "決算" in t: return f"the results are out ({d})"
        if re.search("業績予想|業績見通し|業績の見通し|配当予想", t): return f"an outlook was changed on {d}: the simple forecasts need it"
        if "訂正" in t and re.search("決算|説明資料", t): return f"a results paper was corrected on {d}: read it first"
        if "訂正" in t and "興行" in t and d > "2026-11-17" and d != typed_date: return f"a takings notice was corrected on {d}: read it by eye and give --cinemas or --films with --printed {d}"
    new = [x for x in T if x[0] > KNOWN]; print("news since", KNOWN + ":", new or "none")


def news(net, typed_date=None):
    """One request for the list of the year (two in January). A list saved less than an hour ago is used again."""
    today = dt.date.today(); items = []
    for y in range(2026, today.year + 1):
        p = H / f"data/live/news_{y}.json"
        if p.exists() and time.time() - p.stat().st_mtime < 3600: b = p.read_bytes()
        else:
            s, b = L.fetch(net, f"https://www.toho.co.jp/ir/news/json/{y}.json", p)
            if s == 404 and y == 2027: print("no news list for 2027 yet"); continue
            if s != 200: sys.exit(f"Toho's news list could not be read ({s}); nothing saved")
        try: items += json.loads(b.decode("utf-8"))
        except ValueError: sys.exit("Toho's news list could not be read as a list; nothing saved")
    why = judge(items, typed_date)
    if why: sys.exit(why + ". Nothing saved")


def arguments(doc):
    ap = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?")
    ap.add_argument("--check", action="store_true"); ap.add_argument("--dry", action="store_true")
    ap.add_argument("--cinemas", nargs=3, metavar=("MONTH", "MILLION_YEN", "GROWTH_PCT")); ap.add_argument("--films", nargs=3, metavar=("MONTH", "MILLION_YEN", "GROWTH_PCT")); ap.add_argument("--printed")
    a = ap.parse_args()
    if not a.check and a.quarter != PERIOD: ap.error(f"give {PERIOD}")
    if bool(a.cinemas or a.films) != bool(a.printed): ap.error("a number read by eye and --printed YYYY-MM-DD go together")
    return a


def typed(T, v, printed):
    """Puts a corrected notice, read by eye, into the takings table T."""
    if not v: return
    m, x, g, d = v[0], num(v[1]), num(v[2]), dt.date.fromisoformat(printed)
    if m not in MONTHS or not dt.date(2026, 12, 9) <= d <= min(dt.date.today(), CUT): sys.exit("the month or the print date does not fit; nothing saved")
    old = sorted(T[m])[-1]
    if not .5 < x / old[1] < 2 or not .5 < g / old[2] < 2: sys.exit("the number typed in is far from the one in print; nothing saved")
    T[m] = [(d, x, g)]


def gate(here, reported, folders):
    L.guard(here, PERIOD, END, CUT.isoformat(), reported)
    n = sum(map(changed, folders))
    if n: sys.exit(f"{n} input files changed since the test; nothing saved")


def finish(here, a, r, base):
    row = dict(period=PERIOD, months="September to November 2026", unit="million yen", last_notice=a.printed or LAST_NOTICE, **r)
    if a.dry:
        for k, v in row.items(): print(f"{k:24} {v:.3f}" if isinstance(v, float) else f"{k:24} {v}")
        print("DRY RUN, nothing saved"); return
    L.save(here, row, base, .5, 1.8)
