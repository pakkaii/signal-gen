"""Live forecast of MMG's revenue, July to December 2026, million US dollars. Rules: frozen_live_rule.json (2 January 2027), on top of frozen_choices.json, frozen_amendment.json, score.py, review.md.

  python forecast_live.py --check     rebuilds the scored test and runs three past half-years from the reports themselves through the code used here; must say "0 differ"
  python forecast_live.py 2026H2      looks for the production report for October to December, then for the World Bank's December prices; saves the forecasts, once
     --dry                            the same without saving
     --looked "TEXT"                  what was found at the points the script stops at; each has to be named in it, spelled as printed; the text is saved and public
     --typed FILE --printed DATE      metal SOLD typed in after reading the saved report twice by eye (the script writes the empty table), and the report's filing date
     --hedge METAL TYPE TONNES PRICE MONTHS     only for a hedge table in the production report with volume, price and months inside July to December 2026:
                                      --hedge copper swap 6000 9500 7-9     --hedge zinc collar 3000 2900/3300 10-12

MAIN = metal by metal: last half's revenue per tonne sold, hedge results taken out, x change in the average market price x tonnes sold: the formula that was tested. ONE_RATIO = last half's revenue x the
growth of (all tonnes x prices); better in the test, not the fixed formula. The next ones use prices and the yearly output plan of the September report, not the tonnes: BENCHMARK = average of plan
and last half, both at new prices (the verdict's rival, 8.7% in the test); GUIDED_X_MARKET = what is left of the plan x market price (8.0%); TWO_PARTS_PLAN = two parts plan, one part last half (8.3%).
MAIN_ACCOUNT_HEDGES = MAIN with the hedges listed in the accounts of 30 June 2026: for information, never tested.
Reports come from hkexnews.hk by script under the written permission the project owner reported on 21 December 2026. Prices: World Bank (The Pink Sheet). Reports, lists and price files stay in data/live/."""
import argparse, csv, datetime as dt, hashlib, html, json, math, pathlib, re, statistics as st, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import openpyxl
import live_six as L, look_tables as lt, net, parse_tonnes as pt, review as rv, review_read as rr, score as z
PERIOD, LAST = "2026H2", "2026H1"; LIVE = H / "data/live"; DOCS = LIVE / "data/docs"; RULE = json.load(open(H / "frozen_live_rule.json", encoding="utf-8"))
LAST_DAY, LATEST = dt.date(2027, 1, 26), dt.date(2027, 2, 12)          # 26 January; only if the report itself is late: three days after it, never after 12 February
SITE, PINK, STOCK = "https://www1.hkexnews.hk", "https://www.worldbank.org/en/research/commodity-markets", 2693
FIVE = ("Las Bambas", "Kinsevere", "Khoemacau", "Dugald River", "Rosebery"); PLAN = "mean of guidance and last half + price"
for o in (z.HALVES, rv.SEQ): PERIOD in o or o.append(PERIOD)
z.IX[PERIOD] = len(z.HALVES) - 1; plain_rows = rv.rows; EXTRA = []; rv.rows = lambda n: plain_rows(n) + (EXTRA if n == "hedges.csv" else [])          # hedges typed in reach the reviewer's code too
close = lambda a, b: abs(a - b) <= max(3, .001 * abs(b))
Q = lambda t, back=0: f"p_{t[:4]}Q{(2 if t[-1] == '1' else 4) - back}"


# ------------------------------------------------ reading a report
def read(name, root=H):
    """(mine, metal) -> {'sold': the seven printed columns, 'made': ...}: five quarters, this year so far, last year"""
    lt.D, old = root / "data/docs", lt.D
    try:
        text = lt.text(name)
        try: rows = pt.rows(name)[0]
        except (StopIteration, IndexError, ValueError): return None, "the tables were not found", text
    finally: lt.D = old
    out = {}
    for _, mine, metal, kind, lab, v in rows:
        if not mine or not metal or len(v) != 7: return None, f"a line could not be read: {mine} {metal} {lab[:40]}", text
        o = out.setdefault((mine, metal), {}); o[kind] = [a + b for a, b in zip(o.get(kind, [0] * 7), v)]
    return out, "", text


def second_reader(name, root=H):
    """metal sold, by the reviewer's own reader, summed by mine and metal"""
    rr.H, old = root, rr.H; out = {}
    try:
        for mine, metal, unit, v, _ in rr.read(name):
            if len(v) == 7: out[mine, metal] = [a + b for a, b in zip(out.get((mine, metal), [0] * 7), v)]
    finally: rr.H = old
    return out


def layout(text, t):
    """every table must have the five expected quarters, and stand under the name of a known mine"""
    y = int(t[:4]); want = [("JUN", y - 1), ("SEP", y - 1), ("DEC", y - 1), ("MAR", y), ("JUN", y)] if t[-1] == "1" else [("DEC", y - 1), ("MAR", y), ("JUN", y), ("SEP", y), ("DEC", y)]; bad, seen = [], set()
    for i, l in enumerate(text):
        if not re.search(r"QUARTER\s+ENDED", l): continue
        mine = re.sub(r"\(continued\)|\s+", " ", text[i - 1]).strip(); mine = "Khoemacau" if re.match(r"Kho\S*macau$", mine) else mine; seen.add(mine)
        got = [(a, int(b)) for a, b in re.findall(r"\b(JUN|SEP|DEC|MAR)\s+(20\d\d)", text[i + 1])][:5]                       # the year columns that follow may carry a month too
        if got != want: bad.append(f"the quarters above the table of {mine} are not the expected ones")
    return bad + [f"table of an unknown or new mine: {m[:40]}" for m in seen - set(FIVE)] + [f"no table for {m}" for m in set(FIVE) - seen]


def compare(new, old, n):
    """the new report's metal sold against the report three months earlier: quarters already printed, the n quarters of the year so far against their sum, and the
    newest quarter as year less nine months (or half less three months). Returns (what must stop the run, points a person has to look at)"""
    stop, look = [], []
    for k in sorted(set(new) | set(old)):
        name = " ".join(k); a, b = new.get(k, {}).get("sold"), old.get(k, {}).get("sold")
        if not a and not b: continue
        if not a: stop.append(f"{name}: missing, but it was in the earlier report"); continue
        if not close(sum(a[5 - n:5]), a[5]): stop.append(f"{name}: the quarters do not add up to the year so far")
        if not b: look.append((name, f"{name}: new, not in the earlier report")); continue
        year = a[5]
        if not close(year - b[5], a[4]): look.append((name, f"{name}: the newest quarter is not the year so far less the earlier report's year so far (restated, or misread)"))
        if any(not close(x, y) for x, y in zip(a[:4], b[1:5])): look.append((name, f"{name}: an earlier quarter differs from the report three months ago (restated, or misread)"))
        u = st.mean(a[:4]); u > 0 and not u / 3 <= a[4] <= 3 * u and look.append((name, f"{name}: the newest quarter is more than three times, or under a third of, the average of the four before"))
    return stop, look


quarters = lambda t: 4 if t[-1] == "2" else 2


def words(text):
    """what the report says outside the numbers: (stops, points to look at)"""
    start = next((i for i, l in enumerate(text) if re.search(r"QUARTER\s+ENDED", l)), 0)
    return (["nickel stands among the production tables"] if any(re.search("nickel", l, re.I) for l in text[max(0, start - 2):]) else []), [("hedges", "the report speaks of hedges: a table with volume, price and months inside the half goes in with --hedge, anything else is left out")] if any(re.search(r"hedg|\bcollar|\bswap", l, re.I) for l in text) else []


def report(t, root, before=None):
    """tonnes of half-year t and of the half before, as printed in its own report. Returns (rows, stops, points to look at)"""
    a, why, text = read(Q(t), root); b = before or read(Q(t, 1))[0]; stop, look = words(text); stop += layout(text, t)
    if a is None or b is None: return None, stop + [why or "the report three months earlier could not be read"], look
    s2 = second_reader(Q(t), root)
    for k in sorted(set(a) | set(s2)):
        if a.get(k, {}).get("sold") != s2.get(k): stop.append(f"{' '.join(map(str, k))}: the two readers do not agree")
    s, more = compare(a, b, quarters(t)); return a, stop + s, look + more


# ------------------------------------------------ the forecasts
def put(t, rows):
    """lays the report's two half-years into the tables of score.py and review.py, in place of anything there"""
    k = z.HALVES[z.IX[t] - 1]
    for d in (z.S, z.Q): [d.pop(x) for x in [x for x in d if x[0] == t]]
    for h in (t, k): rv.SOLD[t, h], rv.MADE[t, h] = {}, {}
    for (mine, metal), v in rows.items():
        s, m = v.get("sold", [0] * 7), v.get("made", [0] * 7)
        for h, i in ((t, 3), (k, 1)): z.S[t, h, mine, metal] = rv.SOLD[t, h][mine, metal] = s[i] + s[i + 1]; z.Q[t, h, mine, metal] = rv.MADE[t, h][mine, metal] = m[i] + m[i + 1]


def value(rows):
    """result of hedges in US$ million, by metal: swap = tonnes x (fixed - month's average); collar = only the part outside its two limits"""
    o = {}
    for r in rows:
        n, p = float(r["tonnes"]), z.PM[r["month"]][r["metal"]]
        o[r["metal"]] = o.get(r["metal"], 0) + n * (float(r["fixed"]) - p if r["type"] == "swap" else max(float(r["put"]) - p, 0) - max(p - float(r["call"]), 0)) / 1e6
    return o


def hedge_rows(metal, kind, tonnes, price, months):
    if metal not in ("copper", "zinc") or kind not in ("swap", "collar") or not re.fullmatch(r"(7|8|9|10|11|12)-(7|8|9|10|11|12)", months): sys.exit("--hedge METAL TYPE TONNES PRICE MONTHS, for example: copper collar 6000 11000/12500 7-9. Nothing saved")
    a, b = map(int, months.split("-")); p = [float(x) for x in price.split("/")]; n = float(tonnes)
    if b < a or len(p) != (1 if kind == "swap" else 2) or n <= 0: sys.exit("a swap has one price, a collar two (lower/upper); months from-to. Nothing saved")
    return [dict(half=PERIOD, metal=metal, month=f"2026M{i:02d}", type=kind, tonnes=n / (b - a + 1), fixed=p[0] if kind == "swap" else "", put=p[0] if kind == "collar" else "", call=p[-1] if kind == "collar" else "", doc="typed in") for i in range(a, b + 1)]


def row(t):
    """every column for half-year t, from score.py; each one that review.py also has must come out the same there"""
    k = z.HALVES[z.IX[t] - 1]; R, F, A = z.rivals(t), rv.frozen(t), rv.added(t)
    r = dict(MAIN=z.ours(t), ONE_RATIO=z.one_basket(t), BENCHMARK=R[PLAN], GUIDED_X_MARKET=A["11 guided output x market price"], TWO_PARTS_PLAN=(2 * R["guidance (even halves) + price"] + R["last half + price"]) / 3, LAST_HALF_NEW_PRICES=R["last half + price"], LAST_HALF=z.REV[k], YEAR_AGO=R["year ago"])
    for a, b in dict(MAIN=rv.ours(t), ONE_RATIO=rv.one_ratio(t), BENCHMARK=F["guidance even + last half"], TWO_PARTS_PLAN=rv.mixes(t)["mix 2:1 guidance and last half"]).items():
        if abs(r[a] - b) > .01 or not math.isfinite(b): sys.exit(f"{a}: score.py and review.py do not agree. Nothing saved; tell the owner")
    return r


# ------------------------------------------------ the check
def check():
    bad = [n for h, n in (l.split(None, 1) for l in open(H / "live_inputs.sha256", encoding="utf-8")) if hashlib.sha256((H / n.strip()).read_bytes()).hexdigest() != h]
    for n in bad: print("CHANGED SINCE THE TEST:", n.strip())
    T = [t for t in z.HALVES[1:-1] if t not in z.OUT]; C = [t for t in T if t not in z.CRISIS and t not in z.LATE_BASE]; B = {t: row(t) for t in C}; e = lambda k, t: abs(B[t][k] / z.REV[t] - 1) * 100
    F1 = dict((a, (float(b), float(c), float(d))) for a, b, c, d in re.findall(r"^(\d{4}H\d)\s+yes\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)", (H / "out_first.txt").read_text(encoding="utf-8"), re.M)); s = lambda k, t: (B[t][k] / z.REV[t] - 1) * 100
    off = sum(any(abs(s(k, t) - x) > .0501 for k, x in zip(("MAIN", "BENCHMARK", "ONE_RATIO"), F1[t])) for t in C); back = stops = 0
    for t in ("2025H1", "2025H2", "2026H1"):                                 # as on the day: the half's tonnes forgotten, then read again from its own report
        keep = {n: dict(d) for n, d in (("S", z.S), ("Q", z.Q))}; a, stop, look = report(t, H)
        for x in stop: print("  ", t, "STOP:", x)
        for _, x in look: print("  ", t, "look:", x)
        if a is None: back += 1; continue
        put(t, a); r = row(t); stops += bool(stop); d = max(abs(r[k] - B[t][k]) for k in r); back += d > .01; print(f"back-run {t}: {r['MAIN']:,.1f}, scored forecast {B[t]['MAIN']:,.1f} million dollars, largest gap in any column {d:.3f}")
        z.S.clear(); z.S.update(keep["S"]); z.Q.clear(); z.Q.update(keep["Q"])
    m = lambda k: st.mean(e(k, t) for t in C); w = lambda k, a="MAIN", c=C: sum(e(a, t) < e(k, t) for t in c)
    L.compare(dict(files_changed=len(bad), half_years=len(C), differ_from_first_score=off, back_run_differs=back, back_run_stopped=stops, miss=m("MAIN"), benchmark_miss=m("BENCHMARK"), won=w("BENCHMARK"), won_last8=w("BENCHMARK", c=C[-8:]), one_ratio_miss=m("ONE_RATIO"),
                   main_beats_one_ratio=w("ONE_RATIO"), one_ratio_beats_benchmark=w("BENCHMARK", "ONE_RATIO"), guided_x_market_miss=m("GUIDED_X_MARKET"), guided_x_market_won=w("GUIDED_X_MARKET"), two_parts_plan_miss=m("TWO_PARTS_PLAN"), two_parts_plan_won=w("TWO_PARTS_PLAN"), last_half_revenue=z.REV[LAST]),
              dict(files_changed=0, half_years=19, differ_from_first_score=0, back_run_differs=0, back_run_stopped=0, miss=3.03, benchmark_miss=8.67, won=13, won_last8=7, one_ratio_miss=2.44, main_beats_one_ratio=9, one_ratio_beats_benchmark=13, guided_x_market_miss=7.98, guided_x_market_won=16,
                   two_parts_plan_miss=8.30, two_parts_plan_won=12, last_half_revenue=RULE["first_half_revenue"]))


# ------------------------------------------------ the evening run
def get(url, dest, keep=False):
    """one request; a refusal is final for that site"""
    dest.parent.mkdir(parents=True, exist_ok=True); host = url.split("/")[2]; flag = LIVE / f"refused_{host}.txt"
    if flag.exists(): sys.exit(f"{host} refused earlier ({flag.read_text(encoding='utf-8')}): no retry. Tell the owner. Nothing saved")
    if keep and dest.exists() and dest.stat().st_size: return dest.read_bytes()
    s, h, b = net.fetch(url, dest, refresh=True)
    if s in (401, 403, 418, 429): flag.write_text(f"{dt.date.today()}, status {s}", encoding="utf-8"); sys.exit(f"refused by {host} ({s}): stop for good, do not retry. Nothing saved")
    if s != 200 or not b: sys.exit(f"{host} answered {s}; nothing saved, try tomorrow")
    return b


def notices(today):
    """MMG's notices since 1 January on the exchange's list: (filing day, link of the report or None, points to look at). Prints dates and links, never titles"""
    b = get(f"{SITE}/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={STOCK}&documentType=-1&fromDate=20270101&toDate={today:%Y%m%d}&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E", LIVE / f"list_{today}.json")
    try: X = json.loads(json.loads(b.decode("utf-8"))["result"] or "[]") or []
    except (ValueError, KeyError): sys.exit("the exchange's list could not be read; look at it by eye. Nothing saved")
    if any(x["STOCK_CODE"] != "01208" for x in X): sys.exit("the list is not MMG's; nothing saved")
    look, rep = [], []
    for x in sorted(X, key=lambda x: dt.datetime.strptime(x["DATE_TIME"], "%d/%m/%Y %H:%M")):
        t = re.sub(r"\s+", " ", html.unescape(x["TITLE"])).upper(); d = dt.datetime.strptime(x["DATE_TIME"][:10], "%d/%m/%Y").date(); u = SITE + x["FILE_LINK"]
        if re.search(r"(ANNUAL|FINAL|PRELIMINARY) RESULTS|RESULTS (FOR|OF) THE (FULL )?YEAR|ANNUAL REPORT", t) and not re.search(r"DATE OF|BOARD MEETING|BRIEFING|WEBCAST", t): sys.exit(f"the results seem to be out ({d}, {u}): too late, nothing saved")
        if re.search(r"PRODUCTION REPORT|QUARTERLY UPDATE", t) and re.search(r"DECEMBER 2026|FOURTH QUARTER", t): rep.append((d, u, t))
        elif re.search(r"PROFIT|INSIDE INFORMATION|13\.09|ESTIMATE|HEDG|NICKEL|ACQUI|DISPOSAL|COMPLETION|SALE OF|PRODUCTION|SUSPEN", t): look.append((f"notice {d}", f"notice {d}: open it and see whether it prints revenue for July to December or the year, hedges, or a mine bought or sold: {u}"))
    if len(rep) > 1: look.append((f"report {rep[-1][0]}", f"report {rep[-1][0]}: the production report was filed {len(rep)} times; the first is used. Compare by eye: {rep[-1][1]}"))
    print(f"{len(X)} notices of MMG since 1 January 2027, {len(rep)} of them the production report"); return (rep[0][0], rep[0][1], look) if rep else (None, None, look)


def prices(today):
    """newest World Bank file: every month is taken from it; stops if December is missing or older months moved"""
    b = get(PINK, LIVE / f"worldbank_{today}.html").decode("utf-8", "replace"); u = re.findall(r"https://thedocs\.worldbank\.org[^\"\s]+CMO-Historical-Data-Monthly\.xlsx", b); f = LIVE / f"worldbank_{today}.xlsx"
    if not u: sys.exit("no link to the price file on the World Bank's page: look at it by eye. Nothing saved")
    get(u[0], f); return price_file(f)


def price_file(f):
    w = openpyxl.load_workbook(f, read_only=True, data_only=True); r = list(w["Monthly Prices"].iter_rows(values_only=True)); w.close(); head = next(x for x in r if x and any(str(c).strip() == "Copper" for c in x))
    col = {m: [i for i, c in enumerate(head) if str(c).strip().lower() == m] for m in z.PRICED}
    if any(len(c) != 1 for c in col.values()): sys.exit("the columns of the World Bank file have changed; nothing saved")
    new = {x[0]: {m: x[c[0]] for m, c in col.items()} for x in r if isinstance(x[0], str) and re.fullmatch(r"20\d\dM\d\d", x[0])}; stamp = next((str(x[0]) for x in r[:6] if "pdated" in str(x[0])), "no date")
    if any(not isinstance(new.get(x, {}).get(m), (int, float)) for x in z.months(PERIOD) for m in z.PRICED): sys.exit(f"the World Bank file ({stamp}) does not hold all of July to December 2026 yet; nothing saved, try tomorrow")
    far = [(x, m) for x, p in z.PM.items() if x in new and x >= "2025M01" for m in z.PRICED if abs(new[x][m] / p[m] - 1) > .02]
    if far: sys.exit(f"{len(far)} monthly prices since 2025 differ by more than 2% from the file of the test; nothing saved, tell the owner")
    for x, p in new.items(): z.PM[x] = p; rv.PX[int(x[:4]), int(x[5:])] = p
    if any(not .5 < z.P(m, PERIOD) / z.P(m, LAST) < 2 for m in z.PRICED): sys.exit("an average price is less than half or more than twice that of January to June: perhaps misread. Nothing saved")
    return stamp


def typed(path, before):
    """the table filled in by eye: mine, metal, July to September, October to December, year; January to June = year less the two"""
    out = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        k = (r["mine"].strip(), r["metal"].strip())
        try: a, b, y = (float(r[c].replace(",", "")) for c in ("july_to_september", "october_to_december", "year"))
        except (ValueError, KeyError, AttributeError): sys.exit(f"{' '.join(k)}: a number is missing in {path}. Nothing saved")
        o = before.get(k, {}).get("sold")
        if not o or k in out: sys.exit(f"{' '.join(k)}: unknown or given twice. Nothing saved")
        if not (close(a, o[4]) and close(y - o[5], b)): sys.exit(f"{' '.join(k)}: July to September, or the year less nine months, does not fit the September report: read it again. If MMG restated it, ask the owner. Nothing saved")
        out[k] = dict(sold=[o[1], o[2], y - a - b - o[2], a, b, y, 0.])
    if set(out) != {k for k, v in before.items() if "sold" in v}: sys.exit("not every mine and metal of the September report is in the table. Nothing saved")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("half", nargs="?")
    for x in ("--check", "--dry"): ap.add_argument(x, action="store_true")
    ap.add_argument("--looked", default=""); ap.add_argument("--typed"); ap.add_argument("--printed", type=dt.date.fromisoformat); ap.add_argument("--hedge", nargs=5, action="append", default=[]); a = ap.parse_args()
    if a.check: return check()
    if a.half != PERIOD: ap.error(f"give {PERIOD}")
    today = L.dt.date.today(); L.guard(H, PERIOD, "2026-12-31", LATEST.isoformat(), ("r_2026FY", "total") in z.DOC); before = read(Q(PERIOD, 1))[0]
    if before is None: sys.exit("the September report on file could not be read; nothing saved")
    on, url, look = notices(today)
    if not on: sys.exit(f"the production report for October to December is not out yet (20 January by MMG's calendar); nothing saved, try tomorrow")
    print("production report filed", on, url); last = max(LAST_DAY, on + dt.timedelta(3))
    if today > last: sys.exit(f"after {last}: the last day has passed, nothing saved")
    DOCS.mkdir(parents=True, exist_ok=True); pdf = DOCS / f"{Q(PERIOD)}.pdf"
    if get(url, pdf, True)[:4] != b"%PDF": sys.exit("the report is not a PDF; look at it by eye. Nothing saved")
    if a.typed:
        if a.printed != on: sys.exit(f"give --printed with the filing date, {on}. Nothing saved")
        t, how = typed(a.typed, before), "typed in"; s, more = compare(t, before, 4); text = read(Q(PERIOD), LIVE)[2]; stop, hints = words(text); s += stop; more += hints
        if odd := [x for x in layout(text, PERIOD) if "table" in x and "quarters" not in x]: more.append(("mines", "the tables are not those of the five mines (" + "; ".join(odd) + "). A new, sold or missing mine: do not save, ask the owner"))
    else: t, s, more = report(PERIOD, LIVE, before); how = "read by script"
    if s:
        f = LIVE / "typed_2026Q4.csv"
        if not f.exists():
            with open(f, "w", newline="", encoding="utf-8") as o: csv.writer(o).writerows([["mine", "metal", "july_to_september", "october_to_december", "year"]] + [[*k, "", "", ""] for k, v in before.items() if "sold" in v])
        sys.exit("the report could not be read safely:\n  " + "\n  ".join(s) + f"\nRead {pdf.relative_to(H).as_posix()} twice by eye, fill {f.relative_to(H).as_posix()} (metal SOLD) and use --typed and --printed. New, sold or missing mine, or nickel: ask the owner. Nothing saved")
    if any(re.search("nickel", l, re.I) for l in read(Q(PERIOD), LIVE)[2]): more.append(("nickel", "read by eye what the report says on the nickel purchase in Brazil: closed before 21 December 2026 means do not save, ask the owner"))
    look += more; open_ = [k for k, _ in look if k.lower() not in a.looked.lower()]
    for k, x in look: print("LOOK:", x, f"<- '{k}' not named in --looked" if k in open_ else "")
    if open_: sys.exit(f"{len(open_)} point(s) to look at first; name them in --looked with what was found. Nothing saved")
    stamp = prices(today); put(PERIOD, t)
    for n, m, lo, hi in RULE["guidance_2026"]["used"]: z.GD[PERIOD, n, m] = rv.GD[PERIOD, n, m] = (lo + hi) / 2
    EXTRA.extend(r for h in a.hedge for r in hedge_rows(*h)); z.HG |= {(PERIOD, m): v for m, v in value(EXTRA).items()}
    acc = value([r for h in RULE["hedges"]["in_the_accounts_of_30_June_2026"] for r in hedge_rows(*h)]); r = row(PERIOD)
    out = dict(period=PERIOD, unit="US$ m", printed=on.isoformat(), read=how, prices=stamp, hedges="; ".join(" ".join(h) for h in a.hedge) or "none in the report", looked=a.looked, **{k: float(v) for k, v in r.items()}, MAIN_ACCOUNT_HEDGES=float(r["MAIN"] + sum(acc.values())))
    if not .8 < out["MAIN"] / out["ONE_RATIO"] < 1.25: sys.exit("the two forms with tonnes are more than 20% apart: perhaps misread. Nothing saved; tell the owner")
    if a.dry: return print("\n".join(f"{k:24} {v:,.1f}" if isinstance(v, float) else f"{k:24} {v}" for k, v in out.items()), "\nDRY RUN, nothing saved")
    L.save(H, out, out["LAST_HALF"], .5, 2)


if __name__ == "__main__": main()
