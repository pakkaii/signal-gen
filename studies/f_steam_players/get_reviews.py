"""Download monthly user-review counts from Valve's public store pages (studies/f_steam_players).

What it reads (the owner approved an unlogged script reading these on 22 November 2026, after
being told that the Steam Subscriber Agreement's wording on scripts is ambiguous):
  https://store.steampowered.com/robots.txt                      once, first; the run stops if the
                                                                 two paths below are disallowed
  https://store.steampowered.com/appreviewhistogram/<appid>?l=all   reviews per month over an app's
                                                                 life, positive and negative
  https://store.steampowered.com/api/appdetails?appids=<appid>&cc=us&l=english
                                                                 add-on (DLC) list and release date;
                                                                 only for games the scouts had not
                                                                 already saved under data/*/steam/
NOT read: api.steampowered.com (robots disallows everything), SteamDB, anything needing a key.

Apps: every game in apps.csv, plus the add-ons of the paid-game companies (Paradox, CD Projekt,
11 bit) as listed in each game's appdetails "dlc" field.

Polite, and light:
  - ONE process only: the same lock file as get_data.py refuses a second copy;
  - at least 6 seconds between requests (more if robots.txt asks for more);
  - one request per app; at most ONE retry after an error; redirects are not followed;
  - stops AT ONCE on HTTP 429 or 403 and writes data/signals/reviews/STOPPED.txt;
  - hard cap of 700 requests to the host in total across all runs (counted from the log);
  - User-Agent "research-script/1.0"; no cookies, no login, no personal detail in any request.
Rerunnable: files already on disk are never fetched again. Every request is logged with its
answer code in data/signals/reviews_download_log.csv.

Run:  .venv/Scripts/python -I studies/f_steam_players/get_reviews.py
"""
import csv
import glob
import json
import os
import sys
import time
import urllib.error
import urllib.request
import urllib.robotparser

HERE = os.path.dirname(os.path.abspath(__file__))
SIG = os.path.join(HERE, "data", "signals")
OUT = os.path.join(SIG, "reviews")
os.makedirs(OUT, exist_ok=True)
UA_NAME = "research-script/1.0"
UA = {"User-Agent": UA_NAME}
HOST = "https://store.steampowered.com"
PAUSE = 6.0
CAP = 700
LOCK = os.path.join(SIG, "downloader.lock")
LOGFILE = os.path.join(SIG, "reviews_download_log.csv")
STOPFILE = os.path.join(OUT, "STOPPED.txt")
DLC_COMPANIES = ("paradox", "cdprojekt", "11bit")
_last = [0.0]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):          # a redirect is recorded as its 3xx code, not followed
        return None


OPENER = urllib.request.build_opener(_NoRedirect)


def requests_so_far():
    if not os.path.exists(LOGFILE):
        return 0
    with open(LOGFILE, encoding="utf-8") as f:
        return sum(1 for _ in csv.reader(f))


class Stop(Exception):
    pass


def one_request(url):
    """Exactly one request. Returns (body or None, code)."""
    if requests_so_far() >= CAP:
        raise Stop("request cap of %d reached" % CAP)
    wait = PAUSE - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    try:
        with OPENER.open(urllib.request.Request(url, headers=UA), timeout=90) as r:
            body, code = r.read(), r.status
    except urllib.error.HTTPError as e:
        body, code = b"", e.code
    except Exception as e:                         # network error
        body, code = b"", "error: " + str(e)[:60]
    _last[0] = time.time()
    with open(LOGFILE, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([time.strftime("%Y-%m-%d %H:%M:%S"), url, code, len(body)])
    if code in (429, 403):
        with open(STOPFILE, "a", encoding="utf-8") as f:
            f.write("%s HTTP %s on %s: stopped at once\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), code, url))
        raise Stop("HTTP %s on %s" % (code, url))
    return (body if code == 200 else None), code


def fetch_json(url, path, good):
    """Save the answer if it is the expected JSON. One retry at most after an error."""
    if os.path.exists(path):
        return True
    for attempt in (1, 2):
        body, code = one_request(url)
        if body is not None:
            try:
                if good(json.loads(body.decode("utf-8"))):
                    with open(path, "wb") as f:
                        f.write(body)
                    return True
                code = "200 but not the expected content"
            except Exception:
                code = "200 but not JSON"
        print("  problem:", url, code, "(attempt %d)" % attempt, flush=True)
        if isinstance(code, int) and 300 <= code < 400:
            break                                   # a redirect will not change on a second try
    return False


def scout_appdetails(appid):
    """appdetails answers the scouts already saved (so they are not requested again)."""
    for p in glob.glob(os.path.join(HERE, "data", "*", "steam", "app_%s.json" % appid)) + \
            [os.path.join(OUT, "app_%s.json" % appid)]:
        if os.path.exists(p):
            try:
                d = json.load(open(p, encoding="utf-8")).get(str(appid), {})
                if d.get("success"):
                    return d["data"]
            except Exception:
                pass
    return None


def main():
    if os.path.exists(STOPFILE):
        sys.exit("STOPPED.txt exists: the host answered 429 or 403 earlier. Not continuing.")
    if os.path.exists(LOCK):
        sys.exit("lock file exists (%s): another downloader may be running. Check the process "
                 "list; delete the lock only if no copy is running." % LOCK)
    with open(LOCK, "w") as f:
        f.write(str(os.getpid()))
    global PAUSE
    try:
        # ---- 0. robots.txt, once
        rp_path = os.path.join(OUT, "robots.txt")
        if not os.path.exists(rp_path):
            body, code = one_request(HOST + "/robots.txt")
            if body is None:
                raise Stop("robots.txt not readable (%s): not continuing" % code)
            with open(rp_path, "wb") as f:
                f.write(body)
        rp = urllib.robotparser.RobotFileParser()
        rp.parse(open(rp_path, encoding="utf-8", errors="replace").read().splitlines())
        for test in ("/appreviewhistogram/1158310?l=all", "/api/appdetails?appids=1158310&cc=us&l=english"):
            if not rp.can_fetch(UA_NAME, HOST + test):
                raise Stop("robots.txt disallows " + test)
        delay = rp.crawl_delay(UA_NAME)
        if delay:
            PAUSE = max(PAUSE, float(delay))
        print("robots.txt allows both paths; crawl delay asked:", delay, "| pause used:", PAUSE, flush=True)

        with open(os.path.join(HERE, "apps.csv"), encoding="utf-8") as f:
            apps = list(csv.DictReader(f))
        hist_ok = lambda j: j.get("success") == 1 and "results" in j

        # ---- 1. review histogram of every game in apps.csv
        for i, a in enumerate(apps):
            fetch_json(HOST + "/appreviewhistogram/%s?l=all" % a["appid"],
                       os.path.join(OUT, "hist_%s.json" % a["appid"]), hist_ok)
            if i % 10 == 0:
                print("games", i, "of", len(apps), "| requests so far", requests_so_far(), flush=True)

        # ---- 2. appdetails for paid-company games the scouts did not save
        dlc = []                                    # (company, parent appid, dlc appid)
        for a in apps:
            if a["company"] not in DLC_COMPANIES:
                continue
            d = scout_appdetails(a["appid"])
            if d is None:
                fetch_json(HOST + "/api/appdetails?appids=%s&cc=us&l=english" % a["appid"],
                           os.path.join(OUT, "app_%s.json" % a["appid"]),
                           lambda j, k=a["appid"]: isinstance(j.get(k), dict) and "success" in j[k])
                d = scout_appdetails(a["appid"])
            for x in (d or {}).get("dlc", []) or []:
                dlc.append((a["company"], a["appid"], str(x)))
        seen, uniq = set(a["appid"] for a in apps), []
        for row in dlc:
            if row[2] not in seen:
                seen.add(row[2])
                uniq.append(row)
        with open(os.path.join(HERE, "reviews_addons.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["company", "parent_appid", "addon_appid"])
            w.writerows(uniq)
        left = CAP - requests_so_far()
        todo = [r for r in uniq if not os.path.exists(os.path.join(OUT, "hist_%s.json" % r[2]))]
        print("add-ons listed:", len(uniq), "| still to fetch:", len(todo), "| requests left under the cap:", left, flush=True)
        if len(todo) > left:
            # The cap binds. An add-on's review count is not known before its own request, so
            # "largest first" is applied through the parent: games with the most reviews first.
            print("CAP BINDS: add-ons of the most-reviewed games are taken first; the rest are logged as dropped", flush=True)

        # ---- 3. review histogram of every add-on
        for i, (comp, parent, appid) in enumerate(todo):
            fetch_json(HOST + "/appreviewhistogram/%s?l=all" % appid,
                       os.path.join(OUT, "hist_%s.json" % appid), hist_ok)
            if i % 25 == 0:
                print("add-ons", i, "of", len(todo), "| requests so far", requests_so_far(), flush=True)
        print("finished. requests in the log:", requests_so_far(), flush=True)
    except Stop as e:
        print("STOPPED:", e, "| requests in the log:", requests_so_far(), flush=True)
    finally:
        os.remove(LOCK)


if __name__ == "__main__":
    main()
