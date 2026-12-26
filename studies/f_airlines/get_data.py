"""Downloads for the European airlines deep test. Free, keyless sources only.

Run:  .venv/Scripts/python -I studies/f_airlines/get_data.py [eurocontrol] [wayback] [ryanair] [lufthansa] [easyjet] [wizz]
(no argument = everything). Files already in data/ are kept unless --refresh is given.
Politeness lives in net.py: one process per host (lock file), 7 seconds or more between requests to a host,
User-Agent "research-script/1.0", no cookies, nothing personal. Every request is logged in requests_log.csv
(with the server's Last-Modified date, the only record of when Eurocontrol wrote each file).

Not requested, on purpose (see source_notes.md): investor-relations.lufthansagroup.com (robots file names AI
agents as disallowed), wizzair.com (answers scripts with a bot check), ansperformance.eu, OpenSky, adsb.lol
archive, Flightradar24, FlightAware, ADS-B Exchange.
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import DATA, fetch  # noqa: E402

REFRESH = "--refresh" in sys.argv
EC = "https://www.eurocontrol.int/Economics/Download/"
WB = "https://web.archive.org/web/{ts}id_/https://www.eurocontrol.int/Economics/Download/Aircraft_Operators.xlsx"
WB_COPIES = {"20240501": "20240501154052", "20260114": "20260114051153", "20260915": "20260915194110"}
LH = "https://newsroom.lufthansagroup.com/"


def get(url, rel, refresh=None):
    s, h, b = fetch(url, DATA / rel, refresh=REFRESH if refresh is None else refresh)
    if s != 200:
        print("  FAILED", s, url)
        return None
    return DATA / rel


def eurocontrol():
    """Daily flights by airline group and by airport; both files are overwritten every morning."""
    get(EC + "Aircraft_Operators.xlsx", "eurocontrol/Aircraft_Operators_live.xlsx")
    get(EC + "Airports.xlsx", "eurocontrol/Airports_live.xlsx")


def wayback():
    """The only three Internet Archive copies of the operator file (history before this year)."""
    for tag, ts in WB_COPIES.items():
        get(WB.format(ts=ts), f"wayback/Aircraft_Operators_{tag}.xlsx")


def ryanair():
    """Monthly guests since April 2011 (one page), and the dates of the monthly traffic news posts from the
    corporate site's public post list (robots: only /wp-admin/ disallowed)."""
    get("https://investor.ryanair.com/traffic/", "ryanair/traffic.html")
    api = "https://corporate.ryanair.com/wp-json/wp/v2/posts?search=traffic&per_page=100&_fields=date,slug,title&page={n}"
    for n in range(1, 13):                       # capped at 12 pages of 100 posts
        p = get(api.format(n=n), f"ryanair/news_traffic_{n}.json")
        if p is None or len(p.read_bytes()) < 50:
            break


def lufthansa():
    """Results press releases on the newsroom host (robots: all agents allowed, crawl delay 5 s) and the
    two-page key-figures PDF each links to. The list of releases comes from the site's own sitemap."""
    sm = get(LH + "sitemap.xml", "lufthansa/sitemap.xml")
    s = sm.read_text(encoding="utf-8")
    pat = re.compile(r"quarter|result|profit|ebit|nine-month|first-half|turnaround|record-summer|"
                     r"passengers-on-board|number-of-passengers|corona-pandemic-have|number-one")
    for u in re.findall(r"<url>(.*?)</url>", s, flags=re.S):
        loc = re.search(r"<loc>(.*?)</loc>", u).group(1)
        lm = re.search(r"<lastmod>(.*?)</lastmod>", u)
        if "/en/" not in loc or not pat.search(loc) or not lm or lm.group(1) < "2019-01-01":
            continue
        slug = loc.rstrip("/").rsplit("/", 1)[1][:80]
        p = get(loc, f"lufthansa/pr/{slug}.html")
        if p is None:
            continue
        for link in sorted(set(re.findall(r'href="(https://newsroom\.lufthansagroup\.com/download/[^"]+\.pdf)"',
                                          p.read_text(encoding="utf-8", errors="replace")))):
            get(link, f"lufthansa/pdf/{slug[:40]}__{link.rsplit('/', 1)[1]}")


def easyjet():
    """Trading updates and results statements on easyJet's document host (no robots file). The list of
    links is hand-collected (easyjet_links.csv): the company's own list is loaded by a keyed feed."""
    import csv
    for r in csv.DictReader(open(pathlib.Path(__file__).resolve().parent / "easyjet_links.csv", encoding="utf-8")):
        get(r["url"], "easyjet/" + r["url"].rsplit("/", 3)[1] + "_" + r["url"].rsplit("/", 3)[2] + "_" + r["url"].rsplit("/", 1)[1])


def wizz():
    """Wizz Air's monthly traffic announcements, read from Investegate's copy of the stock-exchange notices
    (wizzair.com answers scripts with a bot check). Investegate: robots file allows /company/ and /announcement/;
    terms of use allow downloading extracts for personal, non-commercial reference (see source_notes.md).
    List pages are walked newest first until October 2022 is reached (capped at 14 pages)."""
    raise SystemExit('Investegate is closed to scripts since 26 December 2026 (new terms); do not run this part again')
    base = "https://www.investegate.co.uk/company/WIZZ"
    seen = set()
    for n in range(1, 15):
        p = get(base + (f"?page={n}" if n > 1 else ""), f"investegate/wizz_p{n}.html")
        if p is None:
            break
        h = p.read_text(encoding="utf-8", errors="replace")
        links = re.findall(r'href="(https://www\.investegate\.co\.uk/announcement/[^"]+)"', h)
        stop = False
        for u in dict.fromkeys(links):
            slug = u.rstrip("/").rsplit("/", 2)[1]
            m = re.match(r"(january|february|march|april|may|june|july|august|september|october|november|december)-(20\d\d)-"
                         r"(traffic|passenger)", slug)
            if not m or u in seen:
                continue
            seen.add(u)
            if int(m.group(2)) < 2023 and m.group(1) not in ("october", "november", "december"):
                stop = True
                continue
            if int(m.group(2)) < 2022:
                stop = True
                continue
            get(u, f"investegate/wizz_{m.group(2)}_{m.group(1)}_{u.rsplit('/', 1)[1]}.html")
        if stop:
            break


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    todo = [a for a in sys.argv[1:] if not a.startswith("--")] or ["eurocontrol", "wayback", "ryanair", "lufthansa", "easyjet", "wizz"]
    for t in todo:
        print(t)
        globals()[t]()
