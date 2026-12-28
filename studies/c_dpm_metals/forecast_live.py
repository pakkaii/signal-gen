"""Live forecast of DPM Metals' mine revenue (all of group revenue), October to December 2026, million US dollars. Rules: frozen_choices.json, frozen_amendment.json, score.py.

  python forecast_live.py --check        rebuilds the scored test, runs every counted quarter through the code used here, reads saved notices again; must say "0 differ"
  python forecast_live.py 2026Q4         looks for the company's early notice of metal sold, then for the World Bank's December prices; saves the forecast, once
     --dry                               the same without saving
     --printed YYYY-MM-DD --chelopech GOLD COPPER --ada GOLD --vares GOLD SILVER COPPER ZINC LEAD
                                         metal SOLD in the three months, typed in after reading the saved notice by eye (thousand ounces, million pounds; "-" is 0)
     --sure                              the typed or read numbers are far from last quarter's and were read twice
     --notice-prices GOLD SILVER COPPER ZINC LEAD
                                         only from 25 January 2027, if the World Bank file still lacks December: the quarter's average market prices printed in the notice itself

MAIN = metal sold x average market price x (mines' revenue of the last four reported quarters / the same value for them): the formula that was tested. LAST_SHARE = the same with
last quarter's share only (better in the test, seen after the score). The other columns do not use the notice's metal, only prices: BENCHMARK = half the yearly plan for metal sold,
half the average metal of the last 6 quarters plus metal made but not sold last quarter (smallest miss in the review); PLAN_TWO_THIRDS = the reviewer's hardest of 371;
FIRST_RIVAL = hardest of the first score. Pages, counts and prices stay in data/live/ (personal, non-commercial use); no count is saved in live_forecasts.csv."""
import argparse, contextlib, csv, datetime as dt, hashlib, html, io, json, pathlib, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, score as z
with contextlib.redirect_stdout(io.StringIO()): import review as rv                       # the review prints its whole report when it is loaded
PERIOD = "2026Q4"; Q = z.qi(PERIOD); LIVE = H / "data/live"; LAST_DAY, PRICES_FROM = dt.date(2027, 2, 5), dt.date(2027, 1, 25)      # results on 12 February
SITE, PINK = "https://www.dundeeprecious.com", "https://www.worldbank.org/en/research/commodity-markets"
METALS = ("gold", "silver", "copper", "zinc", "lead"); MINES = {"Chelopech": "Chelopech", "Ada Tepe": "Ada Tepe", "Vareš": "Vares", "Vares": "Vares"}
RIVALS = dict(BENCHMARK=("stock", "half plan, half average METAL of last 6 plus unsold metal, last quarter's ratio"), PLAN_TWO_THIRDS=("rivals", "two thirds plan (even), one third average METAL of last 6, last quarter's ratio"))
FIRST = "half plan (even split), half average of last 6 x metal prices"
FIX = json.load(open(H / "data/live_fix.json"))                                      # one count misread in the local table (review.md, mistake 4); the figures stay local
if rv.MADE[z.qi("2026Q3")]["Vares", "silver"] == FIX["as_read"]: rv.MADE[z.qi("2026Q3")]["Vares", "silver"] = float(FIX["right"])


def row(q, on, sold):
    """every column for quarter q on day `on`; sold: (mine, metal) -> count of the notice, Chelopech and Ada Tepe gold and copper, Vares all five"""
    z.scope(q >= z.VARES_FROM); f = z.forecasts(q, on, sold); s = f["simple"]
    if q not in rv.NOTICE: rv.NOTICE[q], rv.SOLD[q] = on.isoformat(), dict(sold)
    r = rv.build(q)
    if f["L"] != q - 1: sys.exit("the quarter before is not the newest one reported; nothing saved")
    return dict(MAIN=f["ours"], LAST_SHARE=f["short"]["metal sold x prices x last quarter's ratio"], **{k: r[a][n] for k, (a, n) in RIVALS.items()}, FIRST_RIVAL=s[FIRST], LAST_QUARTER=s["last quarter"], YEAR_AGO=s["year ago"])


def plain(p):
    t = re.sub(r"<(script|style).*?</\1>", "", p.read_text(encoding="utf-8", errors="replace"), flags=re.S) if p.suffix == ".html" else p.read_text(encoding="utf-8", errors="replace")
    if p.suffix == ".html":
        t = re.sub(r"\s+", " ", re.sub(r"</t[dh]>", " | ", t)); t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</(tr|div|li|h\d)>|<br[^>]*>", "\n", t))).replace("\xa0", " ")
    return t


def table(t):
    """(mine, metal) -> sold, from the first table 'Payable metals in concentrate sold'; None unless every line is whole and adds up to the printed total"""
    if "Payable metals in concentrate sold" not in t: return None
    top, rest = t.split("Payable metals in concentrate sold", 1); head = [re.findall(r"Chelopech|Ada Tepe|Vareš|Vares|Consolidated", l.rsplit("Unit", 1)[1]) for l in top.splitlines() if "Unit" in l and "Consolidated" in l]
    if not head or head[-1][-1] != "Consolidated" or len(set(head[-1])) != len(head[-1]): return None
    cols, out = head[-1], {}
    for me in METALS:
        m = re.search(rf"^[ |]*{me}[ |]+(?:K ?oz|Mlbs|K ?lbs)\.?(.*)$", rest.split("GEO", 1)[0], re.M | re.I)
        if not m or re.search(r"K ?lbs", m[0]): return None
        v = [0. if x in "-–—" else float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*|[-–—]", m[1])]
        if len(v) != len(cols) or abs(sum(v[:-1]) - v[-1]) > 1.6: return None
        out |= {(MINES[c], me): x for c, x in zip(cols[:-1], v)}
    return out


used = lambda sold: {k: v for k, v in sold.items() if k[0] == "Vares" or k[1] in ("gold", "copper") and k != ("Ada Tepe", "copper")}      # the metals of the test


def odd(sold):
    """numbers more than three times, or less than a third of, last quarter's"""
    last = {k: v["y"] for k, v in z.units[Q - 1].items() if v.get("y", 0) >= 5}
    return [f"{a} {b}: {sold.get((a, b), 0):g} after {v:g}" for (a, b), v in last.items() if not v / 3 <= sold.get((a, b), 0) <= 3 * v]


def check():
    bad = [l.split()[1] for l in open(H / "local_files.sha256") if hashlib.sha256((H / l.split()[1]).read_bytes()).hexdigest() != l.split()[0]]
    for f in bad: print("CHANGED SINCE THE TEST:", f)
    C = [r for r in z.cases() if z.out23(r["q"]) and r["q"] not in z.LEFT_OUT]; B = {}
    for c in C: z.scope(c["q"] >= z.VARES_FROM); B[c["q"]] = row(c["q"], c["on"], z.booked(c["q"]))
    was = {r["quarter"]: float(r["ours"]) for r in z.rows("forecasts.csv")}; print("back-run through the live code:", ", ".join(f"{z.qs(q)} {b['MAIN']:.1f}" for q, b in list(B.items())[-6:]), "... million dollars")
    miss = lambda k: 100 * sum(abs(B[c["q"]][k] / c["a"] - 1) for c in C) / len(C); won = lambda k, s=C, a="MAIN": sum(abs(B[c["q"]][a] - c["a"]) < abs(B[c["q"]][k] - c["a"]) for c in s)
    read = left = wrong = 0
    for q, name in (("2026Q1", "dpm-metals-announces-first-quarter-2026-preliminar-13482.html"), ("2026Q2", "dpm-metals-delivers-strong-second-quarter-gold-equ-15335.txt"), ("2026Q3", "dpm-metals-reports-third-quarter-gold-equivalent-p-15496.txt"), ("2025Q4", "dpm-metals-achieves-gold-production-guidance-for-t-13319.txt")):
        x = table(plain(H / "data/notices" / name)); z.scope(True); left += x is None
        if x: ok = {k: v for k, v in used(x).items() if v} == {k: v for k, v in z.booked(z.qi(q)).items() if v}; read += ok; wrong += not ok
    print(f"saved notices with this layout: {read} read by itself and right, {left} left for the eye, {wrong} wrong")
    got = dict(files_changed=len(bad), quarters=len(C), back_run_differs=sum(abs(B[c["q"]]["MAIN"] - was[z.qs(c["q"])]) > .006 for c in C), miss=miss("MAIN"), first_rival_miss=miss("FIRST_RIVAL"), first_rival_won=won("FIRST_RIVAL"), benchmark_miss=miss("BENCHMARK"), won=won("BENCHMARK"),
               won_last8=won("BENCHMARK", C[-8:]), two_thirds_miss=miss("PLAN_TWO_THIRDS"), two_thirds_won=won("PLAN_TWO_THIRDS"), last_share_miss=miss("LAST_SHARE"), last_share_won_two_thirds=won("PLAN_TWO_THIRDS", C, "LAST_SHARE"), notices_wrong=wrong)
    L.compare(got, dict(files_changed=0, quarters=22, back_run_differs=0, miss=5.74, first_rival_miss=12.86, first_rival_won=17, benchmark_miss=10.38, won=13, won_last8=5, two_thirds_miss=10.89, two_thirds_won=15, last_share_miss=4.79, last_share_won_two_thirds=16, notices_wrong=0))


def get(url, dest, hide=False):
    """One request. Titles in the company's addresses can hold figures, so they are cut out of the public log."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and "list" not in dest.name and "world" not in dest.name: return dest.read_bytes()
    s, h, b = net.fetch(url, dest, refresh=True)
    if hide: net.LOG.write_bytes(net.LOG.read_bytes().replace(url.encode(), f"{SITE}/(title removed)".encode()))
    if s in (401, 403, 418, 429): sys.exit(f"refused by the server ({s}): stop, do not retry. Nothing saved")
    if s != 200: sys.exit(f"{url.split('/')[2]} answered {s}; nothing saved, try tomorrow (last day {LAST_DAY})")
    return b


links = lambda s: [(u, re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()) for u, t in re.findall(r'<a[^>]+href="(/news-media/news-releases/[^"/]{12,}/?)"[^>]*>(.*?)</a>', s, re.S)]


def notice(today):
    """the saved notice, or the first new release on the company's list that gives metal sold for the three months to December 2026"""
    old = {u for p in [H / "data/pre/dpm_news.html", *(H / "data/arch").glob("2026*.html")] for u, _ in links(p.read_text(encoding="utf-8", errors="replace"))}
    page = get(SITE + "/news-media/news-releases/", LIVE / f"list_{today}.html").decode("utf-8", "replace"); new = {}
    for u, t in links(page):
        if u not in old and len(t) > len(new.get(u, "")): new[u] = t
    print(f"{len(new)} new releases on the list since 28 December 2026" + "".join(f"\n    {t[:140]}" for t in new.values()))
    if not links(page): sys.exit("the company's list of releases could not be read; look at it by eye. Nothing saved")
    if any(re.search(r"(fourth|q4|year).{0,60}(financial|earnings|cash flow)", t, re.I) and not re.search(r"timing|production guidance|preliminary", t, re.I) for t in new.values()): sys.exit("the results seem to be out: too late, nothing saved")
    for u, t in [x for x in new.items() if re.search(r"production|preliminary|guidance|sales|fourth quarter|timing", x[1], re.I)][:3]:
        p = LIVE / f"page_{hashlib.sha256(u.encode()).hexdigest()[:8]}.html"; b = get(SITE + u, p, True).decode("utf-8", "replace"); x = plain(p)
        if not re.search(r"December\s+31,\s+2026", x) or "preliminary" not in x.lower(): continue
        pdf = re.search(r'href="(/site/assets/files/\d+/[^"]+\.pdf)"', b); q = p.with_suffix(".pdf")
        if not table(x) and pdf: get(SITE + pdf[1], q, True); subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(q), str(q.with_suffix(".txt"))]); return p, q.with_suffix(".txt")
        return p, None
    sys.exit("the notice for October to December is not out yet; nothing saved")


def day(s): return dt.datetime.strptime(re.sub(r"\s+", " ", s), "%B %d, %Y").date()


def prices(today, typed):
    """the quarter's five average prices: from the World Bank's newest file, else (late, by hand) from the notice"""
    b = get(PINK, LIVE / f"worldbank_{today}.html").decode("utf-8", "replace"); u = re.findall(r"https://thedocs\.worldbank\.org[^\"\s]+CMO-Historical-Data-Monthly\.xlsx", b); f = LIVE / f"worldbank_{today}.xlsx"
    if not u: sys.exit("no link to the price file on the World Bank's page: look at it by eye. Nothing saved")
    get(u[0], f); r = list(rv.openpyxl.load_workbook(f, read_only=True)["Monthly Prices"].iter_rows(values_only=True))
    if [str(r[4][c]).strip().lower() for c in rv.COL.values()] != list(rv.COL): sys.exit("the columns of the World Bank file have moved; nothing saved")
    new = rv.worldbank(f); far = [k for k, v in z.price.items() if k[1] >= Q - 8 and abs(new.get(k, 0) / v - 1) > .02]
    if far: sys.exit(f"{len(far)} older averages of the World Bank file differ by more than 2% from those of the test; nothing saved")
    if all((m, Q) in new for m in METALS): return {m: new[m, Q] for m in METALS}, f"World Bank, {r[3][0]}"
    print(f"the World Bank file ({r[3][0]}) does not hold December 2026 yet")
    if not typed: sys.exit(f"nothing saved; the notice is kept, try again tomorrow. From {PRICES_FROM} on, the average prices printed in the notice may be typed in with --notice-prices")
    if today < PRICES_FROM: sys.exit(f"prices of the notice are allowed only from {PRICES_FROM}; nothing saved")
    return dict(zip(METALS, typed)), "printed in the company's notice"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?")
    for x in ("--check", "--dry", "--sure"): ap.add_argument(x, action="store_true")
    for x, n in (("--chelopech", 2), ("--ada", 1), ("--vares", 5), ("--notice-prices", 5)): ap.add_argument(x, type=float, nargs=n)
    ap.add_argument("--printed", type=z.D); a = ap.parse_args()
    if a.check: return check()
    if a.quarter != PERIOD: ap.error(f"give {PERIOD}")
    today = L.dt.date.today(); L.guard(H, PERIOD, "2026-12-31", LAST_DAY.isoformat(), Q in z.BY); typed = [a.chelopech, a.ada, a.vares, a.printed]
    if any(x is not None for x in typed):
        if any(x is None for x in typed): ap.error("give --printed, --chelopech, --ada (0 if none) and --vares together")
        on, how = a.printed, "read by eye"; sold = {("Chelopech", "gold"): a.chelopech[0], ("Chelopech", "copper"): a.chelopech[1], ("Ada Tepe", "gold"): a.ada[0], **{("Vares", m): v for m, v in zip(METALS, a.vares)}}
    else:
        p, pdf = notice(today); x = plain(p); how = "read by itself"; d = re.search(r"\b(January\s+\d{1,2},\s+2027)", x); due = re.search(r"after\s+market\s+close\s+on\s+\w+,\s+(\w+\s+\d{1,2},\s+2027)", x)
        if due: print("the company says its results come on", day(due[1]))
        if due and today >= day(due[1]): sys.exit("that day has come: too late, nothing saved")
        if not re.search(r"Payable\s+metals\s+in(?:\s+concentrate\s+sold)?", x + (plain(pdf) if pdf else "")): sys.exit(f"{p.name} prints no payable metal sold: the formula cannot be used. Read it by eye; nothing saved")
        sold = table(x) or (pdf and table(plain(pdf)))
        if not sold or not d or not any(k[0] == "Vares" for k in sold): sys.exit(f"the notice is out ({d[1] if d else 'date not found'}) but its table could not be read safely. Read data/live/{(pdf or p).name} by eye and use --printed, --chelopech, --ada, --vares. If it prints no metal SOLD for Vares, stop for good. Nothing saved")
        on, sold = day(d[1]), used(sold)
    if not dt.date(2027, 1, 1) <= on <= today: sys.exit(f"the notice is dated {on}: not one for this quarter; nothing saved")
    print("metal sold:", ", ".join(f"{m} {k} {v:g}" for (m, k), v in sold.items()))
    if min(sold.values()) < 0 or odd(sold) and not a.sure: sys.exit("far from last quarter, so perhaps misread: " + "; ".join(odd(sold)) + ". Read the notice twice; if the numbers are right, add --sure. Nothing saved")
    P, src = prices(today, a.notice_prices); last = {m: z.price[m, Q - 1] for m in METALS}
    if any(not .5 < P[m] / last[m] < 2 for m in METALS): sys.exit("a price is far from last quarter's (gold and silver in dollars an ounce, the others in dollars a pound); nothing saved")
    for m, v in P.items(): z.price[m, Q] = rv.WB[m, Q] = v
    out = dict(period=PERIOD, unit="US$ m", printed=on.isoformat(), read=how, prices=src, **row(Q, on, sold))
    if a.dry: return print("\n".join(f"{k:16} {v:.1f}" if isinstance(v, float) else f"{k:16} {v}" for k, v in out.items()), "\nDRY RUN, nothing saved")
    L.save(H, out, out["LAST_QUARTER"], .4, 2.5)


if __name__ == "__main__": main()
