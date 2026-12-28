"""Live forecast of the output TransAlta's Alberta river dams sold at market prices, October to December 2026, GWh. Rule: frozen_live_rule.json (28 December 2026).

  python forecast_live.py --check      rebuilds the scored test and runs the rule for 17 dams on past quarters from the raw files; must say "0 differ". No request
  python forecast_live.py 2026Q4 --dry      from 8 January 2027: gets AESO's files and runs every check, saves nothing. --show also puts the figures on the screen
  python forecast_live.py 2026Q4 --plants "TEXT"      from 12 to 20 January 2027: the same, then saves once
     --plants "TEXT"      what the search for sold or new dams found (date, place, result). Every point the script stops at has to be named in it
  python forecast_live.py --score GWH --reported-on DATE --source "TEXT"      after the results: opens the sealed row and writes only who was closer
  python forecast_live.py --open --ruling "TEXT"      makes the numbers public. Only if the owner has ruled so or AESO has agreed; TEXT says who and when

NOT THE TESTED FORMULA: MAIN = plain sum of seven AESO codes (17 dams). It was found after the score, the test's word was "skip", and its record starts at zero.
OLD_FORMULA = the formula that was tested (three codes, 13 dams, x printed / counted over the last four quarters).
BENCHMARK = half RIVAL_CHANGE (a year ago + change in all of Alberta's hydropower), half RIVAL_SHARE (all of Alberta's hydropower x the share a year ago).

PRIVATE: AESO's terms allow "non-commercial, personal or educational purposes". A plain sum of its meters is a quarterly total of its data. So the row stays in data/ (never committed) and
live_fingerprint.csv holds only its fingerprint and the time. The row holds a random word, so the numbers cannot be guessed from the fingerprint. Never copy a figure from the screen into a file that is committed.
Source: Alberta Electric System Operator (AESO), hourly metered volumes, over plain http because the site refuses a secure connection. Not an official version of its data."""
import argparse, collections, contextlib, csv, datetime as dt, gzip, hashlib, io, json, pathlib, secrets, sys
sys.stdout.reconfigure(encoding="utf-8"); sys.dont_write_bytecode = True; H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, coverage, score as z
RULE = json.loads((H / "frozen_live_rule.json").read_text(encoding="utf-8")); PERIOD = RULE["period"]; T = z.I(PERIOD); SEVEN = RULE["codes"]; NAMED, SMALL = SEVEN[:3], SEVEN[3:]
START, FIRST_LOOK, SAVE_FROM, LAST_DAY = (dt.date.fromisoformat(RULE["dates"][k]) for k in ("nothing_before", "first_look", "saving_from", "last_day"))
OWNERS = {"TAHL": set(NAMED), "TAC2": set(SMALL)}; ALL = sorted(coverage.SEL); MW = dict(BIG=120, BRA=355, BOW1=338, TAY1=13, BLYR=3, STMY=2, WTRN=3); NINE = 1445
LIVE = H / "data/live"; STOP = LIVE / "refused.txt"; ROW = H / "data/live_forecasts.csv"; SEAL = H / "live_fingerprint.csv"; OUT = H / "live_outcome.csv"
VOL = "http://ets.aeso.ca/ets_web/ip/Market/Reports/PublicSummaryAllReportServlet?beginDate={m:02d}01{y}&endDate={m:02d}{d:02d}{y}&contentType=csv"
CHANGE, SHARE, TESTED = "T year ago + change in Alberta's total", "T Alberta's total x year-ago share", "MAIN count x ratio of last four"
today = lambda: L.dt.date.today(); sha = lambda p: hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest(); months = lambda t: [(t // 4, t % 4 * 3 + k) for k in (1, 2, 3)]
length = lambda y, m: (dt.date(y + m // 12, m % 12 + 1, 1) - dt.date(y, m, 1)).days; stored = lambda y, m: H / f"data/aeso/vol_{y}_{m:02d}.csv.gz"


def meter(p, y, m):
    """One month's file -> {(code, day): 24 readings}, owner codes, and what is wrong with it. Never reads the live quarter before 1 January 2027."""
    if (y, m) >= months(T)[0] and today() < START: sys.exit("nothing is worked out for October to December 2026 before 1 January 2027")
    v, bad, own = {}, set(), {k: set() for k in OWNERS}
    for day, o, _, c, x in coverage.rows(p):
        if not day or (day.year, day.month) != (y, m): bad.add("rows of another month"); continue
        if (c, day) in v: bad.add(f"{c} stands twice on one day")
        v[c, day] = [float(a) for a in x if a.strip() not in ("", "-")]
        if c in MW and any(not -1 <= a <= 1.5 * MW[c] for a in v[c, day]): bad.add(f"{c} has an hour outside what its machines can do")
    with gzip.open(p, "rt", encoding="utf-8") as f:
        for r in csv.reader(f):
            if len(r) > 20 and r[0] in own: own[r[0]].add(r[2])
    return v, own, sorted(bad)


def lacking(v, y, m):
    """Hours missing at the worst of the twelve codes. Clock changes only in the years before the rule: Alberta's clocks did not go back on 1 November 2026."""
    n = length(y, m) * 24 + ({3: -1, 11: 1}.get(m, 0) if (y, m) < (2026, 10) else 0); k = collections.Counter()
    for (c, _), x in v.items(): k[c] += len(x)
    if (y, m) >= (2026, 10) and any(len(x) != 24 for x in v.values()): return max(1, max(n - k[c] for c in ALL))
    return max(abs(n - k[c]) for c in ALL)


def count(t, paths):
    """GWh of one quarter in the shape of the study's counted.csv, from the raw files alone; plus the four small dams, changes of owner codes, faults, hours missing, longest standstill"""
    s, mon, own, bad, miss, run, still = collections.Counter(), collections.Counter(), [], [], 0, collections.Counter(), collections.Counter()
    for i, ((y, m), p) in enumerate(zip(months(t), paths)):
        v, o, b = meter(p, y, m); bad += [f"{y}-{m:02d}: {x}" for x in b]; miss = max(miss, lacking(v, y, m))
        own += [f"{y}-{m:02d}: the owner code {k} holds {', '.join(sorted(o[k])) or 'nothing'}, not {', '.join(sorted(OWNERS[k]))}" for k in OWNERS if o[k] != OWNERS[k]]
        for (c, _), x in sorted(v.items(), key=lambda a: a[0][1]):
            s[c] += sum(x) / 1000; mon[i] += sum(x) / 1000 * (c in NAMED)
            if c in NAMED:
                for a in x: run[c] = run[c] + 1 if a <= 0 else 0; still[c] = max(still[c], run[c])
    c = {k: s[k] for k in NAMED} | {"ALL": sum(s[k] for k in ALL), "n": sum(s[k] for k in NAMED), "m1": mon[0], "m2": mon[1], "m3": mon[2]}
    return c, sum(s[k] for k in SMALL), own, bad, miss, still


def row(t, c, small, data):
    """All columns for quarter t. Nothing printed for t or later is used."""
    C, R, TT, LT, P = data; C = {i: x for i, x in C.items() if i < t} | {t: c}; R = {i: x for i, x in R.items() if i < t}; TT = {i: x for i, x in TT.items() if i < t}
    o, v = z.ours(C, R, t), z.rivals(C, R, TT, LT, P, t)
    if not o or CHANGE not in v: sys.exit("a figure of an earlier quarter is missing; nothing saved")
    return dict(MAIN=c["n"] + small, OLD_FORMULA=o[TESTED], BENCHMARK=(v[CHANGE] + v[SHARE]) / 2, RIVAL_CHANGE=v[CHANGE], RIVAL_SHARE=v[SHARE], YEAR_AGO=v["year ago"])


def odd(f):
    """True if the columns are too far apart: a file was probably misread. In the past quarters since 2024 the first was within 8%, the second within 12%."""
    return not (.85 < f["MAIN"] / f["BENCHMARK"] < 1.15 and .8 < f["MAIN"] / f["OLD_FORMULA"] < 1.2)


def collect():
    """This evening's look: December first; October and November only if December is whole. At most three requests a day. A refusal is final."""
    if STOP.exists(): sys.exit(f"AESO refused earlier ({STOP.read_text(encoding='utf-8')}): no retry. Tell the owner. Nothing saved")
    here = LIVE / f"look_{today()}"; note = here / "stopped.txt"; here.mkdir(parents=True, exist_ok=True); out = {}
    if note.exists(): sys.exit(f"already asked today: {note.read_text(encoding='utf-8')}. Try tomorrow with the same command (last day {LAST_DAY}). Nothing saved")
    def halt(s): note.write_text(s, encoding="utf-8"); sys.exit(f"{s}. Nothing saved; try tomorrow with the same command (last day {LAST_DAY})")
    for y, m in sorted(months(T), reverse=True):
        p = out[y, m] = here / f"vol_{y}_{m:02d}.csv.gz"
        if p.exists(): continue
        s, _, b = net.fetch(VOL.format(y=y, m=m, d=length(y, m)))
        if s in (401, 403, 418, 429): STOP.write_text(f"{today()}, status {s}", encoding="utf-8"); sys.exit(f"refused by AESO ({s}): stop for good, do not retry. Nothing saved")
        if s != 200: halt(f"AESO answered {s if isinstance(s, int) else 'with a broken connection'}")
        if b.lstrip()[:1] == b"<": halt("AESO sent a web page in place of the table: look at it by eye, it may be a refusal")
        part = here / "part.csv.gz"; part.write_bytes(gzip.compress(b, 6))
        try: v, _, bad = meter(part, y, m); gap = lacking(v, y, m)
        except Exception as e: part.unlink(); halt(f"{y}-{m:02d} is not the usual table ({type(e).__name__}): look at it by eye")
        if gap or bad: part.unlink(); halt(f"{y}-{m:02d} is not whole yet: up to {gap} hours missing at one code" + ("; " + "; ".join(bad) if bad else ""))
        part.replace(p); print(f"{p.name}: fetched, every hour there for all twelve codes", flush=True)
    return [out[k] for k in months(T)]


def moved(old, new):
    """Change in percent of the seven codes' sum over the days that stand in both sets of files"""
    a = b = 0.
    for (y, m), p, q in zip(months(T), old, new):
        if not p.exists(): continue
        x, w = meter(p, y, m)[0], meter(q, y, m)[0]; k = [i for i in x if i in w and i[0] in SEVEN and len(x[i]) == len(w[i])]; a += sum(sum(x[i]) for i in k); b += sum(sum(w[i]) for i in k)
    return 100 * (b / a - 1) if a > 0 else 999.


def seal():
    with open(SEAL, "w", newline="", encoding="utf-8") as g: csv.writer(g).writerows([["sealed_utc", "period", "sha256"], [dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), PERIOD, sha(ROW)]])
    print("SAVED and sealed. Commit only", SEAL.name, "- the figures stay in data/")


def sealed():
    if not SEAL.exists() or not ROW.exists(): sys.exit("no sealed forecast here; nothing done")
    k = next(csv.DictReader(open(SEAL, encoding="utf-8"))); r = next(csv.DictReader(open(ROW, encoding="utf-8")))
    if sha(ROW) != k["sha256"]: sys.exit("the row does not fit its fingerprint; nothing done, tell the owner")
    return r, k["sealed_utc"][:10]


def live(a):
    if today() < START: sys.exit("nothing before 1 January 2027: the quarter is not over. Nothing read, nothing saved")
    if ROW.exists() and not SEAL.exists() and L.saved(H / "data", PERIOD): return seal()                      # the run broke off between the two steps
    if SEAL.exists(): sys.exit(f"{PERIOD} is already saved and sealed; nothing changed")
    data = z.load(); L.guard(H / "data", PERIOD, "2026-12-31", LAST_DAY.isoformat(), T in data[1])
    if today() < FIRST_LOOK: sys.exit(f"the first look is on {FIRST_LOOK}: December cannot be whole and settled before. Nothing asked, nothing saved")
    if today() < SAVE_FROM and not a.dry: sys.exit(f"nothing is saved before {SAVE_FROM}; until then only --dry. Nothing asked, nothing saved")
    if not a.dry and len(a.plants.strip()) < 20: sys.exit("first look for sold or new dams and say in --plants what was found, when and where. Nothing saved")
    if sum(data[1].get(T - i, 0) for i in (1, 2, 3)) != NINE: sys.exit("the nine months do not add up to 1,445 GWh; nothing saved")
    F = collect(); c, small, own, bad, miss, still = count(T, F)
    if miss or bad: sys.exit("the files are not whole; nothing saved")
    if own: sys.exit("; ".join(own) + ". The list of dams is fixed: nothing saved, tell the owner")
    flags = [(k, f"{k} stood still for {n} hours in a row (longest in the past quarters: 23)") for k, n in still.items() if n > 24]
    looks = sorted(p for p in LIVE.glob("look_*") if p.name < f"look_{today()}" and all((p / f.name).exists() for f in F)); m0 = moved([stored(*k) for k in months(T)], F); m1 = moved([looks[0] / f.name for f in F], F) if looks else None
    print(f"change on the same days since the files of 27 December: {m0:+.2f}%;", f"since the first whole look ({looks[0].name[5:]}): {m1:+.2f}%" if looks else "no earlier whole look")
    if max(abs(m0), abs(m1 or 0)) > 3: sys.exit("that is over 3%: perhaps misread. Nothing saved; look at the files by eye and tell the owner")
    if not looks and not a.dry and today() < LAST_DAY: sys.exit("this was the first whole look; a second one on another evening comes before saving, to see whether AESO corrects its rows. Nothing saved; same command tomorrow")
    for k, s in flags: print("LOOK:", s, "" if k in a.plants else "<- not named in --plants")
    if [k for k, _ in flags if k not in a.plants]: sys.exit("look at these points first and name them in --plants with what was found. Nothing saved")
    f = row(T, c, small, data)
    if odd(f): sys.exit("our count and the simple forecasts are too far apart: perhaps misread. Nothing saved; look at the files by eye")
    if a.dry:
        print("every check passed"); [print(f"  {k:14} {v:9.1f}") for k, v in f.items() if a.show]
        if a.show: print("PRIVATE: for the owner's screen only")
        return print("DRY RUN, nothing saved")
    r = dict(period=PERIOD, months="October to December 2026", unit="GWh", **{k: float(v) for k, v in f.items()}, changed_since_27_dec_pct=m0, changed_since_first_look_pct="" if m1 is None else m1, first_look=looks[0].name[5:] if looks else "none",
             files=" ".join(sha(p)[:16] for p in F), plants=a.plants, random_word=secrets.token_hex(16))
    with contextlib.redirect_stdout(io.StringIO()): L.save(H / "data", r, r["BENCHMARK"], .85, 1.15)          # its screen output would show the figures
    seal()


def outcome(a):
    r, on = sealed()
    if OUT.exists(): sys.exit("the outcome is already written; nothing changed")
    try: day = dt.date.fromisoformat(a.reported_on)
    except ValueError: sys.exit("give --reported-on as YYYY-MM-DD")
    if not dt.date.fromisoformat(on) < day <= today(): sys.exit("the results day must lie after the day of saving and not in the future; nothing written")
    if len(a.source) < 10: sys.exit("give --source: document and page")
    y = a.score; g = lambda k: abs(float(r[k]) - y)
    if not .5 < y / float(r["BENCHMARK"]) < 2: sys.exit("that figure is far from every forecast: check the row and the quarter. Nothing written")
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["period", "line", "against", "result", "reported_gwh", "reported_on", "saved_on", "source"])
        for k in ("MAIN", "OLD_FORMULA"): v = "won" if g(k) < g("BENCHMARK") else "lost"; w.writerow([PERIOD, k, "BENCHMARK", v, f"{y:g}", day, on, a.source]); print(k, "against BENCHMARK:", v)
    print("written to", OUT.name, "- without forecasts and without the size of a miss")


def open_row(a):
    sealed()
    if not OUT.exists(): sys.exit("first the results (--score); the row stays sealed until then")
    if len(a.ruling) < 20: sys.exit("the figures are a quarterly total of AESO's data: say in --ruling who allowed publishing them, and when. Nothing published")
    p = H / "live_forecasts.csv"
    if p.exists(): sys.exit("already published")
    p.write_bytes(ROW.read_bytes()); print("row copied to", p.name, "| allowed by:", a.ruling)


def check():
    names = [(h, n.strip(" *\n")) for h, n in (l.split(None, 1) for l in open(H / "inputs_sha256.txt", encoding="utf-8") if len(l.split(None, 1)[0]) == 64)]
    bad = [n for h, n in names if hashlib.sha256((H / n).read_bytes()).hexdigest() != h]
    for n in bad: print("CHANGED SINCE THE TEST:", n)
    C, R, O, V = z.build(); data = z.load(); ts = z.COUNTED; S = {z.I(r["quarter"]): float(r["small4"]) for r in csv.DictReader(open(H / "data/counted4.csv"))}
    F = {t: row(t, C[t], S[t], data) for t in ts}; col = lambda k: {t: F[t][k] for t in F}; mi = lambda k, how, s: z.miss(col(k), R, s, how); w = lambda a, b, s: z.wins(col(a), col(b), R, s)
    back = [t for t in sorted(C) if t >= z.I("2023Q1")]; new = [t for t in ts if t >= z.I("2024Q1")]; G, D, gaps, faults, codes, stand, far = {}, 0, 0, 0, 0, 0, 0
    for t in back:                                                                  # each past quarter from its three raw files, through the code of the live run
        c, small, own, b, miss, still = count(t, [stored(*k) for k in months(t)]); G[t] = c["n"] + small; gaps += miss; faults += len(b); codes += len(own); stand = max(stand, *still.values())
        D += any(abs(c[k] - C[t][k]) > .001 for k in C[t]) or abs(small - S[t]) > .001
        if t in F: f = row(t, c, small, data); D += any(abs(f[k] - F[t][k]) > .001 for k in f) or abs(f["OLD_FORMULA"] - O[TESTED][t]) > .001; far += odd(f)
    L.compare(dict(files_changed=len(bad), quarters=len(ts), rivals=len(V), forecasts_differ=sum(abs(F[t]["OLD_FORMULA"] - O[TESTED][t]) > 1e-9 for t in ts), old_miss_a=mi("OLD_FORMULA", "a", ts), old_miss_b=mi("OLD_FORMULA", "b", ts),
                   benchmark_a=mi("BENCHMARK", "a", ts), benchmark_b=mi("BENCHMARK", "b", ts), old_won=w("OLD_FORMULA", "BENCHMARK", ts), old_won_last8=w("OLD_FORMULA", "BENCHMARK", ts[-8:]), change_a=mi("RIVAL_CHANGE", "a", ts), share_a=mi("RIVAL_SHARE", "a", ts),
                   raw_quarters=len(back), raw_quarters_differ=D, raw_hours_missing=gaps, raw_faults=faults, raw_other_codes=codes, raw_longest_standstill=stand, raw_too_far_apart=far,
                   dams17_miss=sum(abs(G[t] / R[t] - 1) for t in back) / len(back) * 100, dams17_within_1pct=sum(abs(G[t] / R[t] - 1) < .01 for t in back), dams17_a_2024=mi("MAIN", "a", new), dams17_b_2024=mi("MAIN", "b", new),
                   dams17_won_2024=w("MAIN", "BENCHMARK", new), dams17_won_last8=w("MAIN", "BENCHMARK", ts[-8:]), nine_months=sum(R[T - i] for i in (1, 2, 3))),
              dict(files_changed=0, quarters=15, rivals=194, forecasts_differ=0, old_miss_a=1.84, old_miss_b=1.90, benchmark_a=2.00, benchmark_b=2.06, old_won=7, old_won_last8=2, change_a=2.25, share_a=2.47,
                   raw_quarters=15, raw_quarters_differ=0, raw_hours_missing=0, raw_faults=0, raw_other_codes=0, raw_longest_standstill=23, raw_too_far_apart=0,
                   dams17_miss=.14, dams17_within_1pct=15, dams17_a_2024=.17, dams17_b_2024=.17, dams17_won_2024=10, dams17_won_last8=7, nine_months=NINE))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?")
    for x in ("--check", "--dry", "--show", "--open"): ap.add_argument(x, action="store_true")
    for x in ("--plants", "--reported-on", "--source", "--ruling"): ap.add_argument(x, default="")
    ap.add_argument("--score", type=float); a = ap.parse_args()
    if a.check: return check()
    if a.score is not None: return outcome(a)
    if a.open: return open_row(a)
    if a.quarter != PERIOD: ap.error(f"give {PERIOD}")
    if a.show and not a.dry: ap.error("--show goes with --dry")
    live(a)


if __name__ == "__main__":
    try: main()
    except Exception as e: sys.exit(f"stopped by an error of the kind {type(e).__name__}, line {e.__traceback__.tb_next.tb_lineno if e.__traceback__.tb_next else '?'}; no figure shown. Tell the owner")          # the message itself could hold a reading
