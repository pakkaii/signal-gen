"""Live forecast of Archicom's revenue (Poland), October to December 2026, millions of zloty. Formula and rules: frozen_choices.json, score.py, review.md. Set up 2 January 2027.

  python forecast_live.py --check                rebuilds the scored test, runs every past quarter through the code used here and reads the saved notices again; must say "0 differ"
  python forecast_live.py 2026Q4                 looks for the company's early notice; if it is out and can be read without doubt, saves the forecasts, once
     --dry                                       the same without saving
     --total N --echo M --printed YYYY-MM-DD --source "TEXT"     the count typed in after reading the notice by eye: all flats handed over in the quarter, those handed over directly by
                                                 the Echo group (0 only if the notice says so or names none), the day it was printed, and where it was read
     --year Y                                    with --total: the year's total from the same notice, if it prints one; it has to fit

MAIN = own flats handed over (without Echo's) x revenue per own flat of the last four reported quarters: the formula that was tested. ECHO_IN = the same with Echo's flats left in, above and below.
BENCHMARK = half what is left of the company's yearly target, half the average of the last eight quarters: the hardest simple forecast of the review. FIRST_RIVAL = half the company's plan for the
quarter (or its target), half the average of the last four: the hardest of the first score. PLAN = the company's plan for the
quarter alone, 1,100 to 1,300 flats with Echo's (printed 26 May 2026), cut to own flats. None of the three uses the new count.

WHERE THE NOTICE IS LOOKED FOR: biznesradar.pl (carries the company's notices word for word since September 2026), then strefainwestorow.pl (the press agency's copy, with Echo's part). Nothing is
ever asked of gpw.pl or archicom.pl. A place that refuses is never asked again (data/live/refused_*.txt). A count is taken by itself only if total and Echo's part stand in one sentence about this
quarter and either the year's total in that page fits exactly, or both places say the same. Counts, last quarter's and last year's revenue go to data/live/ only, never into live_forecasts.csv."""
import argparse, csv, datetime as dt, hashlib, json, pathlib, re, statistics as st, sys, time
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, score as z, showlist
from text import plain
PERIOD = "2026Q4"; Q = z.qi(PERIOD); LIVE = H / "data/live"; TODAY = dt.date.today(); SINCE, LAST_DAY = "2027-01-01", "2027-03-16"          # results 24 March 2027 (Quartr)
BR, SI = "www.biznesradar.pl", "strefainwestorow.pl"; ROMAN = ["I", "II", "III", "IV"]; WORD = ["pierwszym", "drugim", "trzecim", "czwartym"]
OUT = re.compile(r"raport-okresowy|raport-roczny|szacun|szacuj|wstepn\w*-(?:dane|wynik)|vs-konsensus|zysk-netto|zysku-netto")          # titles that mean results or estimates are out


def flat(t):
    t = re.sub(r"\s+", " ", t.replace("_", " ").replace("\u202f", " ").replace("(", " ").replace(")", " "))
    return re.sub(r"(?<![\d.,])(\d{1,2})[ .](?=\d{3}(?![\d]))", r"\1", t)


def read(t, q):
    """(all flats, Echo's, the year's total or None) for each sentence of the page that gives the quarter's flats handed over together with Echo's part"""
    t = flat(t); y, k = divmod(q, 4); when = rf"w (?:{ROMAN[k]} kw\w*\.?|{WORD[k]} kwartale) {y}(?: r\.| roku)?"; echo = r",? ?z czego (\d+) (?:\w+ )?to bezpośrednio przekazania grupy echo"
    a = re.findall(rf"(?<!\d)(\d+) (?:lokal\w*|mieszka\w*) przekazan\w* {when}{echo}", t, re.I) + re.findall(rf"{when},? (?:przekazano|liczba lokali przekazan\w* klientom wyniosła) (\d+)(?: lokal\w*| mieszka\w*)?{echo}", t, re.I)
    c = re.findall(rf"(?<!\d)(\d+) lokal\w* przekazan\w* (?:klientom )?narastająco od początku {y}\b", t, re.I)
    return sorted({(int(n), int(e), int(c[0]) if c else None) for n, e in a})


def done(q, on):
    """all flats of the earlier quarters of the year, newest count in print"""
    v = [max((x for x in z.counts.get(k, []) if x[0] <= on), default=None) for k in range(q - q % 4, q)]
    return None if None in v else int(sum(x[3] for x in v))


def body(p):
    t = plain(p); i = t.find("Treść raportu")
    if i >= 0: return t[i:]
    i = t.find("Udostępnij")                                     # biznesradar: the article stands between these two
    if i >= 0: return t[i:].split("Najważniejsze wiadomości")[0]
    return t


def row(q, on, n, tot):
    f = z.forecasts(q, on, n, tot)
    if not f or f["ours"] is None: return None
    s, E = f["simple"], f["target"].get("even split"); a8 = s["average of last 8"]
    return dict(MAIN=f["ours"], ECHO_IN=f["short"]["same formula with Echo's flats left in"], BENCHMARK=z.half(E, a8) if E else a8, FIRST_RIVAL=s["half plan or target, half average of last 4"], PLAN=s["plan for the quarter, else average of last 4"]), f


def corrected_target():
    """the review's one correction: the company's own target for 2025, printed 30 May 2025"""
    y, sc, sh, tot, d = json.load(open(H / "data/review_inputs.json", encoding="utf-8"))["target_fix"]
    z.targ[y] = [x for x in z.targ[y] if x[0] != z.D(d)] + [(z.D(d), sc, sh * tot)]


def check():
    bad = 0
    for l in open(H / "local_files.sha256"):
        h, f = l.split(); p = H / f; ok = p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == h; bad += not ok; ok or print("CHANGED OR MISSING SINCE THE TEST:", f)
    got = dict(changed_files=bad); ALL = z.cases(); old = {r["quarter"]: r for r in z.rows("forecasts.csv")}
    dif = sum(abs(a - float(b)) > .0051 for r in ALL for x in [row(r["q"], r["on"], r["n"], r["tot"])[0]] for a, b in ((x["MAIN"], old[z.qs(r["q"])]["ours"]), (x["FIRST_RIVAL"], old[z.qs(r["q"])]["half plan or target, half average of last 4"])))
    got |= dict(past_quarters=len(ALL), back_run_differs=dif + (set(old) != {z.qs(r["q"]) for r in ALL}))
    def tell(C, name, key):
        a = [r["a"] for r in C]; m = st.mean(a); x = [row(r["q"], r["on"], r["n"], r["tot"])[0] for r in C]; o, v = [abs(k["MAIN"] - b) for k, b in zip(x, a)], [abs(k[key] - b) for k, b in zip(x, a)]; w = [i < j for i, j in zip(o, v)]
        return {name + "_miss": 100 * st.mean(v) / m, name + "_won": sum(w), name + "_won_last8": sum(w[-8:])}, 100 * st.mean(o) / m, 100 * st.mean(i / b for i, b in zip(o, a)), min(k["MAIN"] / k["BENCHMARK"] for k in x), max(k["MAIN"] / k["BENCHMARK"] for k in x)
    C = [r for r in ALL if z.out23(r["q"])]; g, m, p, _, _ = tell(C, "first_rival", "FIRST_RIVAL"); got |= dict(counted=len(C), our_miss=m, our_miss_of_the_quarter=p) | g
    corrected_target(); g, *_, lo, hi = tell(C, "benchmark", "BENCHMARK"); got |= g; x = row(Q, dt.date(2027, 1, 15), 1.0, 1.0)[0]; got |= dict(per_own_flat=x["MAIN"], benchmark_next=x["BENCHMARK"], first_rival_next=x["FIRST_RIVAL"])
    print(f"ours / benchmark in the counted quarters: {lo:.2f} to {hi:.2f}")
    right = wrong = fits = seen = 0; page = lambda q, p: (q, body(p), p.name)
    N = [r for r in z.rows("counts.csv") if r["kind"] == "notice" and r["quarter"] >= "2023Q3"]; K = {z.qi(r["quarter"]): r for r in N}          # Echo's part is printed since the third quarter of 2023
    P = [page(z.qi(r["quarter"]), next((H / "data/gpw").glob(f"n_*_{r['source'].split()[1]}.html"))) for r in N]
    P += [page(z.qi("2026Q3"), H / "data/br/br_160756.html")] + [page(z.qi(q), LIVE / f"proof/si_{d}.html") for q, d in (("2026Q3", "20261009"), ("2026Q2", "20260709"), ("2025Q4", "20260109"), ("2025Q4", "20260109_opis"))]
    for q, t, nm in P:
        r, x = K[q], read(t, q); seen += 1; ok = len(x) == 1 and x[0][:2] == (int(r["total"]), int(r["echo"])); right += ok; wrong += bool(x) and not ok; ok or print("   not read:" if not x else "   READ WRONG:", z.qs(q), nm)
        if ok and q % 4 and x[0][2] is not None: fits += x[0][2] == x[0][0] + (done(q, z.D(r["printed"])) or 0)
    other = sum(bool(read(t, k)) for q, t, _ in P for k in (q - 4, q - 1, q + 1, Q))
    press = sum(bool(read(body(H / f"data/br/br_{i}.html"), z.qi(q))) for i, q in ((149266, "2026Q2"), (142680, "2025Q4")))          # articles without Echo's part: must be left for the eye
    print(f"notices and copies: {seen}, read by itself and right {right}, wrong {wrong}; the year's total is printed and fits in {fits}; taken for another quarter {other}; articles without Echo's part taken by mistake {press}")
    got |= dict(notices_right=right, notices_wrong=wrong, wrong_quarter=other, no_split_taken=press)
    want = dict(changed_files=0, past_quarters=37, back_run_differs=0, counted=21, our_miss=12.9, our_miss_of_the_quarter=17.2, first_rival_miss=43.7, first_rival_won=17, first_rival_won_last8=6, benchmark_miss=38.1, benchmark_won=16, benchmark_won_last8=7,
                per_own_flat=.667, benchmark_next=413, first_rival_next=508, notices_right=18, notices_wrong=0, wrong_quarter=0, no_split_taken=0)
    L.compare({k: round(got[k], 3 if k == "per_own_flat" else 0 if k.endswith("next") else 1) for k in want}, want, .0006)


def get(url, dest):
    """One request through the shared lock, 10 s apart. Titles never reach the log. None: this place refuses or failed."""
    host = url.split("/")[2]; stop = LIVE / f"refused_{host}.txt"
    if stop.exists(): print(f"{host} refused earlier: not asked"); return None
    if dest.exists() and ("list" not in dest.name or time.time() - dest.stat().st_mtime < 3 * 3600): return dest.read_text(encoding="utf-8", errors="replace")
    dest.parent.mkdir(parents=True, exist_ok=True); log = net.LOG; net.LOG = LIVE / "log_line.csv"; net.LOG.unlink(missing_ok=True)
    try: s, _, b = net.fetch(url, dest, refresh=True)
    finally:
        line = list(csv.reader(open(net.LOG, encoding="utf-8")))[-1] if net.LOG.exists() else None; net.LOG.unlink(missing_ok=True); net.LOG = log
        if line:
            line[3] = re.sub(r"(/wiadomosci/\d{8}/).*", r"\1(title removed)", line[3])
            with open(log, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerow(line)
    if s in (401, 403, 418, 429): stop.write_text(f"{TODAY} {s}\n"); print(f"{host} REFUSED ({s}): never asked again. Tell the owner"); return None
    if s != 200: print(f"{host} answered {s}: not asked again tonight"); return None
    return b.decode("utf-8", "replace")


def too_late(titles):
    if any(OUT.search(t) for t in titles): sys.exit("a page listed since 1 January looks like results or estimates of results: look at the list in data/live/ by eye. Nothing saved")


WANTED = re.compile(r"przekaz|sprzeda[lz]")          # the notice's title names flats sold


def biznesradar():
    showlist.D = LIVE / "lists"; out = []
    if get(f"https://{BR}/wiadomosci/ARH,1", LIVE / f"lists/ARH_list_{TODAY}.html") is None: return None
    new = [(d, u) for d, u, _, _ in showlist.items("ARH") if SINCE <= d and re.search("archicom", u)]; too_late(u for _, u in new)
    for d, u in [x for x in new if WANTED.search(x[1]) and not re.search(r"obligacj|udzialow|rozpocz", x[1])][:3]:
        i = re.search(r"/a/(\d+)", u)[1]; p = LIVE / f"br_{i}.html"
        if get(f"https://{BR}/a/{i}", p) is None: return None
        out.append((p, z.D(d[:10]), f"{BR}, article {i}"))
    return out


def strefa():
    t = get(f"https://{SI}/notowania/spolki/PLARHCM00016", LIVE / f"lists/si_list_{TODAY}.html"); out = []
    if t is None: return None
    new = [u for u in dict.fromkeys(re.findall(r'href="(/wiadomosci/20\d{6}/[^"]*)"', t)) if u.split("/")[2] >= SINCE.replace("-", "") and "archicom" in u]; too_late(new)
    for u in sorted(x for x in new if re.search(r"archicom-(?:sprzedal|przekazal)", x))[:3]:
        d = u.split("/")[2]; p = LIVE / f"si_{d}_{hashlib.sha256(u.encode()).hexdigest()[:8]}.html"
        if get(f"https://{SI}{u}", p) is None: return None
        out.append((p, dt.date(int(d[:4]), int(d[4:6]), int(d[6:])), f"{SI}, {d}"))
    return out


def find(before):
    """(all flats, Echo's, day, place) or a stop in plain words"""
    hits, pages, closed = [], 0, 0
    for name, look in ((BR, biznesradar), (SI, strefa)):
        got = look(); closed += got is None; here = set()
        for p, on, src in got or []:
            pages += 1; x = read(body(p), Q); print(f"{src}, {on}: {len(x)} sentence(s) with this quarter's flats and Echo's part", x or f"- read {p.relative_to(H).as_posix()} by eye")
            for n, e, y in x:
                if y is not None and abs(y - before - n) > 20: sys.exit(f"the year's total {y} does not fit {before} + {n}: read the page by eye. Nothing saved")
                here.add((n, e)); hits.append((n, e, on, src, y == before + n, name))
        if len({h[:2] for h in hits}) > 1: sys.exit("the pages disagree: read them by eye, then type the count in. Nothing saved")
        if any(h[4] for h in hits): break                        # fits the year's total exactly: no need to ask the second place
    if hits and (any(h[4] for h in hits) or len({h[5] for h in hits}) == 2): return (*hits[0][:2], min(h[2] for h in hits), " and ".join(dict.fromkeys(h[3] for h in hits)))
    if hits: sys.exit("one place only, and no year's total that fits: read the page in data/live/ by eye, then type the count in with --total, --echo, --printed and --source. Nothing saved")
    if pages: sys.exit("pages were found, but none gives the quarter's flats together with Echo's part. Read them in data/live/. If none has both numbers, try tomorrow. Nothing saved")
    if closed == 2: sys.exit("neither place could be read: the owner has to look the notice up and give the numbers. Nothing saved")
    sys.exit("the notice for October to December is not out yet" + (" in the one place that could be read" if closed else "") + "; nothing saved")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?"); ap.add_argument("--check", action="store_true"); ap.add_argument("--dry", action="store_true")
    for x in ("--total", "--echo", "--year"): ap.add_argument(x, type=int)
    ap.add_argument("--printed", type=z.D); ap.add_argument("--source"); a = ap.parse_args()
    if a.check: return check()
    if a.quarter != PERIOD: ap.error("give 2026Q4 or --check")
    L.guard(H, PERIOD, "2026-12-31", LAST_DAY, z.rev.get(Q)); before = done(Q, dt.date(2026, 12, 31)); print(f"all flats handed over from January to September 2026, newest count: {before}")
    for l in open(H / "local_files.sha256"):                      # the base must be the tested one
        h, f = l.split()
        if f.endswith(".csv") and hashlib.sha256((H / f).read_bytes()).hexdigest() != h: sys.exit(f"{f} has changed since the test; nothing saved")
    if any(x is not None for x in (a.total, a.echo, a.year, a.printed, a.source)):
        if None in (a.total, a.echo, a.printed) or not (a.source or "").strip(): ap.error("give --total, --echo, --printed and --source together")
        if a.year is not None and abs(a.year - before - a.total) > 20: sys.exit(f"the year's total {a.year} does not fit {before} + {a.total}; nothing saved")
        tot, echo, on, how = a.total, a.echo, a.printed, "typed in: " + a.source.strip()
    else: tot, echo, on, how = find(before)
    if not 0 <= echo <= tot or tot - echo <= 0: sys.exit(f"{tot} flats, {echo} of them Echo's: that cannot be right; nothing saved")
    if not z.D(SINCE) <= on <= TODAY: sys.exit(f"the notice is dated {on}: not one for this quarter; nothing saved")
    corrected_target(); f, all_ = row(Q, on, float(tot - echo), float(tot))
    if all_["L"] != Q - 1: sys.exit("the third quarter is not the newest one reported; nothing saved")
    print(f"flats handed over {tot}, of them Echo's {echo}, own {tot - echo}; read: {how}\n")
    lo, hi = .1, 4                                                # outside this a number was probably mistyped. In the test ours was 0.01 (5 own flats, early 2025) to 2.6 times the benchmark
    if a.dry:
        for k, v in f.items(): print(f"{k:24} {v:.3f}")
        print("DRY RUN, nothing saved" + ("" if lo < f["MAIN"] / f["BENCHMARK"] < hi else ": far from the benchmark, would be refused")); return
    L.save(H, dict(period=PERIOD, printed=on.isoformat(), read=how, **f), f["BENCHMARK"], lo, hi)
    LIVE.mkdir(parents=True, exist_ok=True); s = all_["simple"]
    json.dump(dict(total=tot, echo=echo, printed=on.isoformat(), read=how, last_quarter=s["last quarter"], year_ago=s["year ago"], average_of_last_4=s["average of last 4"]), open(LIVE / "saved_2026Q4.json", "w", encoding="utf-8"), indent=1)


if __name__ == "__main__": main()
