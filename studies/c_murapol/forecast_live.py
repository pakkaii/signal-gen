"""Live forecast of Murapol's revenue (Poland), October to December 2026, millions of zloty. Formula and rules: frozen_choices.json, frozen_amendment.json, score.py. Set up 2 January 2027.

  python forecast_live.py --check                rebuilds the scored test, runs every past quarter through the code used here and reads the saved notices again; must say "0 differ"
  python forecast_live.py 2026Q4                 looks for the company's early notice; if it is out and can be read without doubt, saves the forecasts, once
     --dry                                       the same without saving
     --flats N --printed YYYY-MM-DD --source "TEXT"     the count typed in after reading the notice by eye: flats handed over to PRIVATE buyers (klienci detaliczni) in the quarter, the day it was
                                                 printed, and where it was read
     --total Y                                   with --flats: the year's total of private flats from the same notice, it has to fit; or alone in place of --flats: the quarter is then Y less January to September

MAIN = flats handed over to private buyers x revenue per such flat of the last four reported quarters: the formula that was tested. BENCHMARK = the hardest
simple forecast of the score as % of the average quarter: the average of two others, "half the company's plan or target, half the average of the last four quarters" and "the average of the first 18 simple
forecasts". SECOND_RIVAL = the hardest as % of the quarter itself: the average of "year ago" and "half year ago, half the average of the last eight". SHORT_FORM = last year's revenue x growth in flats, the
shorter form of our own formula, which did a little better in the score; it is watched, it does not decide anything.
PLAN = the company's own plan for the quarter, about 1,500 flats (said on 15 September 2026), at the same revenue per flat. AVG4 = average revenue of the last four reported quarters.
Of these, only MAIN and SHORT_FORM use the new count.

WHERE THE NOTICE IS LOOKED FOR: biznesradar.pl (the company's notices and articles), then strefainwestorow.pl (the press agency's copy). Nothing is ever asked of gpw.pl or the company's site. A place that
refuses is never asked again (data/live/refused_*.txt). A count is taken by itself only if the page also prints the year's total and it fits (within 2 flats), or if both places say the same. Flats handed
to rental funds (PRS) are never counted. The count goes to data/live/ only, never into live_forecasts.csv."""
import argparse, csv, datetime as dt, hashlib, json, pathlib, re, statistics as st, sys, time
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, score as z, showlist
from text import plain
PERIOD = "2026Q4"; Q = z.qi(PERIOD); LIVE = H / "data/live"; TODAY = dt.date.today(); SINCE, LAST_DAY = "2027-01-01", "2027-03-28"          # results 5 April 2027 (Quartr), last year 14 April
BR, SI = "www.biznesradar.pl", "strefainwestorow.pl"
HARD, HARD2, AVG4 = ("half plan or target, half average of last 4", "average of the first 18"), ("year ago", "half year ago, half average of last 8"), "average of last 4"; SHORT = "year ago x growth in flats"; PLAN = "plan for the quarter, else target (even split), else average of last 4"
ROMAN = ["I", "II", "III", "IV"]; IN = ["pierwszym", "drugim", "trzecim", "czwartym"]
OUT = re.compile(r"raport[ -]okresowy|raport[ -]roczny|szacun|szacuj|wst[eę]pn\w*[ -](?:dane|wynik)|vs-konsensus|zysk\w*[ -]netto|przychod|wynikow?-murapolu", re.I)          # titles that mean results or estimates are out


def flat(t):
    t = re.sub(r"\s+", " ", t.replace("\u202f", " ").replace("\u00a0", " "))
    return re.sub(r"(?<![\d.,])(\d{1,2})[ .](?=\d{3}(?!\d))", r"\1", t)


def read(t, q):
    """(private flats of the quarter or None, private flats since January or None): each distinct pair the page gives. Sentences on rental funds do not match, as they never name private buyers"""
    t = flat(t); y, k = divmod(q, 4); Y = rf"{y}(?: ?r\.?| roku)?"; F = r"(\d+) (?:lokal\w*|mieszka\w*)"; C = r"(?:klient\w* detaliczn\w*)"
    since = [rf"w (?:I|{IN[0]}) kwartale {Y}|w 1Q ?{Y}", rf"w (?:I|pierwszym) półroczu {Y}|w 1H ?{Y}", rf"w ciągu trzech kwartałów {Y}|w okresie styczeń-wrzesień {Y}|w 1-3Q ?{Y}", rf"w (?:ciągu )?{Y}"][k]
    own = rf"w (?:{ROMAN[k]}|{IN[k]}) kwartale"
    tot = {int(x) for p in (rf"(?<!\d){F}(?: w \d+ miastach)? przekazan\w* {C} \b(?:{since})", rf"{C} przekaza\w* \b(?:{since}) (?:klucze do )?{F}", rf"\b(?:{since}) {C} przekazano klucze do {F}", rf"\b(?:{since}) doszło do przekazania {F} na rzecz {C}") for x in re.findall(p, t, re.I)}
    qu = {int(x) for p in (rf"na rzecz {C}, w tym {F} {own} {y}", rf"{C} przekaza\w* {own} {y}(?: r\.)? (?:klucze do )?{F}") for x in re.findall(p, t, re.I)}
    if tot: qu |= {int(x) for x in re.findall(rf"W samym {IN[k]} kwartale przekazan\w* zosta\w* {F}", t)}
    if k == 0: qu |= tot; tot = qu
    return sorted({(n, s) for n in qu or {None} for s in tot or {None}} - {(None, None)}, key=str)


def done(q, on):
    """private flats of the earlier quarters of the year, newest count in print"""
    v = [max((x for x in z.counts.get(k, []) if x[0] <= on), default=None, key=lambda x: x[0]) for k in range(q - q % 4, q)]
    return None if None in v else int(sum(x[1] for x in v))


def body(p):
    t = plain(p); i = t.find("Udostępnij"); t = t[i:] if i >= 0 else t
    for end in ("Najważniejsze wiadomości", "Zobacz także", "Przeczytaj także"): t = t.split(end)[0]
    return t


def row(q, on, n):
    f = z.forecasts(q, on, n)
    if not f or f["ours"] is None: return None, f
    s = f["simple"]; return dict(MAIN=f["ours"], BENCHMARK=z.half(*(s[k] for k in HARD)), SECOND_RIVAL=z.half(*(s[k] for k in HARD2)), SHORT_FORM=f["short"][SHORT], PLAN=s[PLAN], AVG4=s[AVG4]), f


def check():
    bad = 0
    for l in open(H / "local_files.sha256"):
        h, f = l.split(); p = H / f; ok = p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == h; bad += not ok; ok or print("CHANGED OR MISSING SINCE THE TEST:", f)
    ALL = z.cases(); old = {r["quarter"]: r for r in z.rows("forecasts.csv")}; got = dict(changed_files=bad, past_quarters=len(ALL))
    got["back_run_differs"] = sum(abs(a - sum(float(old[z.qs(r["q"])][k]) for k in b) / len(b)) > .0051 for r in ALL for x in [row(r["q"], r["on"], r["n"])[0]] for a, b in ((x["MAIN"], ("ours",)), (x["BENCHMARK"], HARD), (x["SECOND_RIVAL"], HARD2), (x["PLAN"], (PLAN,)), (x["AVG4"], (AVG4,)))) + (set(old) != {z.qs(r["q"]) for r in ALL})
    C = [r for r in ALL if z.out23(r["q"])]; a = [r["a"] for r in C]; m = st.mean(a); X = [row(r["q"], r["on"], r["n"])[0] for r in C]; miss = lambda k: [abs(x[k] - b) for x, b in zip(X, a)]
    o, v, v2, sf = (miss(k) for k in ("MAIN", "BENCHMARK", "SECOND_RIVAL", "SHORT_FORM")); pc = lambda e: 100 * st.mean(i / b for i, b in zip(e, a))
    got |= dict(counted=len(C), our_miss=100 * st.mean(o) / m, our_miss_of_the_quarter=pc(o), benchmark_miss=100 * st.mean(v) / m, won=sum(i < j for i, j in zip(o, v)), second_rival_miss_of_the_quarter=pc(v2), won_second=sum(i < j for i, j in zip(o, v2)), short_form_miss=100 * st.mean(sf) / m)
    x = row(Q, dt.date(2027, 1, 15), 1.0)[0]; got |= dict(per_flat=x["MAIN"], benchmark_next=x["BENCHMARK"], second_rival_next=x["SECOND_RIVAL"], plan_next=x["PLAN"])
    print(f"ours / benchmark in the counted quarters: {min(x['MAIN'] / x['BENCHMARK'] for x in X):.2f} to {max(x['MAIN'] / x['BENCHMARK'] for x in X):.2f}")
    P = [("2024Q2", "art/a_127827"), ("2024Q3", "art/a_130272"), ("2024Q4", "art/a_132360"), ("2025Q3", "art/a_140358"), ("2025Q4", "art/a_142767"), ("2026Q1", "art/a_145702"), ("2026Q2", "art/a_149382"), ("2026Q3", "fin/mur_a162541")]
    P += [(q, "si/" + next((H / "data/si").glob(d + "*")).stem) for q, d in (("2024Q4", "20250113_d"), ("2025Q1", "20250409_"), ("2025Q2", "20250709_"), ("2025Q3", "20251009_3"), ("2025Q3", "20251009_9"), ("2025Q4", "20260114_"), ("2026Q2", "20260716_"), ("2026Q3", "20261019_"))]
    K = {r["quarter"]: r for r in z.rows("counts.csv") if r["kind"] == "notice"}; both = total = wrong = other = 0
    for q, f in P:
        k = z.qi(q); t = body(H / f"data/{f}.html"); r = read(t, k); n = int(float(K[q]["flats"])); b = done(k, z.D(K[q]["printed"]))
        good = len(r) == 1 and r[0][0] in (None, n) and (r[0][1] is None or abs(r[0][1] - b - n) <= 2)
        both += good and None not in r[0]; total += good and r[0][0] is None; wrong += not good; good or print("   NOT READ RIGHT:", q, f, r)
        other += sum(bool(read(t, j)) for j in (k - 4, k + 1, Q) if j // 4 != k // 4 or j % 4 == 3)
    print(f"notices and copies {len(P)}: quarter and year so far {both}, year so far only (left for the eye) {total}, wrong {wrong}; taken for another period {other}")
    got |= dict(notices_wrong=wrong, notices_with_both=both, wrong_period=other)
    want = json.load(open(H / "live_expected.json", encoding="utf-8")); L.compare({k: round(got[k], 3 if k == "per_flat" else 0 if k.endswith("next") else 1) for k in want}, want, .0006)


def get(url, dest):
    """One request through the shared lock, 10 s apart. Titles never reach the log. None: this place refuses or failed."""
    host = url.split("/")[2]; stop = LIVE / f"refused_{host}.txt"
    if stop.exists(): print(f"{host} refused earlier: not asked"); return None
    if dest.exists() and ("list" not in dest.name or time.time() - dest.stat().st_mtime < 3 * 3600): return dest.read_text(encoding="utf-8", errors="replace")
    dest.parent.mkdir(parents=True, exist_ok=True); s, _, b = net.fetch(url, dest, refresh=True)          # net.py takes the title out of the address before it is logged
    if s in (401, 403, 418, 429): stop.write_text(f"{TODAY} {s}\n"); print(f"{host} REFUSED ({s}): never asked again. Tell the owner"); return None
    if s != 200: print(f"{host} answered {s}: not asked again tonight"); return None
    return b.decode("utf-8", "replace")


def too_late(titles):
    if any(OUT.search(t) for t in titles): sys.exit("a page listed since 1 January looks like results or estimates of results: look at the list in data/live/ by eye. Nothing saved")


NOT = re.compile(r"obligacj|dywidend|akcjonariusz|akcji|BR Premium|do-oferty|do oferty|-abb-|ABB|(?<!pods)umow[aeęy]|kredyt", re.I)


def biznesradar():
    D = LIVE / "lists"; out, asked = [], 0
    if get(f"https://{BR}/wiadomosci/MUR,1", D / f"MUR_list_{TODAY}.html") is None: return None
    new = [(d, i, t) for d, i, t, lead in showlist.items(D) if d >= SINCE and re.search("murapol", t + lead[:200], re.I) and not NOT.search(t)]; too_late(t for _, _, t in new if re.search("murapol", t, re.I))
    for d, i, t in [x for x in new if re.search(r"sprzeda|przekaz|lokal|mieszka|Iskra|Murapol:|podsumow", x[2], re.I)]:
        p = LIVE / f"br_{i}.html"; asked += not p.exists()          # pages read on an earlier evening cost no request
        if asked > 3: break
        if get(f"https://{BR}/a/{i}", p) is None: return None
        out.append((p, z.D(d[:10]), f"{BR}, article {i}"))
    return out


def strefa():
    t = get(f"https://{SI}/notowania/spolki/PLMURPL00190", LIVE / f"lists/si_list_{TODAY}.html"); out, asked = [], 0
    if t is None: return None
    new = [u for u in dict.fromkeys(re.findall(r'href="(/wiadomosci/20\d{6}/[^"]*)"', t)) if u.split("/")[2] >= SINCE.replace("-", "") and "murapol" in u and not NOT.search(u)]; too_late(new)
    for u in sorted(x for x in new if re.search(r"sprzeda|przekaz|lokal|podsumow|po-2026", x)):
        d = u.split("/")[2]; p = LIVE / f"si_{d}_{hashlib.sha256(u.encode()).hexdigest()[:8]}.html"; asked += not p.exists()
        if asked > 3: break
        if get(f"https://{SI}{u}", p) is None: return None
        out.append((p, dt.date(int(d[:4]), int(d[4:6]), int(d[6:])), f"{SI}, {d}"))
    return out


def find(before):
    """(private flats of the quarter, day, place) or a stop in plain words"""
    hits, pages, closed = [], 0, 0
    for name, look in ((BR, biznesradar), (SI, strefa)):
        got = look(); closed += got is None
        for p, on, src in got or []:
            pages += 1; x = read(body(p), Q); print(f"{src}, {on}: (flats of the quarter, of the year)", x or f"- none; read {p.relative_to(H).as_posix()} by eye")
            for n, y in x:
                if n is None: continue
                if y is not None and abs(y - before - n) > 2: sys.exit(f"the year's total {y} does not fit {before} + {n}: read the page by eye. Nothing saved")
                hits.append((n, on, src, y is not None, name))
        if len({h[0] for h in hits}) > 1: sys.exit("the pages disagree: read them by eye, then type the count in. Nothing saved")
        if any(h[3] for h in hits): break                        # fits the year's total: no need to ask the second place
    if hits and (any(h[3] for h in hits) or len({h[4] for h in hits}) == 2): return hits[0][0], min(h[1] for h in hits), " and ".join(dict.fromkeys(h[2] for h in hits))
    if hits: sys.exit("one place only, and no year's total beside it: read the page in data/live/ by eye, then type the count in with --flats, --printed and --source. Nothing saved")
    if pages: sys.exit("pages were found, but none gives the quarter in words the script knows. Read them in data/live/. If the quarter or the year's total for private buyers stands there, type it in with --flats or --total. If not, try tomorrow. Nothing saved")
    if closed == 2: sys.exit("neither place could be read: the owner has to look the notice up and give the numbers. Nothing saved")
    sys.exit("the notice for October to December is not out yet" + (" in the one place that could be read" if closed else "") + "; nothing saved")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?"); ap.add_argument("--check", action="store_true"); ap.add_argument("--dry", action="store_true")
    for x in ("--flats", "--total"): ap.add_argument(x, type=int)
    ap.add_argument("--printed", type=z.D); ap.add_argument("--source"); a = ap.parse_args()
    if a.check: return check()
    if a.quarter != PERIOD: ap.error("give 2026Q4 or --check")
    L.guard(H, PERIOD, "2026-12-31", LAST_DAY, z.rev.get(Q)); before = done(Q, dt.date(2026, 12, 31)); print(f"flats handed over to private buyers from January to September 2026, newest count: {before}")
    for l in open(H / "local_files.sha256"):                      # the base must be the tested one
        h, f = l.split()
        if f.endswith(".csv") and hashlib.sha256((H / f).read_bytes()).hexdigest() != h: sys.exit(f"{f} has changed since the test; nothing saved")
    if any(x is not None for x in (a.flats, a.total, a.printed, a.source)):
        if (a.flats is None and a.total is None) or not a.printed or not (a.source or "").strip(): ap.error("give --flats or --total (or both), --printed and --source together")
        if None not in (a.flats, a.total) and abs(a.total - before - a.flats) > 2: sys.exit(f"the year's total {a.total} does not fit {before} + {a.flats}; nothing saved")
        n, on, how = a.flats if a.flats is not None else a.total - before, a.printed, "typed in: " + a.source.strip()
    else: n, on, how = find(before)
    if n <= 0: sys.exit(f"{n} flats: that cannot be right; nothing saved")
    if not z.D(SINCE) <= on <= TODAY: sys.exit(f"the notice is dated {on}: not one for this quarter; nothing saved")
    f, all_ = row(Q, on, float(n))
    if all_["L"] != Q - 1: sys.exit("the third quarter is not the newest one reported; nothing saved")
    print(f"flats handed over to private buyers {n}; read: {how}\n"); lo, hi = .2, 3          # outside this a number was probably mistyped or misread
    if a.dry:
        for k, v in f.items(): print(f"{k:24} {v:.3f}")
        print("DRY RUN, nothing saved" + ("" if lo < f["MAIN"] / f["AVG4"] < hi else ": far from the average of the last four quarters, would be refused")); return
    L.save(H, dict(period=PERIOD, printed=on.isoformat(), read=how, **f), f["AVG4"], lo, hi)
    LIVE.mkdir(parents=True, exist_ok=True); json.dump(dict(flats=n, printed=on.isoformat(), read=how), open(LIVE / "saved_2026Q4.json", "w", encoding="utf-8"), indent=1)


if __name__ == "__main__": main()
