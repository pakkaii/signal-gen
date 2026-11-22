"""Download the free signals for the pooled Steam player-count test (studies/f_steam_players).

Hosts and rules (read on 22 November 2026):
  steamcharts.com      robots.txt returns 404 (no rules); no terms page. One page per game:
                       /app/<appid> (table of monthly average and peak concurrent players).
                       Also /search/?q=<words> for the few games whose app id was not known.
  wikimedia.org        public pageviews API meant for scripts: monthly human views per article.
  www.ecb.europa.eu    euro reference exchange rates (one zip file; path not disallowed).
NOT used: the Steam store endpoints (review histogram, appdetails). robots.txt allows them, but
the Steam Subscriber Agreement wording on scripts is ambiguous and the owner has not decided;
SteamDB, Steam Web API, TwitchTracker, SullyGnome, Gamalytic, IsThereAnyDeal are barred or keyed.

Polite: ONE process only (a lock file refuses a second copy), at least 6 seconds between
requests to the same host, honest generic User-Agent, no personal details anywhere.
Rerunnable: files already on disk are skipped unless --refresh is given.

Run:  .venv/Scripts/python -I studies/f_steam_players/get_data.py [--refresh]
"""
import csv
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "signals")
os.makedirs(os.path.join(DATA, "steamcharts"), exist_ok=True)
os.makedirs(os.path.join(DATA, "wiki"), exist_ok=True)
UA = {"User-Agent": "research-script/1.0"}
PAUSE = 6
REFRESH = "--refresh" in sys.argv
LOCK = os.path.join(DATA, "downloader.lock")
SEARCHES = ["black flag", "bloodlines 2", "siege x"]
COMPANY_ARTICLES = ["Paradox_Interactive", "11_Bit_Studios", "CD_Projekt", "Pearl_Abyss",
                    "Krafton", "Ubisoft"]
LOG = []
_last = {}


def get(url):
    host = urllib.parse.urlsplit(url).netloc
    wait = PAUSE - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
            body, code = r.read(), r.status
    except urllib.error.HTTPError as e:
        body, code = b"", e.code
    except Exception as e:                       # network error: record it, no retry loop
        body, code = b"", str(e)[:60]
    _last[host] = time.time()
    LOG.append((time.strftime("%Y-%m-%d %H:%M:%S"), url, code, len(body)))
    return body if code == 200 else None


def fetch(url, path):
    if os.path.exists(path) and not REFRESH:
        return
    b = get(url)
    if b is not None:
        with open(path, "wb") as f:
            f.write(b)
    else:
        print("  not saved:", url, LOG[-1][2], flush=True)


def wiki_file(article):
    return os.path.join(DATA, "wiki", article.replace(":", "_").replace("'", "_") + ".json")


def main():
    if os.path.exists(LOCK):
        sys.exit("lock file exists (%s): another copy may be running. Check the process list; "
                 "delete the lock only if no copy is running." % LOCK)
    with open(LOCK, "w") as f:
        f.write(str(os.getpid()))
    try:
        with open(os.path.join(HERE, "apps.csv"), encoding="utf-8") as f:
            apps = list(csv.DictReader(f))
        fetch("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip",
              os.path.join(DATA, "eurofxref-hist.zip"))
        for q in SEARCHES:
            fetch("https://steamcharts.com/search/?q=" + urllib.parse.quote_plus(q),
                  os.path.join(DATA, "steamcharts", "search_%s.html" % q.replace(" ", "_")))
        for i, a in enumerate(apps):
            fetch("https://steamcharts.com/app/" + a["appid"],
                  os.path.join(DATA, "steamcharts", a["appid"] + ".html"))
            if i % 10 == 0:
                print("steamcharts", i, "of", len(apps), flush=True)
        arts = sorted({a["wiki_article"] for a in apps if a["wiki_article"]} | set(COMPANY_ARTICLES))
        end = time.strftime("%Y%m") + "0100"
        for art in arts:
            fetch("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/"
                  "all-access/user/%s/monthly/2015070100/%s" % (urllib.parse.quote(art, safe=""), end),
                  wiki_file(art))
        print("wikipedia done:", len(arts), "articles")
    finally:
        os.remove(LOCK)
        with open(os.path.join(DATA, "download_log.csv"), "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(LOG)
        print(len(LOG), "requests made; log in data/signals/download_log.csv")


if __name__ == "__main__":
    main()
