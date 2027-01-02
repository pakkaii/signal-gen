"""Live forecast of Yankuang Energy's coal sales income, October to December 2026, million yuan. Rules: frozen_live_rule.json (2 January 2027), on top of frozen_choices.json, frozen_amendment.json, score.py, review.md.

  python forecast_live.py --check     rebuilds the scored test and runs six past quarters from their own notices through the code used here; must say "0 differ". Prints counts and averages only
  python forecast_live.py 2026Q4      looks for the company's notice of coal sold, then fetches the missing official prices, and saves the forecasts, once
     --dry                            the same without saving
     --looked "TEXT"                  what was found at the points the script stops at; each has to be named in it, spelled as printed. The text is saved and public: words only, no figures from the papers
     --typed OWN ALL OWN_YEAR ALL_YEAR --printed DATE      the notice's own coal and all coal sold, quarter and year, in 10,000 tonnes as printed, after reading it twice by eye; "-" for all coal if it prints own coal only
     --yancoal PRICE YEAR_BEFORE      Yancoal's average price of the quarter in Australian dollars and the one a year before, if the script cannot read that notice

MAIN = the formula that was tested (score.py, OURS). ONE_LINE = last quarter's average price x all tonnes x growth of official power coal. BENCHMARK = average of the last two and of the last four quarters' income, each moved to
today's coal prices: the verdict's rival on both measures. For information: LAST_PRICES_NEW_TONNES, PLAN, two harder pairs found with hindsight, and the benchmark with Yancoal's own price.
The company's last reported income is never saved or printed: figures from exchange papers stay in data/. The tested code runs unchanged on a copy of its tables to which the new quarter is added.
Notices: hkexnews.hk by script under the written permission the project owner reported on 21 December 2026. Prices: National Bureau of Statistics of China; World Bank (The Pink Sheet); European Central Bank."""
import argparse, contextlib, csv, datetime as dt, hashlib, html, io, itertools, json, math, pathlib, re, shutil, sys, tempfile, types
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, read_docs as rd
PERIOD, T, LIVE = "2026Q4", 2026 * 4 + 3, H / "data/live"; M = H.parent / "c_mongolian_mining/data"; C = H.parent / "c_cathay_associates/data"
LAST_DAY = dt.date(2027, 2, 5)          # never later: Yancoal's yearly results came from 20 February on
SITE, PINK, NBS, ECB, STOCK = "https://www1.hkexnews.hk", "https://www.worldbank.org/en/research/commodity-markets", "https://www.stats.gov.cn/sj/zxfb/", "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip", 2616
nm = lambda q: f"{q // 4}Q{q % 4 + 1}"; yq = lambda q: (q // 4, q % 4 + 1); idx = lambda r: int(r["year"]) * 4 + int(r["quarter"]) - 1
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))


def put(p, head, R):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, head, extrasaction="ignore"); w.writeheader(); w.writerows(R)


def changed():
    """files that are no longer those of the test (line ends of text files do not count)"""
    out = []
    for l in open(H / "live_inputs.sha256", encoding="utf-8"):
        h, n = l.split(None, 1); p = H / n.strip(); b = p.read_bytes() if p.exists() else b""
        if p.suffix in (".py", ".csv"): b = b.replace(b"\r\n", b"\n")
        if hashlib.sha256(b).hexdigest() != h: out.append(n.strip())
    return out


# ------------------------------------------------ the tested code, run unchanged on another set of tables
def load(name, root, *swap):
    """a script of the study with its home folder set to `root`; `swap` = (old, new) pieces of text, each of which must stand in it exactly once"""
    src = (H / name).read_text(encoding="utf-8")
    for a, b in swap:
        if src.count(a) != 1: sys.exit(f"{name} is not the file this script was written for. Nothing saved")
        src = src.replace(a, b)
    m = types.ModuleType("live_" + name[:-3]); m.__file__ = str(pathlib.Path(root) / name); exec(compile(src, name, "exec"), m.__dict__); return m


def price_table(out, last, pages=None, pink=None, ecb=None):
    """make_prices.py with other dates and newer files -> out; returns its variables (months read, lines it could not read)"""
    y, q = int(last[:4]), int(last[4:]) // 3
    s = [('LAST = "202609"', f'LAST = "{last}"'), ("(y, q) > (2026, 3)", f"(y, q) > ({y}, {q})"), ('open(H / "data/prices_q.csv", "w"', f'open({str(out)!r}, "w"')]
    if pages: s.append(('glob.glob(str(H / "data/prices/p_*.html"))', f'glob.glob(str(H / "data/prices/p_*.html")) + glob.glob({str(pages / "p_*.html")!r})'))
    if pink: s.append(('H.parent / "c_cathay_associates/data/CMO-Historical-Data-Monthly.xlsx"', repr(str(pink))))
    if ecb: s.append(('H.parent / "c_cathay_associates/data/eurofxref-hist.zip"', repr(str(ecb))))
    with contextlib.redirect_stdout(io.StringIO()): return load("make_prices.py", H, *s)


def reader(root, docs):
    """read_docs.py on a folder of papers: docs = {name: file}. Returns (notices, Yancoal prices, what it complains about)"""
    d = root / "data/docs"; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); shutil.copy(H / "data/notice_fix.csv", root / "data/notice_fix.csv")
    for n, p in docs.items():
        for x in ("", ".txt"):
            if pathlib.Path(str(p) + x).exists(): shutil.copy(str(p) + x, str(d / n) + x)
    old, rd.H, o = rd.H, root, io.StringIO()
    try:
        with contextlib.redirect_stdout(o): rd.main()
    finally: rd.H = old
    return rows(root / "data/notices.csv"), rows(root / "data/yancoal.csv"), re.findall(r"^  (\(.*\))$", o.getvalue(), re.M)


def tree(root, t, D, notice, yancoal, filed, prices):
    """the study's tables as they stood on day D, before quarter t was reported, with the new notice, Yancoal's price and the prices added"""
    docs = [r for r in rows(H / "documents.csv") if r["date"] <= D.isoformat() and not (idx(r) == t and r["kind"] in filed)]
    docs += [dict(kind=k, year=yq(t)[0], quarter=yq(t)[1], date=d.isoformat()) for k, d in filed.items() if d]
    put(root / "documents.csv", "kind year quarter date time link read_in".split(), docs)
    for n, new in (("tables", []), ("notices", [notice]), ("yancoal", [yancoal] if yancoal else [])):
        R = rows(H / f"data/{n}.csv"); put(root / f"data/{n}.csv", list(R[0]), [r for r in R if idx(r) < t] + new)
    shutil.copy(H / "data/plan.csv", root / "data/plan.csv")
    R = rows(prices); put(root / "data/prices_q.csv", list(R[0]), [r for r in R if int(r["quarter"][:4]) * 4 + int(r["quarter"][-1]) - 1 <= t])


def columns(root, t):
    """every forecast for quarter t, from score.py; each must come out the same in review.py"""
    s = load("score.py", root); v = load("review.py", root, ('R("../c_china_coal/volumes.csv")', f'csv.DictReader(open({str(H.parent / "c_china_coal/volumes.csv")!r}, encoding="utf-8"))'))
    f, refs, own = s.ours(t); R = s.rivals(t); w = v.work(v.Rule(), t); V, W = w["V"], w["W"]; half = lambda a, b: (a + b) / 2
    r = dict(MAIN=f["OURS"], ONE_LINE=f["B3 B2 x power coal"], BENCHMARK=half(R["average of last 2", "blend"], R["average of last 4", "blend"]), LAST_PRICES_NEW_TONNES=f["B1 last prices x new tonnes"], PLAN=R["yearly plan", "blend"],
             HARDER_PAIR_1=half(R["average of last 2", "blend"], R["half average of last 2, half year ago", "blend"]), HARDER_PAIR_2=half(R["average of last 3", "mean of both"], R["half plan, half average of last 6", "World Bank"]))
    q = dict(MAIN=w["ours"], ONE_LINE=w["line"], BENCHMARK=half(V["avg2", "blend"], V["avg4", "blend"]), LAST_PRICES_NEW_TONNES=w["last"], PLAN=V["plan", "blend"],
             HARDER_PAIR_1=half(V["avg2", "blend"], V["half avg2 half year ago", "blend"]), HARDER_PAIR_2=half(V["avg3", "mean"], V["half plan half avg6", "World Bank"]))
    for k in r:
        if not math.isfinite(r[k]) or abs(r[k] - q[k]) > .5: sys.exit(f"{k}: score.py and review.py do not agree. Nothing saved; tell the owner")
    return dict(r, BENCHMARK_YANCOAL_PRICE=W["N5 hardest with Yancoal's price", "blend"]), own


# ------------------------------------------------ the notice
def judge(t, n, text, bad):
    """a notice as read (thousand tonnes) against the papers on file: (what stops the run, points a person has to look at)"""
    f = lambda k: float(n[k]) if n[k] not in ("", None) else None; own, al, oy, ay = f("own"), f("total"), f("own_ytd"), f("total_ytd"); stop, look = [], []; y, q = yq(t)
    N = {idx(r): r for r in rows(H / "data/notices.csv") if idx(r) < t}; X = {idx(r): r for r in rows(H / "data/tables.csv") if r["column"] == "cur" and idx(r) < t}; p = N[t - 1]
    for b in bad:
        if re.match(rf"\({y}, {q}, 'notice prints own", b): look.append(("traded coal", "traded coal: the notice prints own coal only; the traded tonnes of the notice before are used, as in the test. Check by eye that no line for all coal is there"))
        elif re.match(rf"\({y}, {q}, 'notice", b): stop.append("the lines of the notice do not fit together")
    if not re.search(r"unit[:：]?\(?(10,?000|10kiloton|ten?-?(thousand|kilo))", re.sub(r"\s+", "", text).lower()): stop.append("the unit is not the usual one (10,000 tonnes)")
    if not own or not al or al < own: return stop + ["own coal or all coal is missing, or own coal is more than all coal"], look
    if not .5 < own / float(p["own"]) < 2: stop.append("own coal is less than half or more than twice that of the notice before: a wrong line or unit")
    if al - own > 3 * (float(p["total"]) - float(p["own"])) + 1000: look.append(("traded tonnes", "traded tonnes: more than three times those of the notice before"))
    if t % 4:
        if not oy: stop.append("the year's own coal was not read")
        elif abs(oy - own - float(X[t - 1]["own_t"])) > .05 * own: stop.append("FOOTING: the notice's year less its quarter does not fit the nine-month paper (more than 5% of the quarter)")
        for k, now, qn in (("own coal", oy, own), ("all coal", ay, al)):
            b = p["own_ytd" if k == "own coal" else "total_ytd"]
            if now and b and abs(now - qn - float(b)) > .01 * qn: look.append((f"running total of {k}", f"running total of {k}: the year less the quarter is not the nine months of the notice before (over 1% of the quarter): restated, or misread"))
    for k, c in (("own", "own_prev"), ("total", "total_prev")):
        if t - 4 in N and n.get(c) and abs(float(n[c]) / float(N[t - 4][k]) - 1) > .01: look.append((f"year-ago {k}", f"year-ago {k}: the notice prints another number for the same quarter a year before than a year ago: restated, or misread"))
    w = sorted({x.lower() for x in re.findall(r"(?i)kestrel|common control|retrospective|restate|newenergy|new energy group", text)})
    if w: look.append(("footnote", "footnote: the notice speaks of " + ", ".join(w) + ": read what it says about the tonnes"))
    return stop, look


def read_new(root, t, f_notice, f_yancoal):
    docs = {f"notice_{nm(t)}.pdf": f_notice, f"notice_{nm(t - 1)}.pdf": H / f"data/docs/notice_{nm(t - 1)}.pdf"}
    if f_yancoal: docs |= {f"yancoal_{nm(t)}.pdf": f_yancoal}
    N, Y, bad = reader(root, docs); text = (root / f"data/docs/notice_{nm(t)}.pdf.txt").read_text(encoding="utf-8")
    return next((r for r in N if idx(r) == t), None), next((r for r in Y if idx(r) == t), None), text, bad


# ------------------------------------------------ the check
def check():
    bad = changed(); [print("CHANGED SINCE THE TEST:", n) for n in bad]; tmp = pathlib.Path(tempfile.mkdtemp()); same = lambda a, b: a.replace(b"\r\n", b"\n") == b.replace(b"\r\n", b"\n"); g = {}
    try:
        price_table(tmp / "p.csv", "202609"); g["price_table_differs"] = not same((tmp / "p.csv").read_bytes(), (H / "data/prices_q.csv").read_bytes())
        reader(tmp / "r", {p.name: p for p in (H / "data/docs").glob("*.pdf")}); g["paper_tables_differ"] = sum(not same((tmp / f"r/data/{n}.csv").read_bytes(), (H / f"data/{n}.csv").read_bytes()) for n in ("tables", "notices", "yancoal"))
        units = sum(any("usual one" in x for x in judge(idx(r), r, (H / f"data/docs/notice_{nm(idx(r))}.pdf.txt").read_text(encoding="utf-8"), [])[0]) for r in rows(H / "data/notices.csv")[1:])
        tree(tmp / "s", 9999, dt.date(2027, 1, 1), {}, None, {}, H / "data/prices_q.csv")
        R = rows(H / "data/notices.csv"); put(tmp / "s/data/notices.csv", list(R[0]), R)
        o = io.StringIO(); s = load("score.py", tmp / "s")
        with contextlib.redirect_stdout(o): s.main()
        g["first_score_differs"] = sum(sorted(x) != sorted(y) for x, y in itertools.zip_longest(o.getvalue().splitlines(), (H / "out_first.txt").read_text(encoding="utf-8").splitlines(), fillvalue="")); g["period_table_differs"] = not same((tmp / "s/data/out_periods.csv").read_bytes(), (H / "data/out_periods.csv").read_bytes()); g["unit_not_known"] = units          # letters sorted: one line lists its words in random order
        P = {r["quarter"]: r for r in rows(tmp / "s/data/out_periods.csv")}; X = [r for r in P.values() if r["counted"] == "True"]; B3 = "B3 B2 x power coal"
        e = lambda k, r: abs(float(r[k]) - float(r["actual"])) / float(r["actual"]) * 100; m = lambda k: sum(e(k, r) for r in X) / len(X); m2 = lambda k: sum(abs(float(r[k]) - float(r["actual"])) for r in X) / sum(float(r["actual"]) for r in X) * 100
        won = lambda a, b, Z=X: sum(e(a, r) < e(b, r) for r in Z)
        g |= dict(quarters=len(P), counted=len(X), miss=m("OURS"), benchmark_miss=m("hard1"), won=won("OURS", "hard1"), won_last8=won("OURS", "hard1", X[-8:]), miss_measure2=m2("OURS"), benchmark_miss_measure2=m2("hard2"), won_measure2=won("OURS", "hard2"),
                  one_line_miss=m(B3), one_line_miss_measure2=m2(B3), one_line_won=won(B3, "hard1"), main_beats_one_line=won("OURS", B3))
        gap = stops = foot = 0; day = {(r["kind"], idx(r)): dt.date.fromisoformat(r["date"]) for r in rows(H / "documents.csv")}
        for a in ("2024Q4", "2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3"):          # as on the evening of the notice
            t = int(a[:4]) * 4 + int(a[-1]) - 1; d = H / "data/docs"; D = day["notice", t]; yd = day["yancoal", t]
            n, y, text, b = read_new(tmp / "b", t, d / f"notice_{a}.pdf", d / f"yancoal_{a}.pdf"); stop, look = judge(t, n, text, b)
            tree(tmp / "t", t, D, n, y, dict(notice=D, yancoal=yd), tmp / "p.csv"); c, own = columns(tmp / "t", t)
            bad_ = max(abs(c[k] - float(P[a][z])) for k, z in (("MAIN", "OURS"), ("ONE_LINE", B3), ("BENCHMARK", "hard1"), ("LAST_PRICES_NEW_TONNES", "B1 last prices x new tonnes"))) > .51 or str(own) != P[a]["yancoal_price"]
            gap += bad_; stops += bool(stop); foot += any("FOOTING" in x for x in stop); print(f"back-run {a}: {'DIFFERS' if bad_ else 'same four forecasts as in the test'}; would stop: {'; '.join(stop) or 'no'}; to look at: {', '.join(k for k, _ in look) or 'nothing'}")
        g |= dict(files_changed=len(bad), back_runs_differ=gap, back_runs_stopped=stops, stopped_for_footing=foot)
    finally: shutil.rmtree(tmp, ignore_errors=True)
    L.compare(g, dict(files_changed=0, price_table_differs=0, paper_tables_differ=0, first_score_differs=0, period_table_differs=0, unit_not_known=0, quarters=45, counted=26, miss=5.52, benchmark_miss=10.84, won=18, won_last8=7, miss_measure2=5.59, benchmark_miss_measure2=8.94, won_measure2=18,
                      one_line_miss=6.24, one_line_miss_measure2=5.91, one_line_won=18, main_beats_one_line=15, back_runs_differ=0, back_runs_stopped=2, stopped_for_footing=1))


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


def pdf(url, dest):
    if get(url, dest, True)[:4] != b"%PDF": sys.exit(f"{url} is not a PDF; look at it by eye. Nothing saved")
    return dest


def notices(today):
    """the company's papers since 2 January on the exchange's list. Returns (day, link) of the two notices or None, and points to look at. Prints dates and links, never figures"""
    b = get(f"{SITE}/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={STOCK}&documentType=-1&fromDate=20270102&toDate={today:%Y%m%d}&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E", LIVE / f"list_{today}.json")
    try: X = json.loads(json.loads(b.decode("utf-8"))["result"] or "[]") or []
    except (ValueError, KeyError): sys.exit("the exchange's list could not be read; look at it by eye. Nothing saved")
    return sort_out(X)


def sort_out(X):
    if any(x["STOCK_CODE"] != "01171" for x in X): sys.exit("the list is not Yankuang Energy's; nothing saved")
    look, own, sub = [], [], []
    for x in sorted(X, key=lambda x: dt.datetime.strptime(x["DATE_TIME"], "%d/%m/%Y %H:%M")):
        t = " ".join(html.unescape(re.sub("<.*?>", " ", x["TITLE"])).split()).upper(); d = dt.datetime.strptime(x["DATE_TIME"][:10], "%d/%m/%Y").date(); u = SITE + x["FILE_LINK"]
        if re.search(r"ANNUAL\s?RESULTS|RESULTS (FOR|OF) THE YEAR|ANNUAL REPORT", t) and not re.search(r"PRESENTATION|BOARD MEETING|BRIEFING|FORECAST|ALERT|ESTIMATE", t): sys.exit(f"yearly results seem to be out ({d}, {u}): too late, nothing saved")
        if re.search(r"OPERATIONAL DATA.*FOURTH\s*QUARTER\s*OF 2026", t) and "SUBSIDIARY" not in t: own.append((d, u))
        elif re.search(r"^PUBLICATION.*FOURTH\s*QUARTER\s*OF 2026 OF AN? OVERSEAS SUBSIDIARY", t): sub.append((d, u))
        elif re.search(r"PROFIT|INSIDE INFORMATION|ESTIMATE|PRELIMINARY|ACQUI|DISPOS|COMPLETION|TRANSFER|MERGER|SUSPEN|ACCIDENT|OPERATIONAL DATA|PRODUCTION|KESTREL|ACCOUNTING", t) and u.endswith(".pdf"): look.append((f"notice {d}", u))
    for o in (own, sub):
        if len(o) > 1: look.append((f"second filing {o[-1][0]}", o[-1][1]))
    print(f"{len(X)} papers since 2 January 2027; notice of coal sold: {own[0][0] if own else 'not out'}; Yancoal's: {sub[0][0] if sub else 'not out'}"); return own[0] if own else None, sub[0] if sub else None, look


def official_page(today):
    """the bureau's page for the last ten days of December: looked for in its list of releases (at most 8 pages), then fetched once. None if it is not listed"""
    f = LIVE / "prices/p_202612_3.html"
    if f.exists(): return f
    for i in range(8):
        b = get(NBS + ("index.html" if not i else f"index_{i}.html"), LIVE / f"bureau_{today}_{i}.html").decode("utf-8", "replace")
        for h, x in re.findall(r'href="\./(20\d{4}/t\d{8}_\d+\.html)"[^>]*>\s*([^<]*)', b):
            if re.search(r"2026年12月下旬流通领域重要生产资料", x): get(NBS + h, f); return f
    return None


def prices(today):
    """the price table with October to December 2026, from the tested script. Returns (file, description, points to look at)"""
    page = official_page(today); look = [] if page else [("December page", "December page: the bureau's page for 21 to 31 December is not in its list; December is then the average of its first twenty days")]
    b = get(PINK, LIVE / f"worldbank_{today}.html", True).decode("utf-8", "replace"); u = re.findall(r"https://thedocs\.worldbank\.org[^\"\s]+CMO-Historical-Data-Monthly\.xlsx", b); x = LIVE / f"worldbank_{today}.xlsx"
    if not u: sys.exit("no link to the price file on the World Bank's page: look at it by eye. Nothing saved")
    get(u[0], x, True); z = LIVE / f"ecb_{today}.zip"; get(ECB, z, True); out = LIVE / "prices_q.csv"; m = price_table(out, "202612", LIVE / "prices", x, z)
    return out, *price_points(m, out, look)


def price_points(m, out, look):
    stamp = next((str(r[0]) for r in m.R[:8] if r and "pdated" in str(r[0])), "no date"); new = ("202610", "202611", "202612")
    if any(k not in m.wm for k in new): sys.exit(f"the World Bank file ({stamp}) does not hold all of October to December 2026 yet; nothing saved, try tomorrow")
    if any(len(m.fx.get(k, [])) < 15 for k in new): sys.exit("the European Central Bank's file does not hold all of October to December 2026; nothing saved")
    for b in m.bad:
        if b[0] < "202610": continue
        if len(b) > 3: sys.exit(f"official price page {b[0]}, part {b[1]}: price, change and percentage do not fit together: misread. Nothing saved; tell the owner")
        look.append((f"price page {b[0]}-{b[1]}", f"price page {b[0]}-{b[1]}: no line found for {'coking' if b[2] == 'coke' else 'power'} coal; open the page and see whether the line was renamed. If it was, do not save, tell the owner"))
    for D in (m.coke, m.power):
        for k, (p, c, _) in D.items():
            b = m.prev(*k)
            if k[0] >= "202610" and b in D and abs(D[b][0] / (p - c) - 1) > .01: look.append((f"price step {k[0]}-{k[1]}", f"price step {k[0]}-{k[1]}: the price ten days before, worked out from the change, is not the one printed then"))
    A, B = ({r["quarter"]: r for r in rows(p)} for p in (H / "data/prices_q.csv", out)); q, l = B[PERIOD], B[nm(T - 1)]
    for a, r in A.items():
        for k in list(r)[1:]:
            if a >= "2023Q4" and r[k] and abs(float(B[a][k] or 0) - float(r[k])) > (.02 if k == "wb_usd" else .001) * float(r[k]): sys.exit(f"{k} of {a} is no longer what it was in the test; nothing saved, tell the owner")
    for k in ("coke", "power"):
        if int(q[k + "_months"]) < 2: look.append((f"official {k}", f"official {k}: fewer than two months could be read; by the test's rule the World Bank's price stands in"))
        elif int(q[k + "_months"]) < 3: look.append((f"official {k}", f"official {k}: only two of the three months could be read; the test's rule allows it"))
    if any(q[k] and l[k] and not .5 < float(q[k]) / float(l[k]) < 2 for k in ("coke", "power", "wb_usd", "usdcny", "audcny")): sys.exit("a price is less than half or more than twice that of July to September: perhaps misread. Nothing saved")
    return f"official prices, {q['coke_months']} and {q['power_months']} months; World Bank file {stamp}", look


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?")
    for x in ("--check", "--dry"): ap.add_argument(x, action="store_true")
    ap.add_argument("--looked", default=""); ap.add_argument("--typed", nargs=4, metavar=("OWN", "ALL", "OWN_YEAR", "ALL_YEAR")); ap.add_argument("--printed", type=dt.date.fromisoformat); ap.add_argument("--yancoal", nargs=2, type=float, metavar=("PRICE", "YEAR_BEFORE")); a = ap.parse_args()
    if a.check: return check()
    if a.quarter != PERIOD: ap.error(f"give {PERIOD}")
    today = L.dt.date.today(); L.guard(H, PERIOD, "2026-12-31", LAST_DAY.isoformat(), any(idx(r) == T for r in rows(H / "data/tables.csv")))
    if c := changed(): sys.exit(f"changed since the test: {', '.join(c)}. Nothing saved; tell the owner")
    own, sub, look = notices(today)
    if not own: sys.exit("the notice of coal sold in October to December is not out yet (last year 19 January); nothing saved, try tomorrow")
    on, url = own; print("notice filed", on, url)
    if today > on + dt.timedelta(3): sys.exit(f"the notice was filed more than three days ago ({on}): the forecast belongs to its evening. Nothing saved; tell the owner")
    if not sub and today == on: sys.exit("Yancoal's own notice is not out, and the day is not over. Try tomorrow evening: if it is then dated today it is used, if later the World Bank's price stands in, as in the test. Nothing saved")
    use = sub if sub and sub[0] <= on else None; docs = LIVE / "docs"; f_n = pdf(url, docs / f"notice_{PERIOD}.pdf"); f_y = pdf(use[1], docs / f"yancoal_{PERIOD}.pdf") if use else None
    points = []
    for k, u in look:
        p = pdf(u, docs / u.rsplit("/", 1)[1]); rd.text(p); points.append((k, f"{k}: read {p.relative_to(H).as_posix()}.txt and see whether it prints coal income or group revenue for the quarter or the year, or changes which mines are counted: {u}"))
    n, y, text, bad = read_new(LIVE / "read", T, f_n, f_y); how = "read by script"
    if a.typed:
        if a.printed != on: sys.exit(f"give --printed with the filing date, {on}. Nothing saved")
        p = next(r for r in rows(H / "data/notices.csv") if idx(r) == T - 1); v = [None if x == "-" else float(x.replace(",", "")) * 10 for x in a.typed]; how = "typed in"; bad = [b for b in bad if "'notice" not in b]
        if v[0] is None or v[2] is None: sys.exit("own coal of the quarter and of the year are needed. Nothing saved")
        if v[1] is None: v[1] = v[0] + float(p["total"]) - float(p["own"]); bad.append(f"({2026}, {4}, 'notice prints own coal only')")
        n = dict(year=2026, quarter=4, own=v[0], total=v[1], own_prev="", total_prev="", own_ytd=v[2], total_ytd=v[3] or "")
    stop, more = judge(T, n, text, bad) if n else (["the table was not found"], [])
    if stop:
        sys.exit("the notice cannot be used as it was read:\n  " + "\n  ".join(stop) + f"\nRead {f_n.relative_to(H).as_posix()} twice by eye. Misread: give the numbers with --typed and --printed. Really another FOOTING (mines counted as if always there): by the frozen rule such a quarter does not count; do not save, ask the owner. Nothing saved")
    points += more
    if use:
        if a.yancoal: y = dict(year=2026, quarter=4, price_aud=a.yancoal[0], year_before=a.yancoal[1])
        if not y: sys.exit(f"Yancoal's average price could not be read: read {f_y.relative_to(H).as_posix()} twice by eye and give it with --yancoal. Nothing saved")
        Y = {idx(r): float(r["price_aud"]) for r in rows(H / "data/yancoal.csv")}
        if abs(float(y["year_before"]) - Y[T - 4]) > .5: points.append(("Yancoal a year ago", "Yancoal a year ago: the notice prints another price for the same quarter of 2025 than a year ago: restated, or misread"))
        if not .5 < float(y["price_aud"]) / Y[T - 1] < 2: sys.exit("Yancoal's price is less than half or more than twice that of July to September: read it again and give it with --yancoal. Nothing saved")
        if "kestrel" in rd.text(f_y).lower(): points.append(("Yancoal and Kestrel", "Yancoal and Kestrel: see whether the average price holds Kestrel's coal. The first average price printed is used either way"))
    else: y = None
    table, desc, more = prices(today); points += more
    points = list(dict.fromkeys(points))
    open_ = [k for k, _ in points if k.lower() not in a.looked.lower()]
    for k, x in points: print("LOOK:", x, f"<- '{k}' not named in --looked" if k in open_ else "")
    if open_: sys.exit(f"{len(open_)} point(s) to look at first; name them in --looked with what was found. Nothing saved")
    tree(LIVE / "tree", T, on, n, y, dict(notice=on, yancoal=use and use[0]), table); r, used = columns(LIVE / "tree", T)
    out = dict(period=PERIOD, unit="CNY m", printed=on.isoformat(), read=how, australia="Yancoal's own price" if used else "World Bank price", prices=desc, looked=a.looked, **{k: round(float(v), 1) for k, v in r.items()})
    if not .75 < out["MAIN"] / out["ONE_LINE"] < 1.33: sys.exit("the two forms with tonnes are more than a quarter apart: perhaps misread. Nothing saved; tell the owner")
    if a.dry: return print("\n".join(f"{k:26} {v:,.0f}" if isinstance(v, float) else f"{k:26} {v}" for k, v in out.items()), "\nDRY RUN, nothing saved")
    L.save(H, out, out["BENCHMARK"], .5, 2)


if __name__ == "__main__": main()
