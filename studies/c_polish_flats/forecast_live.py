"""Live forecasts of revenue for October to December 2026: Lokum Deweloper, Atal, Develia. Form and rules: frozen_choices.json, score.py.

  python forecast_live.py --check                      rebuilds the scored test and reads the saved notices again; must say "0 differ"
  python forecast_live.py 2026Q4 lokum|atal|develia    looks for the company's early notice; if it is out, saves the forecast, once
     --flats N --printed YYYY-MM-DD                    count typed in after reading a saved page by eye (flats handed over in the quarter)
     --total N --printed YYYY-MM-DD                    the same from the total for the whole year; the earlier quarters are taken off
     --jv N                                            Develia: flats of the quarter that belong to joint ventures, if the notice names any

MAIN = flats handed over x revenue per flat of the last four reported quarters. Millions of zloty. The other columns are forecasts that do not use the new count,
except NO_JV (Develia without joint-venture flats). Pages and counts stay in data/live/. A count is accepted by itself only if the quarter and the year both
stand in sentences about handed-over flats and differ by exactly the flats of January to September."""
import argparse, csv, datetime as dt, hashlib, html, json, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, score as z, showlist
from text import plain
Q = z.qi("2026Q4"); LIVE = H / "data/live"; TODAY = dt.date.today()
LAST_DAY = dict(lokum="2027-03-18", atal="2027-03-19", develia="2027-03-26")          # a week before the results (Lokum: last year's date)
RANGE = dict(lokum=(.05, 8), atal=(.25, 3), develia=(.2, 4))                          # Lokum's quarters go from 6 to over 400 flats
HAND = re.compile(r"przekaz|wyda[łlnj]|rozpozna", re.I)


def sentences(t):
    t = re.sub(r"(?<=\d)[ .\u00a0\u202f](?=\d{3}\b)", "", t)
    return [s for s in re.split(r"\n|(?<=[.!?])\s+(?=[A-ZŁŚŻ–-])", t) if HAND.search(s)]


def pairs(t, done):
    """(quarter, year) counts that both stand in handover sentences and differ by exactly `done`, the earlier quarters of the year"""
    n = {int(x) for s in sentences(t) for x in re.findall(r"(?<![\d,])\d{1,4}(?![\d,]\d|\d|%)", s)} - set(range(2015, 2031))
    return sorted((x, x + done) for x in n if x > 5 and x + done in n)


def before(c, q, on):
    v = [z.flats(c, k, on) for k in range(q - q % 4, q)]
    return None if None in v else int(sum(v))


def body(p):
    t = plain(p)
    for a, b in (("Treść raportu", "Data publikacji:"), ("Udostępnij", "Najważniejsze wiadomości")):
        if a in t: t = t[t.index(a):]; return t.split(b)[0]
    return t


def joint(t): return [s for s in sentences(t) if re.search(r"joint venture|Grupo Lar", s, re.I) and not re.search(r"nie było", s)]


def row(c, on, n, j=0):
    old = z.jv; z.jv = lambda cc, q, d: j if (cc, q) == (c, Q) else old(cc, q, d)
    f = z.forecasts(c, Q, on, n); s, t = f["simple"], f["target"].get("even split"); a4 = s["average of last 4"]
    if f["L"] != Q - 1: sys.exit("the third quarter is not the newest one reported; nothing saved")
    return dict(MAIN=f["ours"], NO_JV=f["side"]["ours without joint-venture flats"], AVG4=a4, AVG3=s["average of last 3"], TARGET=t if t else "",
                HALF_TARGET=(t + a4) / 2 if t else "", LAST_QUARTER=s["last quarter"], YEAR_AGO=s["year ago"])


def check():
    bad = 0
    for l in open(H / "local_files.sha256"):
        h, f = l.split(); ok = hashlib.sha256((H / f).read_bytes()).hexdigest() == h; bad += not ok; ok or print("CHANGED SINCE THE TEST:", f)
    hard = dict(lokum="target (last year's split), else average of last 4", atal="average of last 3", develia="target (even split), else average of last 4"); got = dict(changed_files=bad)
    for c, h in hard.items():
        r = [x for x in z.cases(c) if z.out23(x["q"])]; m = sum(x["a"] for x in r) / len(r); miss = lambda k: 100 * sum(abs(k(x) - x["a"]) for x in r) / len(r) / m
        ours, riv = (lambda x: x["ours"]), (lambda x: x["simple"][h])
        got |= {c + "_quarters": len(r), c + "_won": sum(abs(ours(x) - x["a"]) < abs(riv(x) - x["a"]) for x in r), c + "_miss": miss(ours), c + "_rival": miss(riv), c + "_per_flat": row(c, dt.date(2027, 1, 15), 1.0)["MAIN"]}
    files = {p.name: p for d in ("notices_lk", "notices_atal", "notices_br") for p in (H / "data" / d).glob("*.html")}; read = wrong = none = missed_jv = 0
    for r in z.rows("counts.csv"):                                       # every saved early notice, read again by the reader used live
        q, on = z.qi(r["quarter"]), z.D(r["printed"]); p = files.get(r["source"]); done = before(r["company"], q, on - dt.timedelta(1))
        if r["kind"] != "notice" or not p or not done: continue
        t = body(p); x = {a for a, _ in pairs(t, done)}
        if len(x) != 1: none += 1
        elif x == {int(r["flats"])}: read += 1
        else: wrong += 1; print("read differently:", r["company"], r["quarter"], x)
        if r["company"] == "develia" and any(k["company"] == "develia" and k["quarter"] == r["quarter"] for k in z.rows("jv.csv")) and not joint(t): missed_jv += 1
    print(f"saved notices: {read} read by itself and right, {none} left for the eye, {wrong} wrong; joint-venture flats overlooked: {missed_jv}"); got |= dict(read_wrong=wrong, joint_venture_overlooked=missed_jv)
    want = dict(changed_files=0, lokum_quarters=24, lokum_won=22, lokum_miss=8.1, lokum_rival=72.4, lokum_per_flat=.718, atal_quarters=19, atal_won=16, atal_miss=7.6, atal_rival=33.6, atal_per_flat=.684,
                develia_quarters=19, develia_won=14, develia_miss=11.4, develia_rival=25.2, develia_per_flat=.730, read_wrong=0, joint_venture_overlooked=0)
    L.compare({k: round(got[k], 3 if "flat" in k else 1) for k in want}, want, .0006)


def get(url, dest, form=None):
    """One request. A title in an address can give the count away, so only the site stays in the public log."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and form is None and "list" not in dest.name: return dest.read_bytes()
    s, h, b = net.fetch(url, dest, refresh=True, form=form)
    if url.startswith("https://atal.pl/") and "sitemap" not in url:
        net.LOG.write_bytes(net.LOG.read_bytes().replace(url.encode(), b"https://atal.pl/(title removed)/"))
    if s in (401, 403, 418, 429): sys.exit(f"refused by the server ({s}): stop, do not retry. Nothing saved")
    if s != 200: sys.exit(f"{url.split('/')[2]} answered {s}; nothing saved, try tomorrow")
    return b


def lokum():
    v = json.loads(get("https://inwestor.lokum-deweloper.pl/wp-json/mda-rest-api-frontend/reports/get", LIVE / f"list_lokum_{TODAY}.json", dict(paged=1, post_type="report", search="sprzedażowe")))["view"]
    for u in sorted(set(re.findall(r'href="(https://inwestor\.lokum-deweloper\.pl/pl/raporty/dane-sprzedazowe[^"]*2026[^"]*)"', v))):
        if not re.search(r"za-2026-rok|za-iv-kwartal-2026", u): continue
        p = LIVE / "lokum_notice.html"; get(u, p); d = re.search(r"Data publikacji:\s*(\d\d)\.(\d\d)\.(20\d\d)", plain(p))
        yield p, dt.date(int(d[3]), int(d[2]), int(d[1])) if d else None, "Lokum's own notice"


def press(code):
    """biznesradar.pl carries the company's own notice and the article on it; asked by number, without the title"""
    showlist.D = LIVE / "lists"; get(f"https://www.biznesradar.pl/wiadomosci/{code},1", LIVE / f"lists/{code}_list.html")
    new = [(d, u) for d, u, t, _ in showlist.items(code) if d >= "2027-01-01" and re.search(r"przekaz|wyda|sprzeda|lokal|mieszka", u, re.I)]
    for d, u in new[:6]:
        i = re.search(r"/a/(\d+)", u)[1]; p = LIVE / f"a_{i}.html"; get(f"https://www.biznesradar.pl/a/{i}", p); yield p, z.D(d[:10]), f"biznesradar.pl article {i}"


def atal():
    yield from press("ATAL")
    old = set(re.findall(r"<loc>([^<]+)", (H / "data/atal_posts_4.xml").read_text(encoding="utf-8"))); b = get("https://atal.pl/post-sitemap4.xml", LIVE / "list_atal.xml").decode("utf-8", "replace")
    for i, u in enumerate([u for u in re.findall(r"<loc>([^<]+)", b) if u not in old and re.search(r"wyda|przekaz", u)][:4]):
        p = LIVE / f"atal_{hashlib.sha256(u.encode()).hexdigest()[:8]}.html"; get(html.unescape(u), p); d = re.search(r'published_time" content="([\d-]{10})', p.read_text(encoding="utf-8", errors="replace"))
        yield p, z.D(d[1]) if d else None, "Atal's own page"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?"); ap.add_argument("company", nargs="?", choices=z.CO); ap.add_argument("--check", action="store_true")
    for x in ("--flats", "--total", "--jv"): ap.add_argument(x, type=int)
    ap.add_argument("--printed", type=z.D); a = ap.parse_args(); c = a.company
    if a.check: return check()
    if a.quarter != "2026Q4" or not c: ap.error("give 2026Q4 and a company")
    L.guard(H, f"{c}-2026Q4", "2026-12-31", LAST_DAY[c], z.rev.get((c, Q))); done = before(c, Q, dt.date(2026, 12, 31)); print(f"{c}: {done} flats handed over from January to September 2026")
    typed = a.flats is not None or a.total is not None
    if typed:
        if (a.flats is not None and a.total is not None) or not a.printed: ap.error("give --flats or --total, not both, and --printed")
        n, on, how = a.flats if a.flats is not None else a.total - done, a.printed, "read by eye"; j = a.jv or 0
        if c == "develia" and a.jv is None: ap.error("Develia: give --jv too (0 if the notice names no joint-venture flats handed over)")
    else:
        seen, hit = [], {}
        for p, on, src in dict(lokum=lokum, atal=atal, develia=lambda: press("DVL"))[c]():
            t = body(p); x = pairs(t, done); seen.append((p, on, src)); print(f"\n{src}, {on}, {p.name}:"); [print("   ", s[:400]) for s in sentences(t)[:12]]; print("    pairs (quarter, year) that fit:", x)
            if len(x) > 1: sys.exit("more than one pair fits: read the page, then use --flats and --printed. Nothing saved")
            if x and on: hit.setdefault(x[0][0], []).append((on, src, t))
            if hit: break
        if not seen: sys.exit(f"{c}: the notice for October to December is not out yet; nothing saved")
        if not hit: sys.exit(f"{c}: pages were found, but no quarter that fits the year's total. Read them in data/live/; if one gives the count, use --flats or --total with --printed. If not, wait for tomorrow. Nothing saved")
        n = next(iter(hit)); on, how, t = hit[n][0]; j = a.jv
        if c == "develia" and j is None:
            if joint(t): sys.exit(f"the notice names joint-venture flats among those handed over: {joint(t)}. Run again with --jv N (those of the quarter; 0 if none). Nothing saved")
            j = 0
        j = j or 0
    if n <= 0 or j > n: sys.exit(f"{n} flats, {j} in joint ventures: that cannot be right; nothing saved")
    if not dt.date(2027, 1, 1) <= on <= TODAY: sys.exit(f"the notice is dated {on}: not one for this quarter; nothing saved")
    f = row(c, on, n, j); print(f"\nflats handed over {n}; a year ago {z.flats(c, Q - 4, on):.0f}; last quarter {z.flats(c, Q - 1, on):.0f}\n")
    L.save(H, dict(period=f"{c}-2026Q4", printed=on.isoformat(), read=how, **f), f["AVG4"], *RANGE[c])


if __name__ == "__main__": main()
